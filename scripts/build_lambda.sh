#!/usr/bin/env bash
set -euo pipefail

die() {
    echo "Error: $*" >&2
    exit 1
}

trap 'echo "Build failed at line $LINENO (exit $?)" >&2' ERR
cd "$(dirname "${BASH_SOURCE[0]}")/.."
for tool in docker git zip unzip tar sha256sum mktemp; do
    command -v "$tool" >/dev/null || die "Missing command: $tool"
done
docker info >/dev/null || die "Cannot access the Docker daemon"
commit=$(git rev-parse --verify HEAD)
build=$(mktemp -d /tmp/architecture-lambda.XXXXXXXX)
trap 'rm -rf -- "$build"' EXIT
package="$build/package"
mkdir "$package"
image=public.ecr.aws/lambda/python:3.12
run=(docker run --rm -i --platform linux/amd64 --entrypoint /bin/bash)

echo "[1/5] Extracting Git HEAD ($commit)"
git archive --format=tar "$commit" src/aws_diagram/ config/ lambda_function.py |
    tar -xf - -C "$build"
mv "$build/src/aws_diagram" "$build/config" "$build/lambda_function.py" "$package/"

echo "[2/5] Installing runtime dependencies"
"${run[@]}" -v "$package:/package" -e "OWNER=$(id -u):$(id -g)" "$image" -s <<'BUILD'
set -euo pipefail
# Return ownership even on failure so CloudShell can remove the staging tree.
trap 'chown -R "$OWNER" /package' EXIT
python -m pip install --no-cache-dir --no-compile --target /package boto3 PyYAML diagrams graphviz
dnf install -y graphviz fontconfig dejavu-sans-fonts findutils gawk
mkdir -p /package/{bin,lib/graphviz,fonts,etc/fonts}
cp -L /usr/bin/dot /package/bin/dot
chmod 755 /package/bin/dot
cp -aL /usr/lib64/graphviz/. /package/lib/graphviz/
for file in /usr/bin/dot /usr/lib64/graphviz/*.so*; do
    ldd "$file" | awk '/=> not found/ { print > "/dev/stderr"; exit 1 } /=> \// {print $3}'
done | sort -u | while read -r lib; do
    case "${lib##*/}" in
        libc.so.*|libm.so.*|libpthread.so.*|libdl.so.*|librt.so.*) continue ;;
    esac
    cp -L "$lib" /package/lib/
done
find /usr/share/fonts -type f -name 'DejaVuSans*.ttf' -exec cp -t /package/fonts/ {} +
test -s /package/fonts/DejaVuSans.ttf
BUILD

cat > "$package/etc/fonts/fonts.conf" <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
    <dir>/var/task/fonts</dir>
    <cachedir>/tmp/fontconfig-cache</cachedir>
    <alias><family>Arial</family><prefer><family>DejaVu Sans</family></prefer></alias>
    <alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML

run+=(--network none --user "$(id -u):$(id -g)" -w /var/task
    -e GV_PLUGIN_PATH=/var/task/lib/graphviz
    -e FONTCONFIG_PATH=/var/task/etc/fonts
    -e FONTCONFIG_FILE=/var/task/etc/fonts/fonts.conf)

echo "[3/5] Initializing Graphviz plugins"
"${run[@]}" -v "$package:/var/task" "$image" -s <<'INIT'
set -euo pipefail
export PATH="/var/task/bin:$PATH"
export LD_LIBRARY_PATH="/var/task/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
dot -c
dot -V
INIT

echo "[4/5] Testing imports and PNG rendering with a read-only package"
"${run[@]}" -v "$package:/var/task:ro" -e AWS_LAMBDA_FUNCTION_NAME=build-test \
    "$image" -c 'python -B -' <<'PY'
from pathlib import Path
import aws_diagram, boto3, diagrams, graphviz, yaml
import lambda_function
from diagrams.aws.compute import EC2
from diagrams.aws.storage import S3

lambda_function.configure_graphviz()
with diagrams.Diagram("Architecture", filename="/tmp/test", outformat="png", show=False):
    EC2("Máy chủ") >> S3("Lưu trữ")
with Path("/tmp/test.png").open("rb") as png:
    if png.read(8) != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("Invalid PNG output")
print("Imports and PNG rendering: OK")
PY

echo "[5/5] Creating and verifying ZIP"
archive="$build/package.zip"
(cd "$package" && zip -qr "$archive" .)
unzip -tq "$archive"
bytes=$(unzip -l "$archive" | tail -1 | awk '{print $1}')
(( bytes < 250 * 1024 * 1024 )) || die "Uncompressed package reaches Lambda's 250 MiB limit"
output="$build.zip"
mv -n "$archive" "$output"
[[ ! -e "$archive" ]] || die "Output already exists: $output"
printf 'ZIP: %s\nSize: %s bytes (%s bytes uncompressed)\n' "$output" "$(stat -c %s "$output")" "$bytes"
printf 'SHA256: '
sha256sum "$output"
