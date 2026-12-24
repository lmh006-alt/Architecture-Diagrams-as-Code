#!/usr/bin/env bash
set -euo pipefail
umask 077
export AWS_PAGER=""

function_name=diagram-test-lambda
bucket=architecture-diagrams-471112592917
rule=architecture-config-change-rule
region=us-east-1

log() { printf '[deploy] %s\n' "$*" >&2; }
die() { log "ERROR: $*"; exit 1; }
cli() { aws --region "$region" --output json "$@"; }
lambda() {
    local operation=$1
    shift
    cli lambda "$operation" --function-name "$function_name" "$@"
}
rule_state() {
    cli events describe-rule --name "$rule" | jq -er '.State'
}
set_rule() {
    local action=$1 expected=$2
    log "EventBridge -> $expected"
    cli events "$action" --name "$rule" || return 1
    for attempt in {1..15}; do
        if [[ $(rule_state) == "$expected" ]]; then return 0; fi
        sleep 2
    done
    log "ERROR: Could not confirm rule state $expected"
    return 1
}
digest() {
    openssl dgst -sha256 -binary "$1" | openssl base64 -A
}
update_code() {
    local key=$1 revision=$2
    lambda update-function-code --s3-bucket "$bucket" --s3-key "$key" \
        --revision-id "$revision" --query CodeSha256
}
verify_code() {
    local expected=$1
    lambda get-function-configuration | jq -e --arg hash "$expected" '
        .State == "Active" and .LastUpdateStatus == "Successful" and .CodeSha256 == $hash
    ' >/dev/null || die "Lambda state, update status or CodeSha256 mismatch"
    log "Verified CodeSha256: $expected"
}
rollback() {
    log "Checking current code before rollback"
    local config current revision
    # A failed update can leave LastUpdateStatus=Failed with the old code active.
    for attempt in {1..60}; do
        config=$(lambda get-function-configuration)
        [[ $(jq -r '.LastUpdateStatus' <<<"$config") == InProgress ]] || break
        sleep 5
    done
    current=$(jq -er '.CodeSha256' <<<"$config")
    revision=$(jq -er '.RevisionId' <<<"$config")
    if [[ $current == "$old_hash" && $(jq -r '.LastUpdateStatus' <<<"$config") == Successful ]]; then
        verify_code "$old_hash"
        return
    fi
    [[ $current == "$new_hash" || $current == "$old_hash" ]] ||
        die "Unexpected third-party code change. Refusing to overwrite it"
    log "Restoring previous Lambda code"
    update_code "$backup_key" "$revision"
    cli lambda wait function-updated --function-name "$function_name"
    verify_code "$old_hash"
    log "Rollback verified"
}
finish() {
    local rc=$?
    trap - EXIT ERR
    trap '' INT TERM HUP
    set +e
    if (( rc != 0 && updating )); then
        # Run with errexit outside an if/|| list so every failure stops rollback.
        (set -e; rollback)
        if (( $? != 0 )); then
            log "CRITICAL: Rollback unverified. Leaving rule paused. Backup: s3://$bucket/$backup_key"
            log "Recovery files: $work"
            exit 1
        fi
    fi
    if (( paused )); then
        if [[ $original == ENABLED ]]; then
            set_rule enable-rule ENABLED
        else
            set_rule disable-rule DISABLED
        fi
        if (( $? != 0 )); then
            log "CRITICAL: Check $rule manually. Original state: $original. Recovery files: $work"
            exit 1
        fi
    fi
    rm -rf -- "$work"
    if (( rc == 0 )); then log "Deployment complete"; else log "Deployment failed"; fi
    exit "$rc"
}
invoke_test() {
    local expected=$1 event=$2
    log "Invoking Lambda, expecting $expected"
    lambda invoke --cli-read-timeout 930 --invocation-type RequestResponse \
        --payload "fileb://$event" "$work/response.json" > "$work/meta.json"
    jq -e '.StatusCode == 200 and (.FunctionError == null)' "$work/meta.json" >/dev/null &&
        jq -e --arg status "$expected" --arg id "$function_name" '
            .status == $status and ($status != "success" or .resource_id == $id)
        ' "$work/response.json" >/dev/null || die "Lambda test failed (expected $expected)"
}

