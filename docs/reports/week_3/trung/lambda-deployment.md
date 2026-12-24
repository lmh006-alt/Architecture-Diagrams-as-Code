# Hướng dẫn đóng gói và triển khai Architecture Pipeline trên AWS Lambda

## 1. Môi trường triển khai

| Thành phần | Cấu hình |
|---|---|
| AWS Region | us-east-1 |
| Lambda Function | diagram-test-lambda |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| Memory | 1024 MB |
| Timeout | 120 giây |
| Ephemeral Storage | 512 MB |
| Handler | lambda_function.lambda_handler |
| Execution Role | LabRole |
| S3 Bucket | architecture-diagrams-471112592917 |

## 2. Chuẩn bị mã nguồn

Mã nguồn triển khai bao gồm:

- Thư mục src/aws_diagram.
- Thư mục config.
- File lambda_function.py.
- File requirements.txt.

Các thư viện Python cần thiết gồm boto3, PyYAML, diagrams và graphviz.

Mã nguồn được nén trên máy tính và chuyển lên AWS CloudShell để đóng gói trong môi trường Linux tương thích với Lambda.

## 3. Đóng gói thư viện Python

Sử dụng Docker Image:

`public.ecr.aws/lambda/python:3.12`

Cài đặt các thư viện Python vào thư mục package bằng pip với tham số --target.

```bash
mkdir -p ~/lambda-build/package

docker run --rm \
  --platform linux/amd64 \
  -v "$HOME/lambda-build/package:/package" \
  --entrypoint /bin/sh \
  public.ecr.aws/lambda/python:3.12 \
  -c 'pip install --no-cache-dir --target /package boto3 PyYAML diagrams graphviz'
```

## 4. Đóng gói Graphviz

Graphviz cần chương trình dot và các thư viện Linux tương ứng để tạo sơ đồ PNG.

```bash
docker run --rm \
  --platform linux/amd64 \
  -v "$HOME/lambda-build/package:/package" \
  --entrypoint /bin/sh \
  public.ecr.aws/lambda/python:3.12 \
  -c '
    set -e
    dnf install -y graphviz
    mkdir -p /package/bin /package/lib/graphviz
    cp -L /usr/bin/dot /package/bin/dot
    cp -aL /usr/lib64/graphviz/. /package/lib/graphviz/
    for file in /usr/bin/dot /usr/lib64/graphviz/*.so*; do
      ldd "$file" 2>/dev/null | awk "/=> \// {print \$3}"
    done | sort -u | while read -r lib; do
      case "$(basename "$lib")" in
        libc.so.*|libm.so.*|libpthread.so.*|libdl.so.*|librt.so.*)
          continue ;;
      esac
      cp -L "$lib" /package/lib/
    done
    chmod +x /package/bin/dot
  '
```

Khởi tạo cấu hình Graphviz Plugin:

```bash
docker run --rm \
  --platform linux/amd64 \
  -v "$HOME/lambda-build/package:/var/task" \
  --entrypoint /bin/sh \
  public.ecr.aws/lambda/python:3.12 \
  -c '
    set -e
    export PATH="/var/task/bin:$PATH"
    export LD_LIBRARY_PATH="/var/task/lib:$LD_LIBRARY_PATH"
    export GV_PLUGIN_PATH="/var/task/lib/graphviz"
    dot -c
    dot -V
  '
```

## 5. Đóng gói font chữ

Bổ sung font DejaVu Sans để tránh lỗi hiển thị ký tự ô vuông.

```bash
docker run --rm \
  --platform linux/amd64 \
  -v "$HOME/lambda-build/package:/package" \
  --entrypoint /bin/sh \
  public.ecr.aws/lambda/python:3.12 \
  -c '
    set -e
    dnf install -y fontconfig dejavu-sans-fonts findutils
    mkdir -p /package/fonts
    find /usr/share/fonts -type f -iname "*.ttf" \
      -exec cp {} /package/fonts/ \;
  '
```

Tạo file cấu hình Fontconfig:

