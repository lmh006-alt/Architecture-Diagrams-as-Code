# BÁO CÁO TIẾN ĐỘ TUẦN 1 (03/12 – 12/12/2026)

Môn học: Cloud Computing  
Đề tài: Architecture Diagrams as Code – Auto-Generating Diagrams from Running AWS Resources  
GVHD: Huỳnh Xuân Phụng

Thành viên 1: Lê Minh Hoàng MSSV: 24110216  
Thành viên 2: Nguyễn Quốc Trung MSSV: 24110364

# I. Nội dung công việc

## 1. Tìm hiểu các dịch vụ và công nghệ

#### Nhóm hạ tầng mẫu

- **VPC & Subnet:** Mạng ảo cô lập trên AWS và các mạng. Mỗi Subnet thuộc một Availability Zone và được phân loại Public/Private dựa trên cấu hình định tuyến. Áp dụng*:* Tạo hạ tầng mẫu để tool quét mối quan hệ mạng, subnet, route/placement.

- **EC2:** Máy chủ ảo trên AWS. Mỗi EC2 Instance được triển khai trong một Subnet thuộc VPC. Áp dụng: Tài nguyên compute mẫu nằm trong VPC/Subnet để tool hiển thị node EC2 và kết nối liên quan.

- **ALB (Application Load Balancer):** Bộ cân bằng tải tầng ứng dụng (Layer 7). Áp dụng: Điểm vào lưu lượng, kết nối tới các target/EC2 trong hạ tầng mẫu.

- **RDS:** Dịch vụ cơ sở dữ liệu quan hệ được AWS quản lý. Áp dụng: Node database (thường ở private subnet) để thể hiện kiến trúc đa tầng trên sơ đồ.

- **Lambda:** Dịch vụ thực thi mã nguồn mà không cần quản lý máy chủ. Áp dụng: Kiểm kê các Lambda Function và thông tin cấu hình mạng để biểu diễn trên sơ đồ kiến trúc.

#### Nhóm thu thập dữ liệu

- **Boto3:** AWS SDK cho Python, cho phép chương trình tương tác với các dịch vụ AWS thông qua API. Áp dụng: Thành phần cốt lõi của tool để gọi API (`describe_*`, `list_*`, tag APIs...) lấy metadata của VPC, Subnet, EC2, ALB, RDS, S3, Lambda...

- **Resource Groups & Tag Editor:** Nhóm tài nguyên theo tag/query và tìm kiếm/gắn tag hàng loạt. Áp dụng: Lọc đúng tài nguyên thuộc đồ án (ví dụ theo tag Project / Owner) để tránh vẽ lẫn tài nguyên khác.

- **AWS Config:** Theo dõi cấu hình và lịch sử thay đổi cấu hình tài nguyên AWS. Áp dụng: Nguồn dữ liệu cấu hình/mối quan hệ tài nguyên (nếu Learner Lab cho phép/bật) hoặc đối chiếu trạng thái cấu hình.

#### Nhóm dựng sơ đồ

- **Diagrams:** Thư viện Python hỗ trợ tạo sơ đồ kiến trúc bằng mã nguồn, cung cấp các biểu tượng dịch vụ AWS và cho phép biểu diễn tài nguyên dưới dạng nút, nhóm và đường kết nối. Áp dụng: Chuyển đổi dữ liệu tài nguyên và các mối quan hệ thu thập được thành sơ đồ kiến trúc.

- **Graphviz:** Công cụ biểu diễn và trực quan hóa đồ thị, hỗ trợ tự động sắp xếp bố cục các nút và đường kết nối. Áp dụng: Kết hợp với Diagrams để kết xuất sơ đồ kiến trúc thành các định dạng hình ảnh.

- **Nhóm lưu trữ**

- **Amazon** **S3:** Dịch vụ lưu trữ đối tượng trên AWS, cho phép lưu trữ và truy xuất dữ liệu thông qua các Bucket. S3 hỗ trợ tính năng Versioning, cho phép lưu giữ và khôi phục nhiều phiên bản của cùng một đối tượng. Áp dụng: Lưu trữ dữ liệu kiểm kê tài nguyên, sơ đồ kiến trúc, kiến trúc chuẩn và báo cáo khác biệt. Sử dụng Versioning để quản lý lịch sử các phiên bản sơ đồ khi hạ tầng AWS thay đổi

 #### Nhóm thực thi và tự động hóa

