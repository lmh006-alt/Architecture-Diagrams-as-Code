# BÁO CÁO TIẾN ĐỘ TUẦN 2 (13/12 – 18/12/2026)

Môn học: Cloud Computing  
Đề tài: Architecture Diagrams as Code – Auto-Generating Diagrams from Running AWS Resources  
GVHD: Huỳnh Xuân Phụng

Thành viên 1: Lê Minh Hoàng MSSV: 24110216  
Thành viên 2: Nguyễn Quốc Trung MSSV: 24110364

# I. Nội dung công việc

## 1. Mở rộng hạ tầng kiểm thử trên AWS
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

[Xem ảnh minh chứng 1](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.1-security-groups.png)

*Hình 1: Danh sách Security Group.*

[Xem ảnh minh chứng 2](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.2-ec2-instances.png)

*Hình 2: Hai EC2 đang hoạt động.*

[Xem ảnh minh chứng 3](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.3-alb.png)

*Hình 3: Application Load Balancer.*

[Xem ảnh minh chứng 4](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.4-target-group.png)

*Hình 4: Target Group với hai target Healthy.*

[Xem ảnh minh chứng 5](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.5-db-subnet-group.png)

*Hình 5: DB Subnet Group gồm hai Private Subnet.*

[Xem ảnh minh chứng 6](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.6-rds.png)

*Hình 6: RDS ở trạng thái Available.*

[Xem ảnh minh chứng 7](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.7-lambda.png)

*Hình 7: Lambda Function.*

[Xem ảnh minh chứng 8](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/1.8-tag-verification.png)

*Hình 8: Kết quả xác minh 19 ARN theo tag.*


## 2. Mở rộng chức năng thu thập và chuẩn hóa tài nguyên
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

[Xem ảnh minh chứng 9](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/2.1-source-structure.png)

*Hình 9: Cấu trúc mã nguồn và các module kiểm thử.*


## 3. Mở rộng Graph Builder và xác định mối quan hệ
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

[Xem ảnh minh chứng 10](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/3.1-architecture.png)

*Hình 10: Sơ đồ kiến trúc được sinh tự động từ AWS thực tế.*

### Công việc còn lại

Tiếp tục cải thiện bố cục và giảm các đường kết nối giao nhau. Quan hệ RDS với Subnet thể hiện thành viên DB Subnet Group, không có nghĩa RDS Single-AZ được triển khai đồng thời tại cả hai Subnet. Chưa suy diễn kết nối ứng dụng EC2–RDS khi không có dữ liệu xác minh.


## 4. Hoàn thiện chức năng sinh sơ đồ và cải thiện bố cục
- Cài đặt Python, Graphviz; bổ sung icon EC2, ALB, RDS và Lambda, cải thiện nhãn, phân nhóm theo VPC, AZ và Subnet, phân biệt Public/Private Subnet bằng màu sắc và cải thiện đường kết nối.
- Xây dựng chương trình demo, khắc phục lỗi không hiển thị tài nguyên, bổ sung 4 bài kiểm thử và cải tiến bài kiểm thử hiện có.

Kết quả: sơ đồ giả lập gồm 11 tài nguyên, 9 quan hệ; 13/13 bài kiểm thử thành công.

[Xem ảnh minh chứng 11](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/4.1-architecture.png)

*Hình 11: Sơ đồ kiến trúc giả lập sau cải tiến.*

[Xem ảnh minh chứng 12](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/4.2-pytest.png.png)

*Hình 12: Kết quả kiểm thử sinh sơ đồ.*


## 5. So sánh Baseline và Previous Snapshot
- Xây dựng `snapshot.py` để tạo, lưu và đọc Snapshot JSON; `comparator.py` để so sánh Current với Baseline và Previous Snapshot.
- Phát hiện tài nguyên thêm, xóa, thay đổi thuộc tính và quan hệ; xây dựng dữ liệu giả lập và bổ sung 9 Unit Test.

Kết quả: tạo thành công ba Snapshot và `comparison_report.json`, phát hiện thay đổi trên dữ liệu giả lập; 22/22 bài kiểm thử thành công.

[Xem ảnh minh chứng 13](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/5.1-comparison-demo.png)

*Hình 13: Kết quả so sánh Snapshot giả lập.*

[Xem ảnh minh chứng 14](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/5.2-pytest.png)

*Hình 14: Kết quả kiểm thử Snapshot và Comparator.*

