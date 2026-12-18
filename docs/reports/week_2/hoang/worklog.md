# NHẬT KÝ CÔNG VIỆC TUẦN 2

**Đề tài:** Architecture Diagrams as Code

**Người thực hiện:** Lê Minh Hoàng

**MSSV:** 24110216

**Thời gian thực hiện:** 18/12/2026 (ngày triển khai và kiểm thử thực tế)

**Tổng số giờ thực hiện:** [Bổ sung số giờ thực tế]

## Mục 1. Mở rộng hạ tầng kiểm thử trên AWS

### Công việc thực hiện

- Tiếp tục sử dụng VPC `diagram-test-vpc` và bốn subnet đã triển khai trong tuần 1 tại region `us-east-1`.
- Tạo ba Security Group dành cho ALB, EC2 và RDS. ALB tiếp nhận HTTP cổng 80; EC2 tiếp nhận HTTP từ Security Group của ALB; RDS được cấu hình tiếp nhận MySQL từ Security Group của EC2.
- Triển khai hai EC2 Amazon Linux 2023, loại `t3.micro`, tại hai Public Subnet thuộc hai Availability Zone khác nhau.
- Tạo Application Load Balancer internet-facing, listener HTTP cổng 80 và Target Group chứa hai EC2.
- Tạo DB Subnet Group gồm hai Private Subnet và triển khai RDS MySQL loại `db.t3.micro`, Single-AZ.
- Tạo Lambda `diagram-test-lambda` sử dụng Python 3.12 và LabRole có sẵn để kiểm thử chức năng thu thập tài nguyên Lambda.
- Gắn tag Project=ArchitectureDiagramsAsCode và Owner=LeMinhHoang cho các tài nguyên chính; xác minh bằng Resource Groups Tagging API.
- Khắc phục lỗi cài đặt Apache do EC2 thiếu outbound HTTPS, kiểm tra HTTP trên hai EC2 và trạng thái Health Check của ALB.

### Kết quả đạt được

- Hai EC2 ở trạng thái Running, đều vượt qua 3/3 status checks.
- ALB ở trạng thái Active, hai target đều Healthy.
- RDS ở trạng thái Available; DB Subnet Group chứa đúng hai Private Subnet.
- Lambda được tạo thành công.
- Resource Groups Tagging API trả về 19 ARN, gồm 14 tài nguyên thuộc phạm vi thu thập của chương trình và 5 tài nguyên phụ trợ (3 Security Group, 1 Target Group và 1 RDS Snapshot).

### Minh chứng

![Danh sách Security Group](images/1.1-security-groups.png)

![Hai EC2 đang hoạt động](images/1.2-ec2-instances.png)

![Application Load Balancer](images/1.3-alb.png)

![Target Group với hai target Healthy](images/1.4-target-group.png)

![DB Subnet Group gồm hai Private Subnet](images/1.5-db-subnet-group.png)

![RDS ở trạng thái Available](images/1.6-rds.png)

![Lambda Function](images/1.7-lambda.png)

![Kết quả xác minh 19 ARN theo tag](images/1.8-tag-verification.png)

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ hướng dẫn cấu hình AWS, phân tích lỗi kết nối và Health Check, xây dựng lệnh xác minh tài nguyên. Sinh viên trực tiếp thao tác trên AWS Console, CloudShell và kiểm tra kết quả.

## Mục 2. Mở rộng chức năng thu thập và chuẩn hóa tài nguyên

### Công việc thực hiện

- Xây dựng `inventory/compute.py` để thu thập EC2 và Lambda.
- Xây dựng `inventory/load_balancer.py` để thu thập ALB, Target Group và thông tin target đã đăng ký.
- Xây dựng `inventory/database.py` để thu thập RDS DB Instance và thông tin DB Subnet Group.
- Mở rộng `inventory/collector.py` để tích hợp các collector mới với collector mạng và S3 của tuần 1.
- Cập nhật `normalizer.py` để chuẩn hóa ID, tên, region, tag và thuộc tính tài nguyên về mô hình dữ liệu thống nhất.
- Cập nhật `config.py` và `config/settings.yaml` để hỗ trợ chín loại tài nguyên: VPC, Subnet, Internet Gateway, Route Table, S3, EC2, ALB, RDS và Lambda.
- Giới hạn các trường dữ liệu được thu thập từ EC2, ALB, RDS và Lambda nhằm giảm lưu trữ thông tin không cần thiết hoặc nhạy cảm.
- Khắc phục lỗi AccessDenied khi truy vấn tag của Lambda hệ thống trong AWS Learner Lab bằng cách sử dụng Resource Groups Tagging API để xác định Lambda thuộc đồ án trước khi đọc cấu hình.
- Bổ sung kiểm thử cho các collector, quá trình chuẩn hóa và loại bỏ các trường dữ liệu không cần thiết.

