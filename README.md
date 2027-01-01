# Architecture Diagrams as Code

## 1. Giới thiệu

Architecture Diagrams as Code là công cụ tự động thu thập thông tin tài nguyên AWS, xác định mối quan hệ giữa các tài nguyên và sinh sơ đồ kiến trúc tương ứng bằng mã nguồn.

Hệ thống hỗ trợ quản lý phiên bản kiến trúc, so sánh trạng thái hạ tầng hiện tại với kiến trúc đã được phê duyệt (Baseline) và trạng thái của lần thực thi trước (Previous Snapshot).

Thông qua AWS Config, Amazon EventBridge và AWS Lambda, hệ thống có thể tự động cập nhật sơ đồ kiến trúc khi phát hiện sự thay đổi của tài nguyên thuộc phạm vi dự án.

### Thông tin nhóm

- Nhóm chủ đề: DevOps & IaC.
- Giảng viên hướng dẫn: Huỳnh Xuân Phụng.
- Lê Minh Hoàng – 24110216.
- Nguyễn Quốc Trung – 24110364.

## 2. Chức năng chính

- Thu thập tài nguyên AWS theo Region và Tags.
- Chuẩn hóa thông tin tài nguyên.
- Xác định mối quan hệ giữa các tài nguyên.
- Phân nhóm tài nguyên theo VPC và Availability Zone.
- Tự động sinh sơ đồ kiến trúc.
- Xuất dữ liệu tài nguyên và sơ đồ dưới dạng JSON, PNG và HTML tương tác.
- Tạo và quản lý Architecture Snapshot.
- So sánh kiến trúc hiện tại với Baseline và Previous Snapshot.
- Phát hiện tài nguyên và mối quan hệ được thêm, xóa hoặc thay đổi.
- So sánh chi tiết ở cấp thuộc tính tài nguyên.
- Hỗ trợ tự động đóng gói, triển khai và rollback mã Lambda bằng script.
- Lưu trữ kết quả và lịch sử kiến trúc trên Amazon S3.
- Sử dụng S3 Versioning để quản lý phiên bản.
- Tích hợp AWS Config, EventBridge và Lambda để tự động thực thi pipeline.
- Theo dõi quá trình thực thi thông qua Amazon CloudWatch.
- Kiểm thử tự động bằng Pytest và pytest-cov.

## 3. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Boto3 | Truy vấn và tương tác với dịch vụ AWS |
| Diagrams | Cung cấp biểu tượng AWS |
| HTML, SVG, JavaScript | Hiển thị và tương tác với sơ đồ trong trình duyệt |
| Graphviz | Bố trí và xuất sơ đồ |
| PyYAML | Đọc và quản lý cấu hình |
| Pytest | Kiểm thử tự động |
| pytest-cov | Đo độ bao phủ mã nguồn |
| AWS CloudShell | Môi trường thực thi và đóng gói |
| AWS Config | Ghi nhận thay đổi cấu hình tài nguyên |
| Amazon EventBridge | Tiếp nhận và định tuyến sự kiện |
| AWS Lambda | Tự động thực thi Architecture Pipeline |
| Amazon S3 | Lưu trữ snapshot, sơ đồ và lịch sử |
| Amazon CloudWatch | Giám sát và lưu nhật ký thực thi |
| Docker | Đóng gói thư viện tương thích với Lambda |
| Git và GitHub | Quản lý mã nguồn và phối hợp phát triển |

## 4. Tài nguyên AWS hỗ trợ

| Tài nguyên | Trạng thái |
|---|---|
| VPC | Đã hỗ trợ |
| Subnet | Đã hỗ trợ |
| Internet Gateway | Đã hỗ trợ |
| Route Table | Đã hỗ trợ |
| S3 Bucket | Đã hỗ trợ |
| EC2 Instance | Đã hỗ trợ |
| Application Load Balancer | Đã hỗ trợ |
| RDS Instance | Đã hỗ trợ |
| Lambda Function | Đã hỗ trợ |

