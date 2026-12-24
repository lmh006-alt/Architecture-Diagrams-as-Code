# Architecture Diagrams as Code

## 1. Giới thiệu

Architecture Diagrams as Code là công cụ tự động thu thập thông tin tài nguyên AWS, xác định mối quan hệ giữa các tài nguyên và sinh sơ đồ kiến trúc tương ứng bằng mã nguồn.

Dự án hướng đến việc tự động cập nhật sơ đồ, quản lý phiên bản kiến trúc và phát hiện sự khác biệt giữa kiến trúc thực tế với kiến trúc thiết kế.

## 2. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình |
| Boto3 | Truy vấn tài nguyên AWS |
| Diagrams | Xây dựng sơ đồ kiến trúc |
| Graphviz | Bố trí và kết xuất sơ đồ |
| PyYAML | Đọc file cấu hình |
| Pytest | Kiểm thử mã nguồn |
| AWS CloudShell | Môi trường thực thi |

## 3. Chức năng hiện tại (v0.1)

- Thu thập tài nguyên thông qua AWS API.
- Lọc tài nguyên theo Region và Tags.
- Chuẩn hóa dữ liệu tài nguyên.
- Xác định mối quan hệ giữa các tài nguyên.
- Phân nhóm theo VPC và Availability Zone.
- Sinh sơ đồ kiến trúc.
- Xuất dữ liệu dưới dạng JSON.
- Quản lý cấu hình bằng YAML.

### Tài nguyên hỗ trợ

| Tài nguyên | Trạng thái |
|---|---|
| VPC | Đã hỗ trợ |
| Subnet | Đã hỗ trợ |
| Internet Gateway | Đã hỗ trợ |
| Route Table | Đã hỗ trợ |
| S3 Bucket | Đã hỗ trợ |
| EC2 | Dự kiến |
| ALB | Dự kiến |
| RDS | Dự kiến |
| Lambda | Dự kiến |

## 4. Luồng xử lý

```mermaid
flowchart TD
    A[Configuration] --> B[Inventory Collector]
    B --> C[Resource Normalizer]
    C --> D[Graph Builder]
    D --> E[Diagram Generator]

    B --> F[inventory.json]
    C --> G[normalized.json]
    D --> H[graph.json]
    E --> I[architecture.png]
```

## 5. Cấu trúc thư mục

```text
Architecture-Diagrams-as-Code/
├── src/
│   └── aws_diagram/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── models.py
│       │   └── normalizer.py
│       ├── diagram/
│       │   ├── __init__.py
│       │   ├── generator.py
│       │   └── graph_builder.py
│       ├── inventory/
│       │   ├── collector.py
│       │   ├── compute.py
│       │   ├── database.py
│       │   ├── load_balancer.py
│       │   ├── network.py
│       │   └── storage.py
│       ├── storage/
│       │   ├── __init__.py
│       │   └── storage.py
│       ├── tracking/
│       │   ├── __init__.py
│       │   ├── comparator.py
│       │   └── snapshot.py
│       ├── config.py
│       ├── pipeline.py
│       └── utils.py
├── examples/
│   ├── __init__.py
│   ├── demo_comparison.py
│   ├── demo_s3.py
│   └── demo_week2.py
├── config/
│   └── settings.yaml
├── scripts/
│   ├── setup.sh
│   └── run.sh
├── tests/
├── specs/
├── docs/
├── output/
├── main.py
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

## 6. Yêu cầu môi trường

- Python 3.12 trở lên.
- Graphviz.
- Git.
- Tài khoản AWS và quyền đọc thông tin tài nguyên.

## 7. Cài đặt và sử dụng

### 7.1. Cài đặt trên AWS CloudShell

```bash
git clone https://github.com/lmh006-alt/Architecture-Diagrams-as-Code.git
cd Architecture-Diagrams-as-Code
bash scripts/setup.sh
```

### 7.2. Cấu hình

Chỉnh sửa file `config/settings.yaml`:

```yaml
aws:
  region: us-east-1
  tags:
    Project: ArchitectureDiagramsAsCode
    Owner: YourName
  resource_types:
    - vpc
    - subnet
    - internet_gateway
    - route_table
    - s3

output:
  directory: output
  diagram_format: png
