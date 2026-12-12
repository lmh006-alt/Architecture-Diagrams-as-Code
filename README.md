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

### 9.1. Kiểm thử trên môi trường local

Chạy toàn bộ các bài kiểm thử:

```bash
python -m pytest tests/ -v
```

Kết quả kiểm thử ngày 12/12/2026:

| Module | Số test | Kết quả |
|---|---:|---|
| Inventory | 3 | PASS |
| Normalizer | 2 | PASS |
| Graph Builder | 3 | PASS |
| Diagram Generator | 1 | PASS |
| Tổng cộng | 9 | PASS |

Thời gian thực thi: 5.53 giây.

Các bài kiểm thử trên môi trường local sử dụng dữ liệu giả lập.

### 9.2. Kiểm thử trên AWS CloudShell

Môi trường triển khai:

- AWS Learner Lab.
- Region: us-east-1.
- Hệ điều hành: Amazon Linux 2023.
- Python: 3.13.18.
- Graphviz: 2.44.0.
- Boto3: 1.44.23.
- Diagrams: 0.25.1.

Cài đặt môi trường và chạy chương trình:

```bash
bash scripts/setup.sh
bash scripts/run.sh
```

Chương trình đã thực hiện thành công toàn bộ luồng xử lý, từ thu thập dữ liệu qua AWS API đến sinh sơ đồ kiến trúc.

Kết quả thu thập ban đầu:

| Loại tài nguyên | Số lượng |
|---|---:|
| VPC | 1 |
| Subnet | 4 |
| Internet Gateway | 1 |
| Route Table | 2 |
| S3 Bucket | 1 |
| Tổng tài nguyên | 9 |
| Tổng mối quan hệ | 12 |

### 9.3. Kiểm thử thay đổi hạ tầng

Thực hiện ba kịch bản kiểm thử trên AWS thực tế:

| Kịch bản | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| Sinh sơ đồ ban đầu | Hiển thị 9 tài nguyên | Hiển thị 9 tài nguyên | PASS |
| Thêm Private Subnet | Hiển thị 10 tài nguyên | Hiển thị 10 tài nguyên | PASS |
| Xóa Private Subnet vừa tạo | Trở về 9 tài nguyên | Hiển thị 9 tài nguyên | PASS |

Tài nguyên được sử dụng để kiểm thử thay đổi:

- Tên: diagram-private-3.
- CIDR: 10.0.5.0/24.
- Availability Zone: us-east-1b.
- Project: ArchitectureDiagramsAsCode.
- Owner: LeMinhHoang.

Sau mỗi lần thay đổi hạ tầng, chương trình được chạy lại mà không chỉnh sửa mã nguồn.

Kết quả cho thấy chương trình có khả năng:

- Thu thập tài nguyên AWS thực tế.
- Tự động nhận diện tài nguyên mới.
- Loại bỏ tài nguyên không còn tồn tại khỏi sơ đồ.
- Xác định mối quan hệ giữa các tài nguyên.
- Phân nhóm tài nguyên theo VPC và Availability Zone.
- Điều chỉnh sơ đồ theo trạng thái hạ tầng hiện tại.

### 9.4. Kết luận kiểm thử

Prototype v0.1 đã vượt qua 9 bài kiểm thử local và 3 kịch bản kiểm thử trên AWS thực tế.

Chương trình đáp ứng mục tiêu thu thập tài nguyên và sinh sơ đồ kiến trúc động trong phạm vi năm loại tài nguyên đang hỗ trợ.


## 10. Hạn chế hiện tại

- Chưa hỗ trợ đầy đủ các loại tài nguyên AWS.
- Bố cục sơ đồ còn phụ thuộc vào Graphviz.
- Cơ chế lựa chọn loại tài nguyên chưa hoàn thiện.
- Chưa triển khai tự động kích hoạt bằng EventBridge.
- Chưa triển khai lưu trữ phiên bản và so sánh kiến trúc.