### Kết quả đạt được

Chương trình thu thập và chuẩn hóa thành công 14 tài nguyên AWS thực tế, gồm 1 VPC, 4 Subnet, 1 Internet Gateway, 2 Route Table, 1 S3 Bucket, 2 EC2, 1 ALB, 1 RDS và 1 Lambda. Các tài nguyên phụ trợ được sử dụng làm thông tin quan hệ hoặc nằm ngoài phạm vi biểu diễn độc lập.

### Minh chứng

![Cấu trúc mã nguồn và các module kiểm thử](images/2.1-source-structure.png)

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng mã nguồn collector, normalizer, cấu hình và Unit Test; hỗ trợ phân tích lỗi quyền truy cập Lambda. Sinh viên trực tiếp tích hợp mã nguồn, chạy kiểm thử và xác minh kết quả trên AWS Learner Lab.

## Mục 3. Mở rộng Graph Builder và xác định mối quan hệ

### Công việc thực hiện

- Mở rộng `graph_builder.py` để xây dựng quan hệ giữa VPC, Subnet, EC2, ALB, RDS và Lambda, đồng thời giữ các quan hệ mạng đã xây dựng trong tuần 1.
- Xác định EC2 thuộc VPC và Subnet dựa trên thông tin cấu hình thực tế.
- Xác định ALB thuộc VPC, các Subnet được cấu hình và các target đã đăng ký.
- Xác định RDS thuộc VPC và các Subnet thành viên của DB Subnet Group.
- Hỗ trợ quan hệ VPC và Subnet của Lambda khi Lambda có cấu hình VPC.
- Loại bỏ quan hệ trùng lặp và không tạo quan hệ đến tài nguyên không có trong tập dữ liệu thu thập.
- Phối hợp với thành viên Nguyễn Quốc Trung để tích hợp Graph Builder với module sinh sơ đồ.

### Kết quả đạt được

Sinh thành công sơ đồ kiến trúc từ dữ liệu AWS thực tế gồm 14 tài nguyên và 24 mối quan hệ trong mô hình graph. Sơ đồ thể hiện hai Availability Zone, bốn Subnet, hai EC2, ALB, RDS, Internet Gateway, Route Table, Lambda và S3. Các quan hệ chứa tài nguyên được thể hiện một phần thông qua cách phân nhóm.

### Minh chứng

![Sơ đồ kiến trúc được sinh tự động từ AWS thực tế](images/3.1-architecture.png)

### Công việc còn lại

Tiếp tục cải thiện bố cục và giảm các đường kết nối giao nhau. Quan hệ RDS với Subnet thể hiện thành viên DB Subnet Group, không có nghĩa RDS Single-AZ được triển khai đồng thời tại cả hai Subnet. Chưa suy diễn kết nối ứng dụng EC2–RDS khi không có dữ liệu xác minh.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng Graph Builder, xác định quan hệ từ thuộc tính AWS và viết Unit Test. Sinh viên trực tiếp chạy chương trình và đối chiếu sơ đồ với hạ tầng thực tế.

## Mục 7. Tích hợp, kiểm thử và hoàn thiện quy trình

### Công việc thực hiện

- Rà soát và tích hợp các module sinh sơ đồ, Snapshot, Comparator và S3 Storage do thành viên Nguyễn Quốc Trung phát triển tại mục 4, 5 và 6.
- Khắc phục lỗi chuyển đổi dữ liệu datetime từ AWS sang JSON; kiểm tra dữ liệu và file sơ đồ trước khi upload.
- Điều chỉnh chương trình demo để sơ đồ và Snapshot sử dụng cùng dữ liệu, tránh tự động gọi AWS khi import module.
- Xây dựng `pipeline.py` và cập nhật `main.py` để tích hợp quy trình thu thập, chuẩn hóa, xây dựng graph, sinh sơ đồ, tạo Snapshot, so sánh và lưu trữ trên S3.
- Hỗ trợ chế độ chạy cục bộ và chế độ upload thông qua tham số `--upload`; khởi tạo Baseline bằng `--init-baseline`.
- Bổ sung Unit Test cho quá trình tích hợp và các lỗi đã khắc phục.
- Triển khai mã nguồn trên AWS CloudShell, chạy với hạ tầng thực tế và xác minh kết quả lưu trữ trên S3.