```bash
mkdir -p ~/lambda-build/package/etc/fonts

cat > ~/lambda-build/package/etc/fonts/fonts.conf <<'EOF'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
    <dir>/var/task/fonts</dir>
    <cachedir>/tmp/fontconfig-cache</cachedir>
    <alias>
        <family>Arial</family>
        <prefer>
            <family>DejaVu Sans</family>
        </prefer>
    </alias>
    <alias>
        <family>sans-serif</family>
        <prefer>
            <family>DejaVu Sans</family>
        </prefer>
    </alias>
</fontconfig>
EOF
```

## 6. Chuẩn bị cấu trúc gói triển khai

Sao chép thư mục aws_diagram từ src, thư mục config và file lambda_function.py vào thư mục package.

Cấu trúc gói triển khai:

```text
package/
├── aws_diagram/
├── config/
├── bin/
│   └── dot
├── lib/
│   └── graphviz/
├── fonts/
├── etc/
│   └── fonts/
│       └── fonts.conf
├── resources/
├── lambda_function.py
└── Python dependencies
```

File lambda_function.py phải nằm ở thư mục gốc của gói ZIP.

## 7. Cấu hình biến môi trường Lambda

| Key | Value |
|---|---|
| GV_PLUGIN_PATH | /var/task/lib/graphviz |
| FONTCONFIG_PATH | /var/task/etc/fonts |
| FONTCONFIG_FILE | /var/task/etc/fonts/fonts.conf |

PATH và LD_LIBRARY_PATH được bổ sung trong Lambda Handler.

Thư mục /tmp được sử dụng để lưu kết quả trung gian và bộ nhớ đệm Fontconfig.

## 8. Đóng gói và triển khai

Tạm dừng EventBridge Rule trước khi cập nhật Lambda.

```bash
aws events disable-rule \
  --name architecture-config-change-rule \
  --region us-east-1
```

Tạo file ZIP:

```bash
cd ~/lambda-build/package
zip -qr ~/lambda-build/architecture-lambda-fontfix.zip .
```

Upload lên S3:

```bash
aws s3 cp ~/lambda-build/architecture-lambda-fontfix.zip \
  s3://architecture-diagrams-471112592917/deployment/architecture-lambda-fontfix.zip \
  --region us-east-1
```

Cập nhật Lambda:

```bash
aws lambda update-function-code \
  --function-name diagram-test-lambda \
  --s3-bucket architecture-diagrams-471112592917 \
  --s3-key deployment/architecture-lambda-fontfix.zip \
  --region us-east-1
```

Chờ cập nhật hoàn tất:

```bash
aws lambda wait function-updated \
  --function-name diagram-test-lambda \
  --region us-east-1
```

## 9. Kiểm thử sau triển khai

- Kiểm thử sự kiện không hợp lệ.
- Kiểm thử tài nguyên ngoài phạm vi dự án.
- Kiểm thử Architecture Pipeline.
- Kiểm tra CloudWatch Logs.
- Kiểm tra Snapshot và Comparison Report trên S3.
- Tải sơ đồ PNG và kiểm tra trực quan font chữ.
- Kích hoạt lại EventBridge Rule sau khi xác nhận Lambda hoạt động ổn định.

```bash
aws events enable-rule \
  --name architecture-config-change-rule \
  --region us-east-1
```

## 10. Lưu ý

- Không khởi tạo lại hoặc ghi đè Baseline đã được phê duyệt.
- Kiểm tra giới hạn dung lượng gói triển khai Lambda.
- Không đưa thư viện đã đóng gói, file ZIP hoặc thông tin xác thực AWS lên GitHub.
- Giữ riêng dữ liệu triển khai trong prefix deployment.
- Phối hợp với thành viên nhóm trước khi thực hiện thay đổi hạ tầng.
- Quy trình hiện tại được thực hiện thủ công; có thể tự động hóa bằng build script trong tuần 4.

## 11. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng quy trình đóng gói, triển khai Lambda, phân tích lỗi Graphviz và Fontconfig, thiết kế kiểm thử và tổng hợp tài liệu kỹ thuật. Người thực hiện trực tiếp triển khai và kiểm chứng kết quả trên AWS Learner Lab.