```

Thay đổi Region và Tags phù hợp với tài nguyên AWS cần thu thập.

Trong phiên bản v0.1, chương trình thu thập cả năm loại tài nguyên đang hỗ trợ. Tùy chọn `resource_types` hiện mới được đọc và kiểm tra cấu hình.

### 7.3. Chạy chương trình

```bash
bash scripts/run.sh
```

Hoặc chạy trực tiếp sau khi kích hoạt môi trường Python:

```bash
python main.py
```

### 7.4. Chạy demo

Sau khi kích hoạt môi trường Python, chạy từ thư mục gốc của dự án để lưu kết quả vào `output/`.

```bash
python -m examples.demo_week2
python -m examples.demo_comparison
python -m examples.demo_s3
```

Demo S3 chỉ tải kết quả lên AWS khi có cờ `--upload`.

### 7.5. Đóng gói và triển khai Lambda tự động

Chạy các lệnh từ thư mục gốc của dự án trên AWS CloudShell.

| Script | Chức năng |
|---|---|
| `setup.sh` | Kiểm tra Python 3.12 trở lên, cài Graphviz nếu thiếu, tạo `.venv` và cài các thư viện cùng mã nguồn dự án. |
| `run.sh` | Kích hoạt `.venv`, kiểm tra Graphviz và `config/settings.yaml`, sau đó chạy `python main.py`. |
| `build_lambda.sh` | Dùng Docker để đóng gói và kiểm thử mã Lambda, sau đó lưu file ZIP trong `/tmp`. |
| `deploy_lambda.sh` | Nhận một file ZIP, sao lưu mã hiện tại, cập nhật và kiểm thử Lambda trên AWS. |

Có thể chạy hai script Lambda độc lập với môi trường `.venv` của `setup.sh` và `run.sh`.

#### Đóng gói Lambda

Cần Bash, Docker đang chạy, Git, `zip`, `unzip`, `tar`, `sha256sum`, `mktemp`, dung lượng trống trong `/tmp` và kết nối mạng để tải Docker image cùng các thư viện.

`build_lambda.sh` không cần tham số. Script dùng `git archive` để lấy `src/aws_diagram/`, `config/` và `lambda_function.py` từ Git HEAD. Hãy commit các thay đổi cần triển khai trước khi đóng gói, kể cả thay đổi trong `config/settings.yaml`.

```bash
bash scripts/build_lambda.sh
```

1. Script dùng image `public.ecr.aws/lambda/python:3.12` trên nền tảng `linux/amd64` để cài `boto3`, `PyYAML`, `diagrams`, `graphviz`, chương trình `dot`, các plugin, thư viện Linux, font DejaVu Sans và cấu hình Fontconfig.
2. Sau khi khởi tạo plugin, script gắn gói ở chế độ chỉ đọc tại `/var/task` trong container không có kết nối mạng, kiểm tra import, tạo sơ đồ EC2 và S3 có nhãn tiếng Việt và kiểm tra chữ ký file PNG.
3. Script tạo ZIP với `lambda_function.py`, `aws_diagram/` và `config/` ở thư mục gốc, kiểm tra tính toàn vẹn và yêu cầu dung lượng giải nén dưới 250 MiB.

Khi thành công, script in đường dẫn ZIP, dung lượng và SHA256, sau đó dọn thư mục build tạm. Giữ lại đường dẫn ở dòng `ZIP:` cho bước triển khai trong cùng phiên CloudShell.

#### Điều kiện triển khai

Cần AWS CLI đã xác thực, `jq`, `curl`, `openssl`, `unzip` và `mktemp`. Tài khoản triển khai cần quyền đọc cấu hình và tải mã Lambda, cập nhật mã, gọi hàm, đọc và ghi gói trên S3, xem và bật/tắt EventBridge Rule.

Script sử dụng các tài nguyên có sẵn tại Region `us-east-1`.

| Thành phần | Giá trị |
|---|---|
| Lambda Function | `diagram-test-lambda` |
| S3 Bucket | `architecture-diagrams-471112592917` |
| EventBridge Rule | `architecture-config-change-rule` |
| Package, Runtime, Architecture | `Zip`, `python3.12`, `x86_64` |
| Handler | `lambda_function.lambda_handler` |
| `GV_PLUGIN_PATH` | `/var/task/lib/graphviz` |
| `FONTCONFIG_PATH` | `/var/task/etc/fonts` |
| `FONTCONFIG_FILE` | `/var/task/etc/fonts/fonts.conf` |

Lambda phải có trạng thái `Active` và lần cập nhật gần nhất phải là `Successful`. Script chỉ cập nhật mã và sẽ dừng nếu cấu hình không phù hợp.

#### Triển khai và kiểm thử

`deploy_lambda.sh` nhận đúng một tham số là đường dẫn đến file ZIP. Thay đường dẫn ví dụ bên dưới bằng đường dẫn thực tế từ bước đóng gói.

```bash
bash scripts/deploy_lambda.sh /tmp/architecture-lambda.A1b2C3d4.zip
```

1. Kiểm tra tính toàn vẹn và cấu trúc ZIP, lưu trạng thái ban đầu của Rule (`ENABLED` hoặc `DISABLED`) và kiểm tra cấu hình Lambda.
2. Tải mã hiện tại, đối chiếu SHA256 với `CodeSha256`, sau đó lưu bản sao `previous.zip` và gói mới `lambda.zip` trên S3 trong cùng thư mục `deployment/<thời gian UTC>-<chuỗi ngẫu nhiên>/`.
3. Kiểm tra lại trạng thái Rule, tạm dừng nếu đang bật và cập nhật mã từ S3 với `RevisionId` đã đọc để tránh ghi đè thay đổi đồng thời.
4. Chờ `aws lambda wait function-updated` hoàn tất, kiểm tra trạng thái Lambda và so sánh `CodeSha256` với SHA256 của ZIP được mã hóa Base64.
5. Gọi Lambda đồng bộ hai lần. Cả hai lần phải trả về mã 200, không có `FunctionError` và đáp ứng các điều kiện bên dưới.

| Sự kiện | Kết quả mong đợi |
|---|---|
| Sự kiện không hợp lệ `{}` | `status` là `skipped` |
| Sự kiện AWS Config mô phỏng thay đổi cấu hình của `diagram-test-lambda` | `status` là `success` và `resource_id` là `diagram-test-lambda` |

**Lưu ý:** Sự kiện hợp lệ dùng tag `Project=ArchitectureDiagramsAsCode` và `Owner=LeMinhHoang`. Đối chiếu với cấu hình trong Git HEAD nếu đã thay đổi tag ở mục 7.2. Phép thử này chạy pipeline thật và ghi kết quả lên S3 với `upload=True`, `init_baseline=False`. Cần có baseline đã được phê duyệt và quyền thực thi pipeline. Phép thử không khởi tạo hay cập nhật baseline.

Sau khi kiểm thử, script kiểm tra lại mã và trạng thái Lambda, khôi phục trạng thái ban đầu của Rule rồi in `Deployment complete`.

#### Xử lý lỗi và rollback

- Nếu có lỗi trong giai đoạn cập nhật, xác minh hoặc kiểm thử, script kiểm tra mã đang chạy. Nếu mã cũ vẫn hoạt động và lần cập nhật thành công, script xác minh lại mã cũ. Nếu cần khôi phục, script dùng `previous.zip`, chờ cập nhật và kiểm tra trạng thái cùng `CodeSha256` trước khi khôi phục Rule.
- Nếu phát hiện mã khác cả hai gói hoặc không xác minh được rollback, script dừng và giữ Rule tạm dừng. Khi thấy `CRITICAL`, kiểm tra Lambda, bản sao trên S3 và thư mục phục hồi được in ra trước khi bật lại Rule. Nếu lỗi xảy ra khi khôi phục Rule, kiểm tra và đưa Rule về trạng thái ban đầu theo thông báo.
- Rollback chỉ áp dụng cho mã Lambda. Các kết quả pipeline đã ghi lên S3 vẫn được giữ lại.

**Trạng thái kiểm thử:** Cơ chế rollback tự động sau khi sửa lỗi chưa được kiểm thử đầy đủ trên AWS.

## 8. Kết quả đầu ra

Các file kết quả được lưu trong thư mục `output/`.

| File | Nội dung |
|---|---|
| inventory.json | Dữ liệu thu thập từ AWS API |
| normalized.json | Dữ liệu tài nguyên đã chuẩn hóa |
| graph.json | Tài nguyên và các mối quan hệ |
| architecture.png | Sơ đồ kiến trúc AWS |

## 9. Kiểm thử

Sau khi kích hoạt môi trường Python:

```bash
python -m pytest tests/ -v
```

## 10. Hướng phát triển

- Mở rộng các loại tài nguyên AWS được hỗ trợ.
- Hoàn thiện cơ chế lựa chọn tài nguyên.
- Cải thiện bố cục sơ đồ kiến trúc.
- Tích hợp AWS Config và Resource Groups.
- Tự động thực thi bằng AWS Lambda và EventBridge.
- Giám sát quá trình thực thi bằng CloudWatch.
- Lưu trữ phiên bản kiến trúc trên Amazon S3.
- Phát hiện sự khác biệt giữa các trạng thái kiến trúc.