## 5. Kiến trúc và luồng xử lý

### 5.1. Architecture Pipeline

```mermaid
flowchart TD
    A[Configuration] --> B[Inventory Collector]
    B --> C[Normalize and filter resource types]
    C --> D[Graph Builder]
    B --> B1[inventory.json]
    C --> C1[normalized.json]
    D --> D1[graph.json]
    D --> E[DiagramGenerator]
    E --> P[architecture.png]
    D --> H[HTMLRenderer]
    H --> T[architecture.html]
    D --> F[Snapshot from graph]
    F --> S[snapshot.json]
    S --> G{Upload enabled?}
    G -->|No| O[Local output]
    G -->|Yes| V[Check S3 Versioning and load Baseline]
    V --> I[Compare current with Baseline and Previous]
    J[latest/snapshot.json or Baseline] --> I
    I --> R[comparison_report.json]
    R --> M[Write PNG, HTML, report and snapshot to S3 history]
    P -.-> O
    T -.-> O
    M --> N[Publish latest with snapshot last]

```

### 5.2. Luồng tự động cập nhật kiến trúc

```mermaid
flowchart TD
    A[AWS Resources] --> B[AWS Config]
    B --> C[Amazon EventBridge]
    C --> D[AWS Lambda]
    D --> E{Project Scope Validation}

    E -->|Invalid or unrelated| F[Skip Event]
    E -->|Valid| G[Architecture Pipeline]

    G --> H[Collect AWS Resources]
    H --> I[Generate Diagram and Snapshot]
    I --> J[Compare Architecture]
    J --> K[Amazon S3]

    D --> L[Amazon CloudWatch Logs]
    G --> L
```

AWS Config ghi nhận thay đổi cấu hình tài nguyên. EventBridge định tuyến sự kiện phù hợp đến Lambda. Lambda kiểm tra cấu trúc sự kiện và phạm vi dự án trước khi thực thi pipeline.

Pipeline thu thập lại trạng thái hạ tầng, tạo sơ đồ, tạo snapshot, so sánh kiến trúc và lưu kết quả trên S3.

## 6. Cấu trúc thư mục

Các thư mục và file chính của dự án. Pipeline tạo `output/` khi chạy với cấu hình mặc định.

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
│       │   ├── edge_projection.py
│       │   ├── edge_router.py
│       │   ├── graph_builder.py
│       │   ├── hierarchy.py
│       │   ├── html_renderer.py
│       │   ├── icons.py
│       │   └── layout.py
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
│   ├── demo_large_architecture.py
│   ├── demo_s3.py
│   └── demo_week2.py
├── config/
│   └── settings.yaml
├── scripts/
│   ├── setup.sh
│   ├── run.sh
│   ├── build_lambda.sh
│   └── deploy_lambda.sh
├── tests/
│   ├── core/
│   ├── diagram/
│   ├── inventory/
│   ├── lambda/
│   ├── pipeline/
│   ├── storage/
│   └── tracking/
├── docs/
│   ├── guides/
│   └── reports/
├── output/
├── main.py
├── lambda_function.py
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

### 6.1. Các module vẽ sơ đồ

- `graph_builder.py` tạo đồ thị tài nguyên và quan hệ. `hierarchy.py` dựng cây phân cấp. `icons.py` ánh xạ loại tài nguyên sang biểu tượng AWS.
- `generator.py` dùng `DiagramGenerator` và Graphviz để tổng hợp tài nguyên theo nhóm và vẽ PNG. `html_renderer.py` dùng `HTMLRenderer` để nhúng dữ liệu cho các phạm vi và vẽ SVG tương tác trong trình duyệt.
- `layout.py` dùng `LayoutEngine` để phân loại subnet, chia khu vực, xếp các nhóm và tính vị trí, kích thước, điểm nối của nút theo từng phạm vi.
- `edge_projection.py` ánh xạ hai đầu quan hệ lên các nút đang hiển thị, gộp liên kết và biểu diễn tham chiếu ngoài phạm vi. `edge_router.py` tìm đường nối theo các đoạn ngang, dọc để tránh vật cản.