- **EventBridge:** Dịch vụ sự kiện serverless. Áp dụng: Kích hoạt tự động pipeline quét & vẽ lại sơ đồ theo lịch (schedule) hoặc khi có sự kiện thay đổi tài nguyên.

- **CloudShell:** Môi trường dòng lệnh trên trình duyệt ngay trong AWS Console, có sẵn credential theo phiên. Áp dụng: Chạy thử nghiệm script Python (boto3 + diagrams) nhanh mà không cần cấu hình nhiều ở máy local.

#### Nhóm phân quyền và giám sát

- **LabRole:** IAM Role có sẵn trong AWS Learner Lab. Áp dụng: Cấp quyền cho môi trường/dịch vụ thực thi theo giới hạn của Learner Lab (lưu ý quy tắc tuần 1: **không tạo IAM Role mới**).

- **CloudWatch:** Giám sát log và metric. Áp dụng: Ghi log quá trình chạy script/Lambda, theo dõi lỗi khi gọi API hoặc vẽ sơ đồ.

## 2. Thiết kế kiến trúc

Xác định phạm vi, chức năng, đầu vào/đầu ra, luồng xử lý và hạ tầng kiểm thử. Lựa chọn cách phối hợp các dịch vụ. Kiểm tra tính khả thi theo quyền và ngân sách Learner Lab.

**Kết quả:** Bản mô tả phương án thiết kế.

#### Phạm vi :

- Xác định rõ phiên bản/giai đoạn hiện tại quét những loại tài nguyên nào (ví dụ: VPC, Subnet, EC2, ALB, RDS, S3, Lambda) và phạm vi lọc theo Region (us-east-1 hoặc us-west-2) + Tag (Project, Owner).

- Nêu rõ giới hạn của Learner Lab (không tạo IAM Role mới, kiểm soát chi phí, chỉ dùng region được phép).

#### Chức năng :

- Liệt kê các chức năng chính: thu thập và chuẩn hóa tài nguyên & tag, ánh xạ quan hệ (ví dụ VPC chứa Subnet, Subnet chứa EC2/RDS, ALB trỏ tới target...), sinh sơ đồ bằng Diagrams/Graphviz, lưu kết quả lên S3/local, ghi log CloudWatch, và cơ chế kích hoạt (thủ công qua CloudShell/CLI hoặc tự động qua EventBridge). Phát hiện khác biệt bằng cách so sánh với Baseline và Previous Snapshot.

#### Đầu vào / Đầu ra:

- Đầu vào: Region mục tiêu (us-east-1 / us-west-2), bộ lọc tag (ví dụ Project=..., Owner=...), credential/role hiện hành (LabRole / phiên Learner Lab), kiến trúc chuẩn (Baseline), bản chụp trạng thái tài nguyên trước đó (Previous Snapshot) nếu đã có, và sự kiện từ EventBridge (tùy chọn).

- Đầu ra: Dữ liệu kiểm kê tài nguyên, bản chụp trạng thái hiện tại (Snapshot), file mã/đồ thị sơ đồ (ví dụ .py / .dot), ảnh sơ đồ (.png / .svg), báo cáo khác biệt so với Baseline và Previous Snapshot, log thực thi Lambda trên CloudWatch. Dữ liệu kiểm kê, Snapshot, sơ đồ và báo cáo được lưu trữ trên Amazon S3 có bật Versioning.

#### Luồng xử lí :

Trigger (CloudShell hoặc EventBridge → Lambda) → Truy vấn tài nguyên, tag và cấu hình qua boto3 / AWS Config → Chuẩn hóa dữ liệu → Xây dựng đồ thị quan hệ → Chia thành hai nhánh xử lý:

- Nhánh 1: Tự động sinh sơ đồ kiến trúc bằng Diagrams và Graphviz.

- Nhánh 2: So sánh trạng thái hiện tại với Baseline và Previous Snapshot để tạo báo cáo khác biệt.

Kết quả của hai nhánh cùng với Snapshot được lưu trữ trên Amazon S3 có bật Versioning.

CloudWatch được sử dụng để giám sát và ghi log trong quá trình thực thi Lambda. Resource Groups & Tag Editor hỗ trợ quản lý và phân loại tài nguyên theo tag, không phải là một bước xử lý trực tiếp của chương trình.

