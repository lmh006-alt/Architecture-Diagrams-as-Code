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