## 7. Yêu cầu môi trường

- Python 3.12 trở lên.
- Graphviz, bao gồm chương trình dot.
- Git.
- Tài khoản AWS hoặc AWS Academy Learner Lab.
- Thông tin xác thực AWS hợp lệ.
- Quyền IAM phù hợp để đọc tài nguyên AWS.
- Quyền truy cập S3 nếu sử dụng chức năng lưu trữ.
- Docker nếu thực hiện đóng gói Lambda.

Không lưu AWS Access Key, Secret Access Key hoặc Session Token trong mã nguồn và GitHub.

## 8. Cài đặt

### 8.1. AWS CloudShell

```bash
git clone https://github.com/lmh006-alt/Architecture-Diagrams-as-Code.git
cd Architecture-Diagrams-as-Code
bash scripts/setup.sh
```

Script setup thực hiện kiểm tra Python, cài đặt Graphviz nếu cần, tạo môi trường ảo, cài đặt thư viện và package của dự án.

### 8.2. Windows

Cài đặt Python, Git và Graphviz trước khi thực hiện các bước sau.

Mở PowerShell:

```powershell
git clone https://github.com/lmh006-alt/Architecture-Diagrams-as-Code.git
cd Architecture-Diagrams-as-Code

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

Kiểm tra Graphviz:

```powershell
dot -V
```

Nếu không nhận diện được lệnh dot, bổ sung thư mục bin của Graphviz vào biến môi trường PATH.

Kiểm tra thông tin xác thực AWS trước khi chạy pipeline:

```powershell
aws sts get-caller-identity
```

Lệnh trên yêu cầu AWS CLI đã được cài đặt và cấu hình.

### 8.3. Môi trường phát triển và kiểm thử

Kích hoạt môi trường bằng `source .venv/bin/activate` trong Bash hoặc `.\.venv\Scripts\Activate.ps1` trong PowerShell. Dùng môi trường này cho các lệnh `python` bên dưới.

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

Trên Windows, có thể sử dụng trực tiếp Python trong thư mục .venv\Scripts.

Các hướng dẫn sử dụng cần được thực hiện trên nhánh hoặc phiên bản mã nguồn đã tích hợp đầy đủ chức năng tương ứng.

## 9. Cấu hình hệ thống

Chỉnh sửa file config/settings.yaml:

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
    - ec2
    - alb
    - rds
    - lambda

output:
  directory: output
  diagram_format: png

storage:
  bucket: your-s3-bucket
  prefix: architecture
```

| Thuộc tính | Ý nghĩa |
|---|---|
| aws.region | AWS Region cần thu thập tài nguyên |
| aws.tags | Bộ lọc tài nguyên thuộc phạm vi dự án |
| aws.resource_types | Danh sách loại tài nguyên được đưa vào kiến trúc |
| output.directory | Thư mục lưu kết quả |
| output.diagram_format | Định dạng sơ đồ |
| storage.bucket | S3 Bucket lưu trữ kết quả |
| storage.prefix | Prefix quản lý dữ liệu kiến trúc |

Thay đổi Region, Tags và S3 Bucket phù hợp với môi trường triển khai thực tế.

S3 Bucket phải được bật Versioning khi sử dụng chức năng upload.

## 10. Sử dụng chương trình

### 10.1. Sinh sơ đồ và lưu kết quả local

Trên AWS CloudShell:

```bash
bash scripts/run.sh
```

Hoặc sau khi kích hoạt môi trường ảo:

```bash
python main.py
```

Trên Windows:

```powershell
.\.venv\Scripts\python.exe main.py
```

Chế độ mặc định không upload kết quả lên S3.

### 10.2. Khởi tạo Baseline

```bash
python main.py --upload --init-baseline
```

Chỉ sử dụng khi chưa có Baseline và kiến trúc hiện tại đã được nhóm xem xét, phê duyệt.