#### Hạ tầng kiểm thử :

- Mô tả bộ tài nguyên mẫu dùng để test công cụ: 1 VPC, các Public/Private Subnet, 1–2 EC2 instance nhỏ (t2/t3.micro hoặc loại rẻ nhất được phép), ALB, RDS (hoặc cấu hình tối giản để tiết kiệm ngân sách), gắn đầy đủ tag Project và Owner

#### Đánh giá theo tính khả thi theo quyền và ngân sách learner Lab:

- Nêu rõ những gì làm được ngay với LabRole và những điểm cần lưu ý/dự phòng nếu bị hạn chế quyền (ví dụ một số quyền IAM/Config/EventBridge nâng cao trong Learner Lab có thể bị giới hạn → có phương án chạy script qua CloudShell/local với LabRole và dừng/xóa tài nguyên sau buổi lab để không hao ngân sách).

## 3. Vẽ sơ đồ kiến trúc

[Xem ảnh minh chứng 1](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/system-design.png)

Hình 1: Sơ đồ kiến trúc hệ thống tự động sinh sơ đồ AWS.

[Xem ảnh minh chứng 2](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/test-infrastructure.png)



*Hình 2: Sơ đồ kiến trúc hạ tầng kiểm thử trên AWS.*

## 4. Thiết lập nền tảng AWS

### 4.1 Chuẩn bị môi trường AWS.

Khởi động môi trường AWS Learner Lab và lựa chọn Region US East (N. Virginia) – us-east-1 để triển khai hạ tầng của đồ án. Kiểm tra các Availability Zone, tài nguyên có sẵn và những giới hạn của môi trường Learner Lab.

Kiểm tra LabRole được cung cấp sẵn, bao gồm các chính sách quyền hạn (Permissions policies) và quan hệ tin cậy (Trust relationships), nhằm phục vụ việc triển khai hệ thống trong các giai đoạn tiếp theo.

### 4.2. Khởi tạo VPC

Tạo VPC có tên diagram-test-vpc tại Region us-east-1 với dải địa chỉ IPv4 CIDR 10.0.0.0/16. VPC đóng vai trò là mạng ảo riêng dành cho hạ tầng kiểm thử của đồ án, giúp quản lý và tách biệt các tài nguyên mạng với VPC mặc định của AWS.

[Xem ảnh minh chứng 3](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/vpc-created.png)



*Hình 3: Khởi tạo VPC cho hạ tầng kiểm thử.*

### 4.3. Khởi tạo Subnet

Tạo bốn Subnet trong VPC diagram-test-vpc, phân bố trên hai Availability Zone là us-east-1a và us-east-1b. Việc phân chia Subnet nhằm xây dựng hạ tầng mạng gồm hai Public Subnet và hai Private Subnet, phục vụ triển khai các tài nguyên EC2, ALB và RDS trong các giai đoạn tiếp theo.

| Tên Subnet | IPv4 CIDR | Availability Zone |
|---|---|---|
| diagram-public-1 | 10.0.1.0/24 | us-east-1a |
| diagram-public-2 | 10.0.2.0/24 | us-east-1b |
| diagram-private-1 | 10.0.3.0/24 | us-east-1a |
| diagram-private-2 | 10.0.4.0/24 | us-east-1b |

Cả bốn Subnet được tạo thành công và có trạng thái Available. Việc phân loại Public và Private được thực hiện thông qua cấu hình Route Table.

[Xem ảnh minh chứng 4](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/subnets-created.png)



*Hình 4: Khởi tạo bốn Subnet trên hai Availability Zone.*

### 4.4. Thiết lập Internet Gateway

Tạo Internet Gateway có tên diagram-test-igw và liên kết với VPC diagram-test-vpc. Internet Gateway cung cấp khả năng kết nối giữa VPC và Internet, làm cơ sở để thiết lập đường định tuyến cho các Public Subnet.

[Xem ảnh minh chứng 5](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/internet-gateway.png)



*Hình 5: Khởi tạo và liên kết Internet Gateway với VPC.*

### 4.5. Cấu hình Route Table