### Kết quả kiểm thử

Kết quả kiểm thử tổng hợp: **68/68 bài Unit Test thành công trong 3,10 giây**.

![Kết quả kiểm thử tổng hợp](images/7.1-pytest.png)

### Kết quả triển khai thực tế

Chạy lần đầu bằng `python main.py --upload --init-baseline` để khởi tạo Baseline từ hạ tầng kiểm thử thực tế. Chạy lần thứ hai bằng `python main.py --upload` để so sánh với Baseline và Previous Snapshot, đồng thời lưu thêm lịch sử.

| Nội dung | Lần 1 | Lần 2 |
| --- | ---: | ---: |
| Tổng tài nguyên | 14 | 14 |
| Tổng mối quan hệ | 24 | 24 |
| Tài nguyên thêm | 0 | 0 |
| Tài nguyên xóa | 0 | 0 |
| Tài nguyên thay đổi | 0 | 1 |
| Tài nguyên không đổi | 14 | 13 |
| Quan hệ thêm/xóa | 0/0 | 0/0 |

Kết quả so sánh với Baseline và Previous Snapshot giống nhau ở hai lần chạy trên. Lần thứ hai ghi nhận một tài nguyên thay đổi thuộc tính; chưa xác định cụ thể thuộc tính thay đổi nên chưa kết luận đây là thay đổi cấu hình hạ tầng.

![Pipeline chạy thành công trên AWS CloudShell](images/7.2-cloudshell-result.png)

### Kết quả lưu trữ trên Amazon S3

Sử dụng bucket `architecture-diagrams-471112592917` tại `us-east-1`, đã bật Versioning. Kết quả thực tế được lưu dưới prefix `architecture/`, tách biệt với dữ liệu kiểm thử của Trung.

![Cấu trúc baseline, latest và history](images/7.3-s3-structure.png)

Baseline được giữ nguyên sau lần chạy thứ hai, với thời điểm tạo 14:02:34 ngày 18/12/2026 (UTC+07:00).

![Baseline Snapshot trên S3](images/7.4-s3-baseline.png)

Thư mục latest chứa ba file `architecture.png`, `snapshot.json` và `comparison_report.json`.

![Kết quả mới nhất trên S3](images/7.5-s3-latest.png)

Thư mục history lưu riêng hai lần chạy theo thời gian và mã định danh.

![Lịch sử hai lần chạy](images/7.6-s3-history.png)

Mỗi file trong latest có hai phiên bản, xác nhận cơ chế S3 Versioning hoạt động.

![Các phiên bản object trên S3](images/7.7-s3-versions.png)

### Công việc còn lại

- Kiểm thử thay đổi hạ tầng có chủ đích trên AWS thực tế và đối chiếu báo cáo sai khác.
- Hạn chế sai khác do thuộc tính trạng thái hoặc thứ tự dữ liệu; cải thiện tính nhất quán khi upload nhiều object gặp lỗi giữa chừng.
- Tích hợp AWS Config, EventBridge, Lambda thực thi pipeline và CloudWatch trong giai đoạn tiếp theo.
- Kiểm tra chi phí và thực hiện dừng hoặc xóa tài nguyên không còn sử dụng theo quy định Learner Lab.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ tích hợp pipeline, sửa lỗi serialization, xây dựng Unit Test, hướng dẫn triển khai CloudShell và soạn báo cáo. Sử dụng Codex hỗ trợ rà soát mã nguồn, phát hiện lỗi và đánh giá khả năng tích hợp. Sinh viên trực tiếp chỉnh sửa, kiểm thử, triển khai trên AWS, đối chiếu kết quả và thu thập minh chứng.

## Liên kết mã nguồn và commit tuần 2

- [Repository Architecture-Diagrams-as-Code](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code)
- [Lịch sử commit nhánh week2-hoang](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week2-hoang/)
- [Improve snapshot serialization and S3 demo consistency](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/5262ac7)
- Implement AWS resource collectors and architecture pipeline — [Bổ sung link commit cụ thể]
- Fix Lambda inventory collection in AWS Learner Lab — [Bổ sung link commit cụ thể]