Không sử dụng tùy chọn này để thay thế Baseline đã được phê duyệt.

### 10.3. So sánh kiến trúc và upload lên S3

```bash
python main.py --upload
```

Chương trình thu thập tài nguyên, sinh sơ đồ, tạo snapshot, so sánh với Baseline và Previous Snapshot, sau đó lưu kết quả lên S3.

Chế độ upload yêu cầu:

- S3 Bucket hợp lệ.
- S3 Versioning được bật.
- Định dạng sơ đồ PNG.
- Baseline đã tồn tại hoặc được khởi tạo hợp lệ.

### 10.4. Tham số dòng lệnh

| Tham số | Chức năng |
|---|---|
| Không có tham số | Sinh sơ đồ và lưu kết quả local |
| --upload | So sánh kiến trúc và lưu kết quả lên S3 |
| --init-baseline | Khởi tạo Baseline nếu chưa tồn tại |
| --help | Hiển thị hướng dẫn sử dụng |

Tham số --init-baseline phải được sử dụng cùng --upload.

### 10.5. Chạy demo

Các ví dụ có thư mục đầu ra riêng. Để thử HTML với dữ liệu giả lập, chạy `python -m examples.demo_large_architecture` và xem `output/demo/<scenario>/architecture.html` cùng `output/demo/summary.json`.

```bash
python -m examples.demo_week2
python -m examples.demo_comparison
python -m examples.demo_s3
```

Demo S3 chỉ tải kết quả lên AWS khi có cờ --upload.

### 10.6. Đọc sơ đồ PNG và HTML

Mở `output/architecture.png` để xem số lượng tài nguyên và quan hệ tổng hợp theo nhóm trên cùng một ảnh.

| Khu vực | Nội dung |
|---|---|
| Region Overview | Region, VPC, S3, Lambda cấp Region và các tài nguyên cấp vùng khác |
| VPC Detail | Internet Gateway, Route Table, AZ, ALB, RDS và Lambda trong VPC |
| AZ/Subnet Detail | Subnet public, private hoặc chưa phân loại, EC2 trong và ngoài subnet cùng tài nguyên cấp subnet |

Mở `output/architecture.html` bằng trình duyệt có bật JavaScript. Trên Windows, chạy từ thư mục gốc dự án trong PowerShell.

```powershell
Start-Process .\output\architecture.html
```

Nếu chạy trên CloudShell, tải file HTML về máy rồi mở trực tiếp. Trang nhúng dữ liệu và biểu tượng, có thể xem ngoại tuyến. Thay `output` bằng `output.directory` nếu đã đổi cấu hình.

1. Từ Region, chọn **VPC → AZ → Subnet** để đi sâu vào từng phạm vi. Chọn một cấp trên thanh đường dẫn, **Quay lại** hoặc **Tổng quan** để điều hướng.
2. Chọn **Tìm tài nguyên** và nhập tên, ID hoặc loại. Mở nhóm để xem từng thành viên. Dùng thẻ **Thông tin** để xem chi tiết rồi trở về **Sơ đồ**.
3. Chọn loại liên kết, hiện tất cả hoặc ẩn tất cả. Dùng **Lọc theo tài nguyên** để xem quan hệ liên quan đến tài nguyên được chọn và **Bỏ chọn** để xóa lựa chọn. Chọn đường nối để xem quan hệ gốc.
4. Dùng **+**, **−** và **Vừa khung** để điều chỉnh tỷ lệ hiển thị.

## 11. Kết quả đầu ra

### 11.1. Kết quả local

| File | Nội dung |
|---|---|
| inventory.json | Dữ liệu tài nguyên thu thập từ AWS |
| normalized.json | Dữ liệu tài nguyên đã chuẩn hóa |
| graph.json | Tài nguyên và mối quan hệ kiến trúc |
| architecture.png | Ảnh tổng hợp luôn được tạo, kể cả khi chọn thêm định dạng khác ở local |
| architecture.html | Sơ đồ phân cấp tương tác |
| snapshot.json | Trạng thái kiến trúc hiện tại |
| comparison_report.json | Báo cáo so sánh khi sử dụng chế độ upload |