Thiết lập hai Route Table riêng biệt để phân chia các Subnet thành hai nhóm Public và Private, kiểm soát đường định tuyến nội bộ VPC và kết nối ra Internet.

**Private Route Table**

Sử dụng Main Route Table của VPC, đặt tên diagram-private-rt và liên kết với hai Private Subnet:

- diagram-private-1

- diagram-private-2

[Xem ảnh minh chứng 6](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/private-rt-associations.png)



*Hình 6: Liên kết Private Route Table với hai Private Subnet.*

Cấu hình định tuyến:

| **Destination** | **Target** | **Status** |
|-----------------|------------|------------|
| 10.0.0.0/16     | local      | Active     |

[Xem ảnh minh chứng 7](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/private-rt-routes.png)



*Hình 7: Cấu hình định tuyến của Private Route Table.*

**Public Route Table**

Tạo Route Table có tên diagram-public-rt và liên kết với hai Public Subnet:

- diagram-public-1

- diagram-public-2

[Xem ảnh minh chứng 8](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/public-rt-associations.png)



*Hình 8: Liên kết Public Route Table với hai Public Subnet.*

Cấu hình định tuyến:

| **Destination** | **Target**            | **Status** |
|-----------------|-----------------------|------------|
| 10.0.0.0/16     | local                 | Active     |
| 0.0.0.0/0       | igw-0589a1cb11e81aa0f | Active     |

[Xem ảnh minh chứng 9](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/public-rt-routes.png)



*Hình 9: Cấu hình định tuyến của Public Route Table.*

### 4.6. Kiểm tra hạ tầng mạng

Sử dụng chức năng Resource Map của VPC để kiểm tra cấu trúc mạng và mối quan hệ giữa các tài nguyên đã triển khai. Hạ tầng mạng đã được thiết lập đúng theo cấu trúc dự kiến, tạo nền tảng để triển khai các tài nguyên kiểm thử trong những tuần tiếp theo.

[Xem ảnh minh chứng 10](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/vpc-resource-map.png)



*Hình 10: Sơ đồ tổng thể hạ tầng mạng đã triển khai trên AWS.*

### 4.7. Khởi tạo S3 Bucket và bật Versioning

Tạo S3 Bucket để lưu trữ dữ liệu kiểm kê tài nguyên, sơ đồ kiến trúc, Baseline, Snapshot và báo cáo khác biệt của hệ thống.

Kích hoạt tính năng Bucket Versioning nhằm lưu giữ các phiên bản của đối tượng, hỗ trợ truy xuất dữ liệu trước đó và theo dõi sự thay đổi theo thời gian.

Thông số cấu hình:

| Thông số | Giá trị |
|---|---|
| Bucket Name | architecture-diagrams-471112592917 |
| AWS Region | us-east-1 |
| Bucket Versioning | Enabled |
| MFA Delete | Disabled |

[Xem ảnh minh chứng 11](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/s3-versioning.png)



*Hình 11: Khởi tạo S3 Bucket và kích hoạt Versioning*

Hoàn thành thiết lập S3 Bucket và kích hoạt tính năng quản lý phiên bản, sẵn sàng phục vụ lưu trữ kết quả xử lý của hệ thống.

## 5. Gắn tag tài nguyên

### 5.1. Quy ước đặt tag

Sử dụng tag để định danh, phân loại và quản lý các tài nguyên AWS thuộc đồ án. Việc gắn tag giúp phân biệt tài nguyên của đồ án với các tài nguyên có sẵn trong môi trường Learner Lab, đồng thời hỗ trợ quá trình kiểm kê tài nguyên tự động sau này.

Quy ước sử dụng tag:

| **Tag Key** | **Tag Value**              | **Ý nghĩa**                         |
|-------------|----------------------------|-------------------------------------|
| Project     | ArchitectureDiagramsAsCode | Xác định tài nguyên thuộc đồ án     |
| Owner       | LeMinhHoang                | Xác định người phụ trách tài nguyên |

### 5.2. Gắn tag cho tài nguyên

Tiến hành gắn tag Project và Owner theo quy ước đã thống nhất cho toàn bộ tài nguyên được tạo

| **Loại tài nguyên** | **Số lượng** |
|---------------------|--------------|
| VPC                 | 1            |
| Subnet              | 4            |
| Internet Gateway    | 1            |
| Route Table         | 2            |
| S3 Bucket           | 1            |
| Tổng cộng           | 9            |

