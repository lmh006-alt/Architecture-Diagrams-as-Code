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
- Xuất dữ liệu tài nguyên và sơ đồ dưới dạng JSON và hình ảnh.
- Tạo và quản lý Architecture Snapshot.
- So sánh kiến trúc hiện tại với Baseline và Previous Snapshot.
- Phát hiện tài nguyên và mối quan hệ được thêm, xóa hoặc thay đổi.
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
| Diagrams | Xây dựng sơ đồ kiến trúc |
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
    B --> C[Resource Normalizer]
    C --> D[Graph Builder]
    D --> E[Diagram Generator]
    E --> F[Snapshot Generator]

    B --> B1[inventory.json]
    C --> C1[normalized.json]
    D --> D1[graph.json]
    E --> E1[architecture.png]
    F --> F1[snapshot.json]

    F --> G{Upload enabled?}
    G -->|No| H[Local Output]
    G -->|Yes| I[Architecture Comparator]

    J[Baseline Snapshot] --> I
    K[Previous Snapshot] --> I

    I --> L[Comparison Report]
    L --> M[S3 Storage]
    E1 --> M
    F1 --> M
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

```text
Architecture-Diagrams-as-Code/
├── src/
│   └── aws_diagram/
│       ├── inventory/
│       │   ├── collector.py
│       │   ├── compute.py
│       │   ├── database.py
│       │   ├── load_balancer.py
│       │   ├── network.py
│       │   └── storage.py
│       ├── comparator.py
│       ├── config.py
│       ├── generator.py
│       ├── graph_builder.py
│       ├── models.py
│       ├── normalizer.py
│       ├── pipeline.py
│       ├── snapshot.py
│       ├── storage.py
│       └── utils.py
├── config/
│   └── settings.yaml
├── scripts/
│   ├── setup.sh
│   └── run.sh
├── tests/
├── specs/
├── docs/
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

## 7. Yêu cầu môi trường

- Python 3.12 trở lên.
- Graphviz, bao gồm chương trình `dot`.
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

Nếu không nhận diện được lệnh `dot`, bổ sung thư mục bin của Graphviz vào biến môi trường PATH.

Kiểm tra thông tin xác thực AWS trước khi chạy pipeline:

```powershell
aws sts get-caller-identity
```

Lệnh trên yêu cầu AWS CLI đã được cài đặt và cấu hình.

### 8.3. Môi trường phát triển và kiểm thử

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

Trên Windows, có thể sử dụng trực tiếp Python trong thư mục `.venv\Scripts`.

Các hướng dẫn sử dụng cần được thực hiện trên nhánh hoặc phiên bản mã nguồn đã tích hợp đầy đủ chức năng tương ứng.

## 9. Cấu hình hệ thống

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

Tham số `--init-baseline` phải được sử dụng cùng `--upload`.

## 11. Kết quả đầu ra

### 11.1. Kết quả local

| File | Nội dung |
|---|---|
| inventory.json | Dữ liệu tài nguyên thu thập từ AWS |
| normalized.json | Dữ liệu tài nguyên đã chuẩn hóa |
| graph.json | Tài nguyên và mối quan hệ kiến trúc |
| architecture.png | Sơ đồ kiến trúc với cấu hình PNG mặc định |
| snapshot.json | Trạng thái kiến trúc hiện tại |
| comparison_report.json | Báo cáo so sánh khi sử dụng chế độ upload |

### 11.2. Kết quả lưu trữ trên S3

```text
architecture/
├── baseline/
│   └── snapshot.json
├── latest/
│   ├── architecture.png
│   ├── snapshot.json
│   └── comparison_report.json
└── history/
    └── <execution-id>/
        ├── architecture.png
        ├── snapshot.json
        └── comparison_report.json
```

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

Lambda sử dụng thư mục `/tmp` để lưu dữ liệu trung gian. Graphviz, thư viện Linux và font chữ cần được đóng gói tương thích với môi trường Lambda.

Tham khảo tài liệu [Hướng dẫn đóng gói và triển khai Lambda](docs/reports/week_3/trung/lambda-deployment.md).

## 14. Kiểm thử

Chạy toàn bộ bộ kiểm thử:

```bash
python -m pytest -v
```

Đo độ bao phủ mã nguồn:

```bash
python -m pytest -v --cov=aws_diagram --cov=lambda_function --cov-report=term-missing
```

### Kết quả kiểm thử trên nhánh week4-trung ngày 24/12/2026

| Chỉ số | Kết quả |
|---|---:|
| Tổng số test case | 158 |
| Passed | 158 |
| Failed | 0 |
| Tổng số câu lệnh được đo | 887 |
| Số câu lệnh chưa được bao phủ | 27 |
| Statement coverage | 97% |

Các nhóm kiểm thử bao gồm thu thập tài nguyên, chuẩn hóa dữ liệu, xây dựng graph, sinh sơ đồ, quản lý cấu hình, snapshot, comparator, S3 Storage, pipeline và Lambda handler.

### Kết quả kiểm thử trên AWS

- Năm lần gọi Lambda liên tiếp trong kiểm thử độ ổn định đều thành công.
- Thời gian thực thi trung bình khoảng 3,04 giây trong đợt kiểm thử này.
- Khắc phục ba lỗi liên quan đến so sánh snapshot và xử lý sự kiện không hợp lệ.
- Hai lần kiểm thử pipeline sau khi triển khai bản sửa lỗi đều thành công.
- Báo cáo so sánh cuối cùng ghi nhận 14 tài nguyên không thay đổi và không có tài nguyên hoặc mối quan hệ được thêm, xóa hay sửa đổi.
- Baseline được bảo toàn sau quá trình kiểm thử.

Các kết quả trên được ghi nhận trong quá trình phát triển và cần được kiểm chứng lại sau khi tích hợp toàn bộ mã nguồn của nhóm.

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

## 17. Định hướng phát triển

- Mở rộng danh sách tài nguyên AWS được hỗ trợ.
- Cải thiện bố cục sơ đồ đối với kiến trúc có quy mô lớn.
- Tự động hóa quy trình đóng gói và triển khai Lambda.
- Cải thiện khả năng xử lý các sự kiện đồng thời.
- Hoàn thiện cơ chế lưu trữ kết quả và phục hồi khi xảy ra lỗi.
- Tăng độ bao phủ kiểm thử đối với các trường hợp ngoại lệ.