### 11.2. Kết quả lưu trữ trên S3

```text
architecture/
├── baseline/
│   └── snapshot.json
├── latest/
│   ├── architecture.png
│   ├── architecture.html
│   ├── snapshot.json
│   └── comparison_report.json
└── history/
    └── <execution-id>/
        ├── architecture.png
        ├── architecture.html
        ├── snapshot.json
        └── comparison_report.json
```

Pipeline dùng `storage.prefix` (mặc định `architecture`). Mỗi `<execution-id>` gồm thời gian UTC và 8 ký tự hex ngẫu nhiên.

1. Kiểm tra Versioning. Nếu thiếu Baseline, pipeline dừng trừ khi có `--upload --init-baseline`. Lệnh tạo dùng `IfNoneMatch="*"` để tránh ghi đè. Nếu có tiến trình khác tạo trước (HTTP 412), pipeline đọc lại Baseline từ S3. Khi chưa có Previous, dùng Baseline cho phép so sánh thứ hai.
2. Kiểm tra file sơ đồ và chuẩn hóa JSON trước khi ghi bốn file vào `history/<execution-id>/`. Sau đó đọc bản cũ của PNG, HTML và báo cáo trong `latest/`.
3. Ghi PNG, HTML, báo cáo rồi mới ghi `latest/snapshot.json` làm mốc cho lần kế tiếp. Nếu lỗi, pipeline cố khôi phục các file đã ghi thành công có bản cũ và báo lỗi. File mới chưa có bản cũ có thể còn lại. Lịch sử không bị xóa và có thể thiếu file nếu lỗi ngay khi ghi lịch sử.

- Baseline: kiến trúc đã được phê duyệt.
- Latest: kết quả thực thi gần nhất.
- History: lịch sử kết quả của các lần thực thi.
- S3 Versioning: hỗ trợ quản lý và khôi phục phiên bản đối tượng.

## 12. Phát hiện thay đổi kiến trúc

Hệ thống thực hiện hai phép so sánh:

| Phép so sánh | Mục đích |
|---|---|
| Baseline Comparison | Phát hiện khác biệt so với kiến trúc đã được phê duyệt |
| Previous Comparison | Phát hiện thay đổi so với lần thực thi trước |

Báo cáo bao gồm các chỉ số:

- Added: tài nguyên được thêm.
- Removed: tài nguyên bị xóa.
- Modified: tài nguyên có thuộc tính thay đổi.
- Unchanged: tài nguyên không thay đổi.
- Added relationships: mối quan hệ được thêm.
- Removed relationships: mối quan hệ bị xóa.

Đối với Route Table, thứ tự danh sách Associations được chuẩn hóa trước khi so sánh nhằm tránh phát hiện thay đổi giả do thứ tự phần tử.

Comparator còn hỗ trợ báo cáo thay đổi chi tiết ở cấp thuộc tính.

## 13. Triển khai tự động trên AWS

Các thành phần triển khai gồm:

- AWS Config Configuration Recorder.
- AWS Config Delivery Channel.
- Amazon EventBridge Rule.
- AWS Lambda Function.
- Amazon S3 Bucket với Versioning.
- Amazon CloudWatch Log Group.

Cấu hình Lambda đã được kiểm thử:

| Thành phần | Giá trị |
|---|---|
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| Handler | lambda_function.lambda_handler |
| Memory | 1024 MB |
| Timeout | 120 giây |
| Ephemeral Storage | 512 MB |

Lambda sử dụng thư mục /tmp để lưu dữ liệu trung gian. Graphviz, thư viện Linux và font chữ cần được đóng gói tương thích với môi trường Lambda.

Tham khảo tài liệu [Hướng dẫn đóng gói và triển khai Lambda](docs/reports/week_3/trung/lambda-deployment.md).