[Xem ảnh minh chứng 12](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/vpc-tags.png)



*Hình 12: Gắn tag Project và Owner cho VPC.*

[Xem ảnh minh chứng 13](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/s3-tags.png)



*Hình 13: Gắn tag Project và Owner cho S3 Bucket.*

### 5.3. Kiểm tra và xác minh tag

Ban đầu, nhóm sử dụng Resource Groups & Tag Editor để kiểm tra các tài nguyên đã được gắn tag. Tuy nhiên, trong môi trường AWS Learner Lab, khi truy cập công cụ này, hệ thống chuyển hướng đến Resource Explorer và xuất hiện lỗi Failed to fetch, khiến việc kiểm tra không thể thực hiện theo phương án ban đầu.

Để khắc phục, nhóm sử dụng AI hỗ trợ tạo câu lệnh AWS CLI, truy vấn tài nguyên thông qua Resource Groups Tagging API với hai điều kiện lọc là Project và Owner.

```bash
aws resourcegroupstaggingapi get-resources \
  --region us-east-1 \
  --tag-filters \
    Key=Project,Values=ArchitectureDiagramsAsCode \
    Key=Owner,Values=LeMinhHoang \
  --query 'ResourceTagMappingList[*].ResourceARN' \
  --output table \
  --no-cli-pager
```

Sau khi thực thi, kết quả trả về danh sách ARN của 9 tài nguyên, trùng khớp với số lượng tài nguyên đã triển khai.

[Xem ảnh minh chứng 14](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/tag-verification.png)



*Hình 14: Kiểm tra và xác minh tag tài nguyên bằng AWS CLI.*

## 6. Xây dựng prototype v0.1

Đã xây dựng phiên bản thử nghiệm đầu tiên của công cụ Architecture Diagrams as Code bằng Python.

Các chức năng đã triển khai:

- Thu thập tài nguyên AWS thực tế thông qua Boto3.
- Lọc tài nguyên theo Region và Tags.
- Chuẩn hóa dữ liệu tài nguyên về mô hình thống nhất.
- Xác định mối quan hệ giữa các tài nguyên.
- Phân nhóm tài nguyên theo VPC và Availability Zone.
- Sinh sơ đồ kiến trúc bằng Diagrams và Graphviz.
- Đọc cấu hình từ file YAML.
- Xuất dữ liệu trung gian dưới dạng JSON.

Các module chính:

| Module | Chức năng |
|---|---|
| Inventory Collector | Thu thập dữ liệu từ AWS API |
| Resource Normalizer | Chuẩn hóa dữ liệu tài nguyên |
| Graph Builder | Xây dựng đồ thị quan hệ |
| Diagram Generator | Sinh sơ đồ kiến trúc |
| Configuration | Đọc và kiểm tra cấu hình |
| Models | Định nghĩa mô hình dữ liệu |
| Utils | Hỗ trợ lưu trữ và xử lý JSON |

Phiên bản v0.1 hỗ trợ năm loại tài nguyên: VPC, Subnet, Internet Gateway, Route Table và S3 Bucket.

Chương trình không cố định số lượng tài nguyên mà thu thập theo trạng thái thực tế trên AWS.

Đã xây dựng hai script hỗ trợ triển khai:

- `scripts/setup.sh`: Cài đặt môi trường và các thư viện cần thiết.
- `scripts/run.sh`: Thực thi chương trình.

Các file đầu ra:

- `inventory.json`: Dữ liệu thu thập từ AWS API.
- `normalized.json`: Dữ liệu đã chuẩn hóa.
- `graph.json`: Tài nguyên và các mối quan hệ.
- `architecture.png`: Sơ đồ kiến trúc được sinh tự động.

## 7. Kết quả kiểm thử

### 7.1. Kiểm thử trên môi trường local

Thực hiện kiểm thử ngày 12/12/2026 bằng Pytest.

| Module | Số test | Kết quả |
|---|---:|---|
| Inventory | 3 | PASS |
| Normalizer | 2 | PASS |
| Graph Builder | 3 | PASS |
| Diagram Generator | 1 | PASS |
| Tổng cộng | 9 | PASS |

Thời gian thực thi: 4,83 giây.

Lệnh kiểm thử: `python -m pytest tests/ -v`.

