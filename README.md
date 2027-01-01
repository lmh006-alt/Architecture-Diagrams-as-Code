# Architecture Diagrams as Code

Công cụ thu thập tài nguyên AWS, chuẩn hóa inventory, xây dựng đồ thị quan hệ và xuất hai dạng sơ đồ kiến trúc: PNG tổng quan và HTML tương tác. Dự án cũng lưu snapshot, so sánh thay đổi kiến trúc và hỗ trợ lưu kết quả lên Amazon S3.

## 1. Chức năng

- Thu thập tài nguyên AWS theo Region và Tags.
- Chuẩn hóa dữ liệu và xây dựng `ArchitectureGraph`.
- Xuất `architecture.png`: một sơ đồ tổng quan Graphviz với ba khu vực cố định (Region Overview, VPC Detail, AZ / Subnet Detail); tài nguyên cùng loại được gom thành `×N`.
- Xuất `architecture.html`: Architecture Explorer tương tác, hỗ trợ phân cấp, điều hướng, lọc quan hệ và xem nhóm tài nguyên.
- Xuất JSON phục vụ kiểm tra và tái sử dụng dữ liệu: inventory, normalized, graph và snapshot.
- So sánh trạng thái hiện tại với Baseline và lần chạy trước.
- Lưu PNG, HTML, snapshot và comparison report lên S3 theo `latest/` và `history/`; Baseline được bảo vệ khỏi ghi đè.
- AWS Config → EventBridge → Lambda có thể kích hoạt pipeline khi tài nguyên thuộc phạm vi dự án thay đổi.

## 2. Công nghệ và yêu cầu

- Python 3.12+
- AWS CLI và thông tin xác thực AWS có quyền đọc các loại tài nguyên được cấu hình
- Graphviz (`dot`) cho PNG
- Docker cho đóng gói Lambda
- Bash, Git, ZIP/Unzip và các tiện ích hệ thống được script kiểm tra
- Python packages: boto3, PyYAML, diagrams, graphviz, pytest

Cài thư viện:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

## 3. Cấu hình

Chỉnh `config/settings.yaml`:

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
    - ec2
    - alb
    - rds
    - lambda

output:
  directory: output
  diagram_format: png

storage:
  bucket: architecture-diagrams-471112592917
  prefix: architecture
```

Thay Region, Tags và bucket theo môi trường được cấp. Không commit AWS credentials, access key hoặc secret key vào Git.

## 4. Chạy local

Tạo môi trường và cài dependencies:

```bash
bash scripts/setup.sh
```

Chạy pipeline offline-upload (chỉ tạo file local, không upload S3):

```bash
bash scripts/run.sh
```

Hoặc:

```bash
python main.py
```

Một lần chạy sử dụng chung một `ArchitectureGraph` để tạo PNG, HTML và snapshot. Thư mục `output/` mặc định gồm:

```text
output/
├── inventory.json
├── normalized.json
├── graph.json
├── architecture.png
├── architecture.html
└── snapshot.json
```

Khi bật upload, pipeline tạo thêm `comparison_report.json` trong output.

## 5. Kiểm thử

Chạy toàn bộ test với thư mục tạm nằm trong repository (hữu ích trên Windows nếu thư mục Temp hệ thống bị hạn chế quyền):

```powershell
python -m pytest -q --basetemp=".venv/pytest-final-run"
```

Kết quả refactor được ghi nhận trong quá trình phát triển: 169 tests passed. Stress Test 9: 201 resources, 2,436 relationships, 10 VPC, 6 AZ, 26 Subnets; không có routing warnings trong lần kiểm thử được báo cáo.

## 6. Upload S3 và Baseline

Chỉ dùng `--upload` khi đã xác nhận bucket, quyền IAM, S3 Versioning và Baseline.

```bash
python main.py --upload
```

Khởi tạo Baseline chỉ khi kiến trúc hiện tại đã được kiểm tra và phê duyệt:

```bash
python main.py --upload --init-baseline
```

Không chạy `--init-baseline` chỉ để thử nghiệm. Baseline được tạo theo cơ chế không ghi đè. Các object S3 không tạo thành một giao dịch nguyên tử; cơ chế phục hồi khi upload lỗi không bảo đảm tuyệt đối khi có nhiều Lambda chạy đồng thời hoặc khi chính thao tác phục hồi thất bại.

Cấu trúc lưu trữ:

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
    └── <run-id>/
        ├── architecture.png
        ├── architecture.html
        ├── snapshot.json
        └── comparison_report.json
```