### 13.1. Đóng gói và triển khai Lambda tự động

Chạy các lệnh từ thư mục gốc của dự án trên AWS CloudShell.

| Script | Chức năng |
|---|---|
| setup.sh | Kiểm tra Python 3.12 trở lên, cài Graphviz nếu thiếu, tạo .venv và cài các thư viện cùng mã nguồn dự án. |
| run.sh | Kích hoạt .venv, kiểm tra Graphviz và config/settings.yaml, sau đó chạy python main.py. |
| build_lambda.sh | Dùng Docker để đóng gói và kiểm thử mã Lambda, sau đó lưu file ZIP trong /tmp. |
| deploy_lambda.sh | Nhận một file ZIP, sao lưu mã hiện tại, cập nhật và kiểm thử Lambda trên AWS. |

Có thể chạy hai script Lambda độc lập với môi trường .venv của setup.sh và run.sh.

### Đóng gói Lambda

Cần Bash, Docker đang chạy, Git, zip, unzip, tar, sha256sum, mktemp, dung lượng trống trong /tmp và kết nối mạng để tải Docker image cùng các thư viện.

build_lambda.sh không cần tham số. Script dùng git archive để lấy src/aws_diagram/, config/ và lambda_function.py từ Git HEAD. Kiểm tra HEAD đã chứa phiên bản cần đóng gói, kể cả config/settings.yaml. Khi merge chưa hoàn tất, script không lấy thay đổi trong working tree hoặc index.

```bash
bash scripts/build_lambda.sh
```

1. Script dùng image public.ecr.aws/lambda/python:3.12 trên nền tảng linux/amd64 để cài boto3, PyYAML, diagrams, graphviz, chương trình dot, các plugin, thư viện Linux, font DejaVu Sans và cấu hình Fontconfig.
2. Sau khi khởi tạo plugin, script gắn gói ở chế độ chỉ đọc tại /var/task trong container không có kết nối mạng, kiểm tra import, tạo sơ đồ EC2 và S3 có nhãn tiếng Việt và kiểm tra chữ ký file PNG.
3. Script tạo ZIP với lambda_function.py, aws_diagram/ và config/ ở thư mục gốc, kiểm tra tính toàn vẹn và yêu cầu dung lượng giải nén dưới 250 MiB.

Khi thành công, script in đường dẫn ZIP, dung lượng và SHA256, sau đó dọn thư mục build tạm. Giữ lại đường dẫn ở dòng ZIP: cho bước triển khai trong cùng phiên CloudShell.

### Điều kiện triển khai

Cần AWS CLI đã xác thực, jq, curl, openssl, unzip và mktemp. Tài khoản triển khai cần quyền đọc cấu hình và tải mã Lambda, cập nhật mã, gọi hàm, đọc và ghi gói trên S3, xem và bật/tắt EventBridge Rule.

Script sử dụng các tài nguyên có sẵn tại Region us-east-1.

| Thành phần | Giá trị |
|---|---|
| Lambda Function | diagram-test-lambda |
| S3 Bucket | architecture-diagrams-471112592917 |
| EventBridge Rule | architecture-config-change-rule |
| Package, Runtime, Architecture | Zip, python3.12, x86_64 |
| Handler | lambda_function.lambda_handler |
| GV_PLUGIN_PATH | /var/task/lib/graphviz |
| FONTCONFIG_PATH | /var/task/etc/fonts |
| FONTCONFIG_FILE | /var/task/etc/fonts/fonts.conf |

Lambda phải có trạng thái Active và lần cập nhật gần nhất phải là Successful. Script chỉ cập nhật mã và sẽ dừng nếu cấu hình không phù hợp.

### Triển khai và kiểm thử

deploy_lambda.sh nhận đúng một tham số là đường dẫn đến file ZIP. Thay đường dẫn ví dụ bên dưới bằng đường dẫn thực tế từ bước đóng gói.

```bash
bash scripts/deploy_lambda.sh /tmp/architecture-lambda.A1b2C3d4.zip
```