Các bài kiểm thử local sử dụng dữ liệu giả lập.

[Xem ảnh minh chứng 15 – Kết quả Pytest](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/pytest-result.png)

### 7.2. Kiểm thử trên AWS thực tế

Đã triển khai và chạy thành công chương trình trên AWS CloudShell thuộc AWS Learner Lab tại Region us-east-1.

Môi trường thực thi:

- Amazon Linux 2023.

- Python 3.13.18.
- Graphviz 2.44.0.
- Boto3 1.44.23.
- Diagrams 0.25.1.

Lệnh triển khai: `bash scripts/setup.sh` và `bash scripts/run.sh`.

Kết quả thực thi ban đầu:

- Thu thập thành công 9 tài nguyên AWS.
- Xác định được 12 mối quan hệ.
- Sinh thành công sơ đồ kiến trúc.
- Hoàn thành toàn bộ luồng xử lý mà không phát sinh lỗi thực thi.

[Xem ảnh minh chứng 16 – Kết quả CloudShell](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/cloudshell-result.png)

### 7.3. Kiểm thử khả năng cập nhật sơ đồ

Thực hiện thay đổi hạ tầng AWS và chạy lại chương trình mà không chỉnh sửa mã nguồn.

| Kịch bản | Kết quả | Đánh giá |
|---|---|---|
| Sinh sơ đồ ban đầu | 9 tài nguyên | PASS |
| Thêm Private Subnet | 10 tài nguyên | PASS |
| Xóa Private Subnet vừa tạo | Trở về 9 tài nguyên | PASS |

Subnet được sử dụng để kiểm thử:

- Tên: diagram-private-3.
- CIDR: 10.0.5.0/24.
- Availability Zone: us-east-1b.

Kết quả thêm/xóa được xác nhận qua sơ đồ đầu ra; chương trình được kích hoạt lại thủ công sau mỗi thay đổi.

Kết quả cho thấy chương trình có khả năng nhận diện tài nguyên mới, loại bỏ tài nguyên không còn tồn tại khỏi sơ đồ và cập nhật bố cục theo trạng thái thực tế của hạ tầng.

[Xem ảnh minh chứng 17](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/architecture-initial.png)

*Hình 17: Sơ đồ kiến trúc ban đầu (9 tài nguyên).*

[Xem ảnh minh chứng 18](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/architecture-subnet-added.png)

*Hình 18: Sơ đồ kiến trúc sau khi thêm Subnet (10 tài nguyên).*

[Xem ảnh minh chứng 19](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_1/images/architecture-subnet-deleted.png)

*Hình 19: Sơ đồ kiến trúc sau khi xóa Subnet (9 tài nguyên).*

## 8. Source code

Repository GitHub công khai:

https://github.com/lmh006-alt/Architecture-Diagrams-as-Code

Repository bao gồm mã nguồn Python, file cấu hình, script cài đặt và thực thi, các bài kiểm thử và README.


# II. Bảng phân công 

| **STT** | **Nhiệm vụ**                      | **Người phụ trách** | **Trạng thái** |
|---------|-----------------------------------|---------------------|----------------|
| 1       | Tìm hiểu các dịch vụ và công nghệ | Nguyễn Quốc Trung   | Hoàn thành     |
| 2       | Thiết kế kiến trúc                | Nguyễn Quốc Trung   | Hoàn thành     |
| 3       | Vẽ sơ đồ kiến trúc                | Nguyễn Quốc Trung   | Hoàn thành     |
| 4       | Thiết lập nền tảng AWS            | Lê Minh Hoàng       | Hoàn thành     |
| 5       | Gắn tag tài nguyên                | Lê Minh Hoàng       | Hoàn thành     |
| 6       | Tổng hợp và nộp báo cáo           | Lê Minh Hoàng       | Hoàn thành     |
| 7 | Xây dựng prototype, kiểm thử local và AWS, cập nhật mã nguồn | Cả hai thành viên | Hoàn thành |

# III. Nhật ký công việc tuần 1