[[ $# == 1 ]] || die "Usage: bash scripts/deploy_lambda.sh PATH.zip"
[[ -f $1 && -r $1 && -s $1 ]] || die "Cannot read nonempty ZIP: $1"
for tool in aws jq curl openssl unzip mktemp; do
    command -v "$tool" >/dev/null || die "Missing command: $tool"
done
work=$(mktemp -d /tmp/architecture-deploy.XXXXXXXXXXXX)
paused=0
updating=0
trap finish EXIT
trap 'log "Command failed at line $LINENO (exit $?)"' ERR
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
prefix="deployment/$(date -u +%Y%m%dT%H%M%SZ)-${work##*.}"
backup_key="$prefix/previous.zip"
new_key="$prefix/lambda.zip"
zip="$work/lambda.zip"

log "Validating deployment archive"
cp -- "$1" "$zip"
unzip -tq "$zip"
unzip -Z1 "$zip" > "$work/entries"
for entry in lambda_function.py aws_diagram/pipeline.py config/settings.yaml bin/dot \
    lib/graphviz/ fonts/DejaVuSans.ttf etc/fonts/fonts.conf resources/; do
    grep -Fxq "$entry" "$work/entries" || die "Missing ZIP entry: $entry"
done
if grep -Eq '^(src/|/)|(^|/)\.\.(/|$)' "$work/entries"; then die "Invalid ZIP layout"; fi
new_hash=$(digest "$zip")

log "Checking Lambda configuration and EventBridge"
original=$(rule_state)
[[ $original == ENABLED || $original == DISABLED ]] || die "Unsupported rule state: $original"
log "Original state of $rule: $original"
printf '%s\n' "$original" > "$work/rule-state.txt"
lambda get-function > "$work/function.json"
jq -e '.Configuration | .PackageType == "Zip" and .Runtime == "python3.12" and
    .Architectures == ["x86_64"] and .Handler == "lambda_function.lambda_handler" and
    .State == "Active" and .LastUpdateStatus == "Successful" and
    .Environment.Variables.GV_PLUGIN_PATH == "/var/task/lib/graphviz" and
    .Environment.Variables.FONTCONFIG_PATH == "/var/task/etc/fonts" and
    .Environment.Variables.FONTCONFIG_FILE == "/var/task/etc/fonts/fonts.conf"
' "$work/function.json" >/dev/null || die "Lambda configuration incompatible or update pending"
old_hash=$(jq -er '.Configuration.CodeSha256' "$work/function.json")
revision=$(jq -er '.Configuration.RevisionId' "$work/function.json")
url=$(jq -er '.Code.Location' "$work/function.json")
rm "$work/function.json"

log "Backing up current code to s3://$bucket/$backup_key"
curl -fsS --proto '=https' --retry 2 "$url" -o "$work/previous.zip"
[[ $(digest "$work/previous.zip") == "$old_hash" ]] || die "Backup checksum mismatch"
cli s3 cp "$work/previous.zip" "s3://$bucket/$backup_key" --only-show-errors
log "Uploading s3://$bucket/$new_key"
cli s3 cp "$zip" "s3://$bucket/$new_key" --only-show-errors

printf '{}\n' > "$work/invalid.json"
cat > "$work/valid.json" <<'JSON'
{
  "id": "lambda-deployment-test",
  "source": "aws.config",
  "detail-type": "Config Configuration Item Change",
  "detail": {
    "messageType": "ConfigurationItemChangeNotification",
    "configurationItem": {
      "resourceType": "AWS::Lambda::Function",
      "resourceId": "diagram-test-lambda",
      "tags": {"Project": "ArchitectureDiagramsAsCode", "Owner": "LeMinhHoang"}
    }
  }
}
JSON

[[ $(rule_state) == "$original" ]] || die "EventBridge state changed during preparation"
paused=1
if [[ $original == ENABLED ]]; then set_rule disable-rule DISABLED; fi
log "Updating $function_name and waiting for completion"
updating=1
update_code "$new_key" "$revision"
cli lambda wait function-updated --function-name "$function_name"
verify_code "$new_hash"
invoke_test skipped "$work/invalid.json"
invoke_test success "$work/valid.json"
verify_code "$new_hash"
updating=0