## 7. Đóng gói Lambda

`build_lambda.sh` dùng `git archive HEAD`; do đó mọi thay đổi cần triển khai phải được commit trước. Chạy trên AWS CloudShell hoặc Linux có Docker:

```bash
bash scripts/build_lambda.sh
```

Script tạo ZIP trong `/tmp`, cài dependencies trong container Lambda Python 3.12 Linux x86_64, đóng gói Graphviz binary/plugins, font, icon assets và kiểm tra import/render smoke test. Ghi lại đường dẫn `ZIP:` và SHA256 được in ở cuối.

## 8. Triển khai và kiểm thử Lambda

Trước khi chạy deploy:

1. Xác nhận function `diagram-test-lambda`, EventBridge rule `architecture-config-change-rule` và bucket đã tồn tại tại `us-east-1`.
2. Xác nhận S3 Versioning đang Enabled.
3. Xác nhận `architecture/baseline/snapshot.json` đã tồn tại và được phê duyệt.
4. Xác nhận Lambda có runtime `python3.12`, kiến trúc `x86_64`, handler `lambda_function.lambda_handler` và các biến môi trường Graphviz/Fontconfig theo script.
5. Xác nhận IAM cho phép Lambda đọc inventory cần thiết và ghi object vào prefix `architecture/`.

Chạy:

```bash
bash scripts/deploy_lambda.sh /tmp/architecture-lambda.<suffix>.zip
```

Deploy script sao lưu ZIP Lambda hiện tại lên S3, tạm dừng EventBridge rule trong lúc cập nhật, kiểm tra checksum, gọi Lambda với một event không hợp lệ (mong đợi `skipped`) và một event AWS Config mô phỏng hợp lệ (mong đợi `success`). Event hợp lệ chạy pipeline thật với upload lên S3; script kiểm tra các object Latest và History. Script không khởi tạo Baseline.

**Lưu ý tác động:** bài kiểm tra event hợp lệ tạo một History run mới và cập nhật `latest/` trong bucket. Nó không chỉ là kiểm thử giả lập. Script cố gắng rollback mã Lambda khi cập nhật/kiểm thử thất bại và khôi phục trạng thái EventBridge ban đầu; rollback mã không xóa các object pipeline đã ghi lên S3. Cơ chế rollback cần được đánh giá thận trọng và chưa thay thế quy trình khôi phục thủ công khi chính rollback thất bại.

## 9. Lambda và EventBridge

Handler: `lambda_function.lambda_handler`. Lambda chỉ xử lý event có source `aws.config`, detail-type `Config Configuration Item Change` và message type `ConfigurationItemChangeNotification`. Tài nguyên ngoài phạm vi project tags hoặc không có trong snapshot hiện tại sẽ bị bỏ qua.

Lambda cần package Graphviz tương thích Linux, plugin, shared libraries, fonts và toàn bộ package Python. Không dùng ZIP build trên Windows để triển khai trực tiếp.

## 10. Examples và tài liệu

- `examples/`: các script demo và tạo dữ liệu kiến trúc mẫu.
- `docs/`: hướng dẫn triển khai, báo cáo và minh chứng theo tuần.
- `tests/`: kiểm thử unit, pipeline, storage và diagram.

## 11. Giới hạn và trạng thái nghiệm thu

Các kết quả 169/169 test, so sánh PNG/HTML trước-sau và Test 9 được ghi nhận từ kiểm thử offline trong môi trường phát triển. Chúng không tự chứng minh Lambda đã chạy thành công trên AWS thật. Chỉ đánh dấu nghiệm thu AWS sau khi build ZIP, triển khai, gọi Lambda, kiểm tra CloudWatch logs và xác nhận object Latest/History thực tế trên S3.