1. Kiểm tra tính toàn vẹn và cấu trúc ZIP, lưu trạng thái ban đầu của Rule (ENABLED hoặc DISABLED) và kiểm tra cấu hình Lambda.
2. Tải mã hiện tại, đối chiếu SHA256 với CodeSha256, sau đó lưu bản sao previous.zip và gói mới lambda.zip trên S3 trong cùng thư mục `deployment/<thời gian UTC>-<chuỗi ngẫu nhiên>/`.
3. Kiểm tra lại trạng thái Rule, tạm dừng nếu đang bật và cập nhật mã từ S3 với RevisionId đã đọc để tránh ghi đè thay đổi đồng thời.
4. Chờ aws lambda wait function-updated hoàn tất, kiểm tra trạng thái Lambda và so sánh CodeSha256 với SHA256 của ZIP được mã hóa Base64.
5. Gọi Lambda đồng bộ hai lần. Cả hai lần phải trả về mã 200, không có FunctionError và đáp ứng các điều kiện bên dưới.

| Sự kiện | Kết quả mong đợi |
|---|---|
| Sự kiện không hợp lệ {} | status là skipped |
| Sự kiện AWS Config mô phỏng thay đổi cấu hình của diagram-test-lambda | status là success và resource_id là diagram-test-lambda |

Lưu ý: Sự kiện hợp lệ dùng tag Project=ArchitectureDiagramsAsCode và Owner=LeMinhHoang. Đối chiếu với cấu hình trong Git HEAD nếu đã thay đổi tag ở mục 9. Phép thử này chạy pipeline thật và ghi kết quả lên S3 với upload=True, init_baseline=False. Cần có baseline đã được phê duyệt và quyền thực thi pipeline. Phép thử không khởi tạo hay cập nhật baseline.

Sau khi kiểm thử, script kiểm tra lại mã và trạng thái Lambda, khôi phục trạng thái ban đầu của Rule rồi in Deployment complete.

### Xử lý lỗi và rollback

- Nếu có lỗi trong giai đoạn cập nhật, xác minh hoặc kiểm thử, script kiểm tra mã đang chạy. Nếu mã cũ vẫn hoạt động và lần cập nhật thành công, script xác minh lại mã cũ. Nếu cần khôi phục, script dùng previous.zip, chờ cập nhật và kiểm tra trạng thái cùng CodeSha256 trước khi khôi phục Rule.
- Nếu phát hiện mã khác cả hai gói hoặc không xác minh được rollback, script dừng và giữ Rule tạm dừng. Khi thấy CRITICAL, kiểm tra Lambda, bản sao trên S3 và thư mục phục hồi được in ra trước khi bật lại Rule. Nếu lỗi xảy ra khi khôi phục Rule, kiểm tra và đưa Rule về trạng thái ban đầu theo thông báo.
- Rollback chỉ áp dụng cho mã Lambda. Các kết quả pipeline đã ghi lên S3 vẫn được giữ lại.

Trạng thái kiểm thử: Cơ chế rollback tự động sau khi sửa lỗi chưa được kiểm thử đầy đủ trên AWS.

## 14. Kiểm thử

Chạy toàn bộ bộ kiểm thử:

```bash
python -m pytest -v
```

Đo độ bao phủ mã nguồn:

```bash
python -m pytest -v --cov=aws_diagram --cov=lambda_function --cov-report=term-missing
```

### Kết quả local sau tích hợp trên `week4-final` (01/01/2027)

| Chỉ số | Kết quả |
|---|---:|
| Đạt / tổng số | 169 / 169 |
| Thất bại | 0 |
| Câu lệnh được đo | 2147 |
| Câu lệnh chưa được bao phủ | 750 |
| Statement coverage | **65%** |

Phạm vi đo gồm `aws_diagram` và `lambda_function`. Pytest-cov đo mã Python, không đo thao tác JavaScript trong trình duyệt. Các module còn nhiều nhánh cần kiểm thử gồm `edge_router.py` (25%), `edge_projection.py` (33%) và `layout.py` (42%).