Khai báo AI: ChatGPT hỗ trợ xây dựng module, dữ liệu giả lập và Unit Test; sinh viên trực tiếp triển khai và kiểm tra trên môi trường local.

## 6. Lưu trữ kết quả và quản lý phiên bản trên Amazon S3
- Xây dựng `storage.py` sử dụng Boto3; tổ chức baseline, latest, history; bảo vệ Baseline khỏi ghi đè và đọc Previous Snapshot.
- Sử dụng prefix `test-trung/` để kiểm thử riêng trên bucket đã bật Versioning tại us-east-1; bổ sung 14 Unit Test.
- Upload sơ đồ PNG, Snapshot JSON và báo cáo so sánh hai lần; kiểm tra lịch sử, đọc lại Previous và các phiên bản object.

Kết quả: 36/36 bài kiểm thử thành công. Dữ liệu ở mục này là dữ liệu giả lập; kết quả tích hợp AWS thực tế trình bày tại mục 7.

[Xem ảnh minh chứng 15](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.1-pytest.png)

*Hình 15: Kết quả Unit Test S3.*

[Xem ảnh minh chứng 16](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.2-s3-versioning.png)

*Hình 16: Trạng thái S3 Versioning.*

[Xem ảnh minh chứng 17](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.3-s3-upload.png)

*Hình 17: Kết quả upload lần đầu.*

[Xem ảnh minh chứng 18](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.4-s3-second-run.png)

*Hình 18: Kết quả upload lần thứ hai.*

[Xem ảnh minh chứng 19](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.5-s3-objects.png)

*Hình 19: Cấu trúc lưu trữ kiểm thử trên S3.*

[Xem ảnh minh chứng 20](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.6-s3-history.png)

*Hình 20: Lịch sử các lần chạy kiểm thử.*

[Xem ảnh minh chứng 21](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.7-s3-object-versions.png.png)

*Hình 21: Các phiên bản object kiểm thử.*

[Xem ảnh minh chứng 22](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/trung/images/6.8-final-pytest.png)

*Hình 22: Kết quả kiểm thử tổng hợp của Trung.*


## 7. Tích hợp, kiểm thử và hoàn thiện quy trình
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

[Xem ảnh minh chứng 23](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.1-pytest.png)

*Hình 23: Kết quả kiểm thử tổng hợp.*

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

[Xem ảnh minh chứng 24](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.2-cloudshell-result.png)

*Hình 24: Pipeline chạy thành công trên AWS CloudShell.*

### Kết quả lưu trữ trên Amazon S3

Sử dụng bucket `architecture-diagrams-471112592917` tại `us-east-1`, đã bật Versioning. Kết quả thực tế được lưu dưới prefix `architecture/`, tách biệt với dữ liệu kiểm thử của Trung.

[Xem ảnh minh chứng 25](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.3-s3-structure.png)

*Hình 25: Cấu trúc baseline, latest và history.*

Baseline được giữ nguyên sau lần chạy thứ hai, với thời điểm tạo 14:02:34 ngày 18/12/2026 (UTC+07:00).

[Xem ảnh minh chứng 26](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.4-s3-baseline.png)

*Hình 26: Baseline Snapshot trên S3.*

Thư mục latest chứa ba file `architecture.png`, `snapshot.json` và `comparison_report.json`.

[Xem ảnh minh chứng 27](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.5-s3-latest.png)

*Hình 27: Kết quả mới nhất trên S3.*

Thư mục history lưu riêng hai lần chạy theo thời gian và mã định danh.

[Xem ảnh minh chứng 28](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.6-s3-history.png)

*Hình 28: Lịch sử hai lần chạy.*

Mỗi file trong latest có hai phiên bản, xác nhận cơ chế S3 Versioning hoạt động.

[Xem ảnh minh chứng 29](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/main/docs/reports/week_2/hoang/images/7.7-s3-versions.png)

*Hình 29: Các phiên bản object trên S3.*

### Công việc còn lại

- Kiểm thử thay đổi hạ tầng có chủ đích trên AWS thực tế và đối chiếu báo cáo sai khác.
- Hạn chế sai khác do thuộc tính trạng thái hoặc thứ tự dữ liệu; cải thiện tính nhất quán khi upload nhiều object gặp lỗi giữa chừng.
- Tích hợp AWS Config, EventBridge, Lambda thực thi pipeline và CloudWatch trong giai đoạn tiếp theo.
- Kiểm tra chi phí và thực hiện dừng hoặc xóa tài nguyên không còn sử dụng theo quy định Learner Lab.


