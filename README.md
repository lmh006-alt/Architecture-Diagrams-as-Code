# Architecture Diagrams as Code

## 1. Giới thiệu

Đề tài: Architecture Diagrams as Code: Auto-Generating Diagrams from Running AWS Resources.

Nhóm đề tài: DevOps & Infrastructure as Code (IaC).

Mục tiêu của dự án là xây dựng công cụ tự động thu thập thông tin tài nguyên đang hoạt động trên AWS, xác định mối quan hệ giữa các tài nguyên và sinh sơ đồ kiến trúc tương ứng.

Hệ thống hướng đến khả năng tự động cập nhật sơ đồ, lưu trữ các phiên bản kiến trúc và phát hiện sự khác biệt giữa kiến trúc thực tế với kiến trúc thiết kế.

### Thành viên thực hiện

| Họ và tên | MSSV |
|---|---|
| Lê Minh Hoàng | 24110216 |
| Nguyễn Quốc Trung | 24110364 |

Giảng viên hướng dẫn: Huỳnh Xuân Phụng.

## 2. Công nghệ sử dụng

- Python
- Boto3 (AWS SDK for Python)
- Diagrams
- Graphviz
- PyYAML
- Pytest
- AWS CloudShell
- Git và GitHub

Các dịch vụ dự kiến tích hợp trong những giai đoạn tiếp theo:

- AWS Lambda
- Amazon EventBridge
- Amazon S3
- AWS Config
- AWS Resource Groups
- Amazon CloudWatch

## 3. Chức năng hiện tại (v0.1)

- Thu thập tài nguyên AWS thông qua API.
- Lọc tài nguyên theo Region và Tags.
- Chuẩn hóa dữ liệu tài nguyên.
- Xác định mối quan hệ giữa các tài nguyên.
- Phân nhóm tài nguyên theo VPC và Availability Zone.
- Sinh sơ đồ kiến trúc bằng Diagrams và Graphviz.
- Xuất dữ liệu trung gian dưới dạng JSON.
- Đọc cấu hình từ file YAML.

### Tài nguyên đang hỗ trợ

| Tài nguyên | Trạng thái |
|---|---|
| VPC | Đã triển khai |
| Subnet | Đã triển khai |
| Internet Gateway | Đã triển khai |
| Route Table | Đã triển khai |
| S3 Bucket | Đã triển khai |
| EC2 | Dự kiến |
| Application Load Balancer | Dự kiến |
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
│       ├── inventory/
│       │   ├── __init__.py
│       │   ├── collector.py
│       │   ├── network.py
│       │   └── storage.py
│       ├── normalizer.py
│       ├── graph_builder.py
│       ├── generator.py
│       ├── models.py
│       ├── config.py
│       └── utils.py
├── config/
│   └── settings.yaml
├── scripts/
│   ├── setup.sh
│   └── run.sh
├── tests/
│   ├── fixtures/
│   ├── test_inventory.py
│   ├── test_normalization.py
│   ├── test_relationship.py
│   └── test_diagram.py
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
- Tài khoản AWS hoặc AWS Learner Lab.
- Quyền đọc thông tin các tài nguyên AWS cần thu thập.

## 7. Cài đặt và sử dụng

### 7.1. Cài đặt trên AWS CloudShell

Sau khi clone repository và truy cập thư mục project, chạy:

```bash
bash scripts/setup.sh
```

### 7.2. Cấu hình

Chỉnh sửa file `config/settings.yaml`:

```yaml
aws:
  region: us-east-1
  tags:
    Project: ArchitectureDiagramsAsCode
    Owner: LeMinhHoang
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

Region và Tags được sử dụng để xác định phạm vi thu thập tài nguyên.

Trong phiên bản v0.1, chương trình thu thập cả năm loại tài nguyên đang hỗ trợ. Tùy chọn resource_types mới được đọc và kiểm tra cấu hình.

### 7.3. Chạy chương trình

```bash
bash scripts/run.sh
```

Hoặc chạy trực tiếp sau khi kích hoạt môi trường Python:

```bash
python main.py
```

## 8. Kết quả đầu ra

Các file kết quả được lưu trong thư mục `output/`.

| File | Nội dung |
|---|---|
| inventory.json | Dữ liệu thu thập từ AWS API |
| normalized.json | Dữ liệu tài nguyên đã chuẩn hóa |
| graph.json | Danh sách tài nguyên và các mối quan hệ |
| architecture.png | Sơ đồ kiến trúc AWS |

## 9. Kiểm thử

Chạy toàn bộ các bài kiểm thử:

```bash
python -m pytest tests/ -v
```

Kết quả kiểm thử trên môi trường local ngày 12/12/2026:

| Module | Số test | Kết quả |
|---|---:|---|
| Inventory | 3 | PASS |
| Normalizer | 2 | PASS |
| Graph Builder | 3 | PASS |
| Diagram Generator | 1 | PASS |
| Tổng cộng | 9 | PASS |

Các bài kiểm thử hiện tại sử dụng dữ liệu giả lập.


## 10. Hạn chế hiện tại

- Chưa xác nhận toàn bộ luồng xử lý trên AWS CloudShell.
- Chưa hỗ trợ đầy đủ các loại tài nguyên AWS.
- Bố cục sơ đồ còn phụ thuộc vào Graphviz.
- Cơ chế lựa chọn loại tài nguyên chưa hoàn thiện.
- Chưa triển khai tự động kích hoạt bằng EventBridge.
- Chưa triển khai lưu trữ phiên bản và so sánh kiến trúc.