| **Ngày** | **Thành viên**    | **Mục** | **Công việc thực hiện**                                                                         | **Thời gian ước tính** | **Kết quả**                      |
|----------|-------------------|---------|-------------------------------------------------------------------------------------------------|------------------------|----------------------------------|
| 9/12     | Nguyễn Quốc Trung | 1       | Tìm hiểu các dịch vụ AWS và công nghệ sử dụng trong đồ án                                       | 3 giờ                  | Nội dung mục 1                   |
| 9/12     | Nguyễn Quốc Trung | 2       | Thiết kế kiến trúc, xác định chức năng và luồng xử lý                                           | 2 giờ                  | Nội dung mục 2                   |
| 9/12     | Nguyễn Quốc Trung | 3       | Thiết kế sơ đồ kiến trúc hệ thống và hạ tầng kiểm thử                                           | 2 giờ                  | Hình 1, 2                        |
| 10/12    | Nguyễn Quốc Trung | 2,3     | Thảo luận, rà soát và điều chỉnh thiết kế kiến trúc                      | 1,5 giờ                | Thiết kế kiến trúc được cập nhật |
| 12/12 | Nguyễn Quốc Trung | 6–8 | Xây dựng prototype | 1 giờ | Prototype v0.1, sơ đồ thực tế |
| 10/12    | Lê Minh Hoàng     | 4       | Tìm hiểu Learner Lab, Region, AZ, IAM, LabRole và các thành phần mạng AWS                       | 2 giờ                  | Mục 4.1                          |
| 10/12    | Lê Minh Hoàng     | 4       | Khởi tạo VPC, Subnet, Internet Gateway và cấu hình Route Table, tạo S3 Bucket và bật Versioning | 2 giờ                  | Hình 3–11                        |
| 10/12    | Lê Minh Hoàng     | 5       | Gắn tag và xác minh 9 tài nguyên bằng AWS CLI                                                   | 1 giờ                  | Hình 12–14                       |
| 11/12    | Lê Minh Hoàng     | 6       | Tổng hợp báo cáo, chỉnh sửa nội dung và cập nhật sơ đồ kiến trúc                                | 3 giờ                  | File báo cáo tuần 1              |
| 12/12 | Lê Minh Hoàng | 6–8 | Xây dựng prototype, kiểm thử local và AWS, cập nhật GitHub | 2 giờ | Prototype v0.1, sơ đồ thực tế |

**Tổng thời gian ước tính:** Nguyễn Quốc Trung: 9,5 giờ; Lê Minh Hoàng: 10 giờ.

# IV. Hạn chế hiện tại

- Mới hỗ trợ năm loại tài nguyên AWS.
- Chưa hoàn thiện cơ chế lựa chọn loại tài nguyên cần thu thập.
- Bố cục sơ đồ còn phụ thuộc vào Graphviz.
- Chương trình hiện được kích hoạt thủ công qua CloudShell.
- Chưa tích hợp AWS Config vào luồng thu thập dữ liệu.
- Chưa triển khai cơ chế lưu trữ phiên bản kết quả trên S3.
- Chưa triển khai chức năng phát hiện khác biệt giữa các trạng thái kiến trúc.

# V. Kế hoạch tuần 2

| STT | Công việc dự kiến | Người phụ trách |
|---|---|---|
| 1 | Mở rộng hạ tầng kiểm thử với EC2, ALB, RDS và Lambda trong phạm vi quyền và ngân sách Learner Lab | Lê Minh Hoàng |
| 2 | Mở rộng Inventory Collector để thu thập các loại tài nguyên mới | Lê Minh Hoàng |
| 3 | Mở rộng mô hình dữ liệu, chuẩn hóa và xác định mối quan hệ giữa các tài nguyên | Lê Minh Hoàng |
| 4 | Hoàn thiện chức năng sinh sơ đồ và cải thiện bố cục | Nguyễn Quốc Trung |
| 5 | Xây dựng chức năng so sánh Baseline và Previous Snapshot | Nguyễn Quốc Trung |
| 6 | Triển khai lưu trữ kết quả và quản lý phiên bản trên S3 | Nguyễn Quốc Trung |
| 7 | Kiểm thử từng module, cập nhật source code và báo cáo tiến độ | Lê Minh Hoàng |

**Kết quả dự kiến tuần 2:** Hoàn thiện các chức năng cốt lõi của công cụ, mở rộng phạm vi tài nguyên được hỗ trợ, xây dựng cơ chế phát hiện khác biệt và lưu trữ phiên bản kiến trúc.