## 8. Source code và minh chứng

- [Repository GitHub](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code)
- [Các commit của Lê Minh Hoàng](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week2-hoang/)
- [Các commit của Nguyễn Quốc Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/pull/2/commits)

# II. Bảng phân công

| STT | Nhiệm vụ | Người phụ trách | Trạng thái |
|---|---|---|---|
| 1 | Mở rộng hạ tầng | Lê Minh Hoàng | Hoàn thành |
| 2 | Collector và chuẩn hóa | Lê Minh Hoàng | Hoàn thành |
| 3 | Graph Builder | Lê Minh Hoàng | Hoàn thành |
| 4 | Sinh sơ đồ | Nguyễn Quốc Trung | Hoàn thành |
| 5 | Snapshot và Comparator | Nguyễn Quốc Trung | Hoàn thành |
| 6 | Lưu trữ S3 | Nguyễn Quốc Trung | Hoàn thành |
| 7 | Tích hợp, kiểm thử và báo cáo | Cả hai | Hoàn thành|

# III. Nhật ký công việc tuần 2

| Ngày | Thành viên | Mục | Công việc thực hiện | Thời gian ước tính | Kết quả |
|---|---|---|---|---|---|
| 18/12 | Lê Minh Hoàng | 1 | Triển khai EC2, ALB, RDS, Lambda và xác minh tag | 3 giờ | 19 ARN |
| 18/12 | Lê Minh Hoàng | 2–3 | Collector, chuẩn hóa, Graph Builder | 4 giờ | 14 tài nguyên, 24 quan hệ |
| 18/12 | Lê Minh Hoàng | 7 | Rà soát, tích hợp, chạy CloudShell và lưu S3 | 3 giờ | 68/68 test, hai lần lưu |
| 17/12 | Nguyễn Quốc Trung | 4 | Cải thiện sơ đồ | 3 giờ | 13/13 test |
| 18/12 | Nguyễn Quốc Trung | 5 | Snapshot và Comparator | 3 giờ | 22/22 test |
| 18/12 | Nguyễn Quốc Trung | 6 | S3 Storage và Versioning | 4 giờ | 36/36 test |

Tổng thời gian của từng thành viên: Hoàng 10 giờ, Trung 10 giờ

# IV. Hạn chế hiện tại

- Chưa kiểm thử thay đổi hạ tầng có chủ đích trong pipeline tích hợp; chưa xác định thuộc tính thay đổi ở lần chạy thứ hai.
- Bố cục sơ đồ còn đường giao nhau; chưa đảm bảo tính nguyên tử khi upload nhiều object.
- Chưa tích hợp AWS Config, EventBridge và Lambda thực thi pipeline.

# V. Kế hoạch tuần 3

| STT | Công việc dự kiến | Người phụ trách |
|---|---|---|
| 1 | Tích hợp AWS Config vào quy trình thu thập dữ liệu tài nguyên | Lê Minh Hoàng |
| 2 | Triển khai chương trình trên AWS Lambda | Nguyễn Quốc Trung |
| 3 | Cấu hình EventBridge để tự động kích hoạt chương trình | Lê Minh Hoàng |
| 4 | Tích hợp CloudWatch Logs để giám sát quá trình thực thi và xử lý lỗi | Lê Minh Hoàng |
| 5 | Rà soát phân quyền, bảo mật và quản lý chi phí AWS | Nguyễn Quốc Trung |
| 6 | Xây dựng Infrastructure as Code (IaC) hỗ trợ triển khai hệ thống | Nguyễn Quốc Trung |
| 7 | Kiểm thử quy trình tự động và hoàn thiện tích hợp hệ thống | Cả hai thành viên |
| 8 | Tổng hợp minh chứng, cập nhật mã nguồn và báo cáo tiến độ | Lê Minh Hoàng |

**Kết quả dự kiến tuần 3:** Hoàn thiện quy trình tự động thu thập tài nguyên, sinh sơ đồ kiến trúc, phát hiện khác biệt và lưu trữ kết quả lên Amazon S3. Tích hợp AWS Config, Lambda, EventBridge và CloudWatch trong phạm vi quyền hạn của AWS Learner Lab.