Các nhóm kiểm thử bao gồm thu thập tài nguyên, chuẩn hóa dữ liệu, xây dựng graph, sinh sơ đồ, quản lý cấu hình, snapshot, comparator, S3 Storage, pipeline và Lambda handler.

### Stress Test 9 với dữ liệu giả lập

Sơ đồ HTML có **201 tài nguyên, 2436 quan hệ, 43 phạm vi hiển thị và 0 cảnh báo định tuyến**. Đây là kết quả mô phỏng riêng, không phải số liệu thu thập từ AWS hoặc số ca pytest.

### Kết quả AWS của phiên bản trước tích hợp

Các số liệu dưới đây thuộc đợt kiểm thử trước. Bản `week4-final` chỉ được kiểm thử local trong lần cập nhật này.

- Năm lần gọi Lambda liên tiếp trong kiểm thử độ ổn định đều thành công.
- Thời gian thực thi trung bình khoảng 3,04 giây trong đợt kiểm thử này.
- Khắc phục ba lỗi liên quan đến so sánh snapshot và xử lý sự kiện không hợp lệ.
- Hai lần kiểm thử pipeline sau khi triển khai bản sửa lỗi đều thành công.
- Báo cáo so sánh cuối cùng ghi nhận 14 tài nguyên không thay đổi và không có tài nguyên hoặc mối quan hệ được thêm, xóa hay sửa đổi.
- Baseline được bảo toàn sau quá trình kiểm thử.

## 15. Giới hạn và lưu ý

- Hệ thống chỉ hỗ trợ các loại tài nguyên đã được triển khai trong mã nguồn.
- Kết quả phụ thuộc vào quyền IAM và phạm vi thu thập tài nguyên.
- Sự kiện ngoài phạm vi dự án hoặc không hợp lệ được bỏ qua.
- Chưa kiểm chứng đầy đủ các trường hợp nhiều Lambda invocation thực thi đồng thời.
- Việc cập nhật nhiều đối tượng trên S3 chưa bảo đảm tính nguyên tử.
- Không ghi đè hoặc khởi tạo lại Baseline đã được phê duyệt.
- Không đưa thông tin xác thực AWS và gói triển khai dung lượng lớn lên GitHub.
- Theo dõi chi phí AWS và dừng môi trường Learner Lab khi không sử dụng.

## 16. Tài liệu dự án

- [Hướng dẫn triển khai và vận hành trên AWS](docs/guides/aws-deployment.md)
- [Báo cáo tuần 1](docs/reports/week_1/week_1.md)
- [Worklog tuần 2 – Lê Minh Hoàng](docs/reports/week_2/hoang/worklog.md)
- [Worklog tuần 2 – Nguyễn Quốc Trung](docs/reports/week_2/trung/worklog.md)
- [Worklog tuần 3 – Nguyễn Quốc Trung](docs/reports/week_3/trung/worklog.md)
- [Hướng dẫn triển khai Lambda](docs/reports/week_3/trung/lambda-deployment.md)
- [Worklog tuần 4 – Nguyễn Quốc Trung](docs/reports/week_4/trung/worklog.md)
- [Demo tuần 4](docs/reports/week_4/trung/demo-guide.md)
- [Worklog tuần 4 – Lê Minh Hoàng](docs/reports/week_4/hoang/worklog.md)

## 17. Định hướng phát triển

- Mở rộng danh sách tài nguyên AWS được hỗ trợ.
- Cải thiện bố cục sơ đồ đối với kiến trúc có quy mô lớn.
- Hoàn thiện kiểm thử quy trình tự động đóng gói, triển khai và rollback Lambda.
- Cải thiện khả năng xử lý các sự kiện đồng thời.
- Hoàn thiện cơ chế lưu trữ kết quả và phục hồi khi xảy ra lỗi.
- Tăng độ bao phủ kiểm thử đối với các trường hợp ngoại lệ.
