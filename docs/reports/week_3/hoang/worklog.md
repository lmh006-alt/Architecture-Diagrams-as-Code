# NHẬT KÝ CÔNG VIỆC TUẦN 3

- **Đề tài:** Architecture Diagrams as Code – Tự động sinh sơ đồ kiến trúc từ tài nguyên AWS đang hoạt động.
- **Người thực hiện:** Lê Minh Hoàng
- **MSSV:** 24110216
- **Thời gian thực hiện:** 23–24/12/2026
- **Thời lượng theo kế hoạch:** 10 giờ
- **Môi trường:** VS Code (Windows), AWS CloudShell, AWS Academy Learner Lab – Region `us-east-1`.
- **Nhánh làm việc:** `week3-hoang`.

## 1. Rà soát hạ tầng AWS và hệ thống tuần 2

**Thời lượng theo kế hoạch:** 1 giờ.

### Công việc thực hiện

- Kiểm tra lại các tài nguyên đã triển khai từ tuần 1 và tuần 2: VPC, subnet, Internet Gateway, Route Table, S3, EC2, ALB, RDS và Lambda.
- Tổ chức lại mã nguồn Python theo chức năng để thuận tiện bảo trì: `core/`, `diagram/`, `tracking/`, `storage/`. Di chuyển các chương trình demo vào `examples/`, giữ lại các bộ kiểm thử và cập nhật đường dẫn import.
- Tạo nhánh `week3-hoang` từ phiên bản đã refactor, tích hợp các thay đổi tuần 3 và tuần 4 của Nguyễn Quốc Trung. Điều chỉnh import trong Lambda và các bài kiểm thử mới cho phù hợp cấu trúc thư mục.
- Đồng bộ mã nguồn lên AWS CloudShell, chuẩn bị môi trường Python và Graphviz, kiểm thử lại toàn bộ hệ thống.
- Sử dụng prefix S3 riêng `week3-hoang/` khi thực hành, tránh ghi đè dữ liệu chung tại `architecture/`.

### Kết quả đạt được

- Sau refactor: 68 bài kiểm thử đạt.
- Sau tích hợp mã nguồn của hai thành viên: 158 bài kiểm thử đạt trên Windows và CloudShell.
- Sau khi bổ sung chức năng ở mục 3: 166 bài kiểm thử đạt.
- Pipeline thu thập được **14 tài nguyên và 24 mối quan hệ**, sinh thành công sơ đồ kiến trúc PNG.
- Hạ tầng phục vụ đề tài vẫn tồn tại; hai EC2, RDS, Lambda, AWS Config, EventBridge và S3 được kiểm tra lại.

### Minh chứng

**Hình 1.1.** Kết quả kiểm thử mã nguồn.

![Kết quả unit test](images/1.1-unit-test.png)

**Hình 1.2.** Sơ đồ kiến trúc AWS được sinh tự động.

![Sơ đồ kiến trúc AWS](images/1.2-architecture-diagram.png)

## 2. Kiểm thử thay đổi hạ tầng có chủ đích

**Thời lượng theo kế hoạch:** 2 giờ.

### Công việc thực hiện

Thực hiện kiểm thử trên tài nguyên AWS thật để đánh giá khả năng phát hiện thay đổi của hệ thống.

Ngày 23/12, thử nghiệm với phiên bản Comparator cũ tại prefix `week3-hoang-test/`. Khi chỉ thay đổi tên EC2, hệ thống ghi nhận thêm một thay đổi không thực sự xảy ra tại Route Table do AWS trả về danh sách `Associations` theo thứ tự khác nhau.

Sau khi tích hợp bản sửa lỗi Comparator của Trung, ngày 24/12 thực hiện lại kiểm thử tại prefix `week3-hoang/`:

1. Khởi tạo Baseline bằng lệnh:

   ```bash
   python main.py --upload --init-baseline
   ```

2. Chạy lại pipeline khi chưa thay đổi tài nguyên:

   ```bash
   python main.py --upload
   ```

3. Đổi tag Name của EC2 có ID `i-0b51b5dc3b142d071` từ `diagram-ec2-1` thành `diagram-ec2-1-test`.
4. Chạy lại pipeline, kiểm tra báo cáo so sánh được lưu trên S3.
5. Khôi phục tên EC2 về giá trị ban đầu, chạy lại pipeline và kiểm tra trạng thái ổn định.

### Kết quả đạt được

| Lần chạy | Trạng thái hạ tầng | Baseline: Modified | Previous: Modified |
| --- | --- | ---: | ---: |
| 1 | Khởi tạo Baseline | 0 | 0 |
| 2 | Không thay đổi | 0 | 0 |
| 3 | Đổi tên EC2 | 1 | 1 |
| 4 | Khôi phục tên EC2 | 0 | 1 |
| 5 | Không thay đổi | 0 | 0 |

Trong cả năm lần chạy, không có tài nguyên được thêm hoặc xóa, không có mối quan hệ được thêm hoặc xóa. Tổng số tài nguyên vẫn là 14.

Ở lần 3, chỉ EC2 được ghi nhận thay đổi, 13 tài nguyên còn lại không thay đổi. Hai trường `name` và `tags.Name` cùng phản ánh một thao tác đổi tên trên cùng một tài nguyên.

Ở lần 4, kiến trúc hiện tại trở về đúng Baseline nhưng vẫn khác Previous Snapshot (lần 3), do đó kết quả Modified lần lượt là 0 và 1. Lần 5 xác nhận hạ tầng trở lại trạng thái ổn định.

Không còn ghi nhận thay đổi giả do đảo thứ tự Route Table Associations trong các lần kiểm thử này. Bản sửa lỗi chuẩn hóa thứ tự được Trung thực hiện; Hoàng tích hợp và kiểm chứng lại trên AWS.

### Minh chứng

**Hình 2.1.** Kiểm thử thay đổi tên EC2 có chủ đích.

![Kiểm thử thay đổi tên EC2](images/2.1-intentional-change.png)

**Hình 2.2.** Kiểm thử sau khi khôi phục tên EC2.

![Khôi phục tên EC2](images/2.2-restore-ec2.png)

## 3. Hoàn thiện Comparator – xác định thuộc tính và giá trị trước/sau

**Thời lượng theo kế hoạch:** 2 giờ.

### Công việc thực hiện

- Mở rộng file `src/aws_diagram/tracking/comparator.py` bằng hàm `compare_fields()`.
- So sánh đệ quy các thuộc tính dạng dictionary, xác định đường dẫn đến trường thực sự thay đổi thay vì chỉ trả về toàn bộ nhóm thuộc tính.
- Bổ sung trường `detailed_changes` trong báo cáo JSON với giá trị `before`, `after` và `change_type` (added, removed hoặc modified).
- Giữ nguyên trường `changes` cũ để tương thích với cấu trúc báo cáo hiện tại.
- Giữ lại cơ chế chuẩn hóa Route Table Associations của Trung trước khi so sánh.
- Bổ sung 8 bài kiểm thử trong `tests/tracking/test_comparator_detailed.py`, bao gồm thêm, xóa, sửa thuộc tính, dictionary lồng nhau, danh sách, giá trị không đổi và các trường hợp thay đổi thuộc tính tài nguyên.

### Kết quả đạt được

Toàn bộ **166 bài kiểm thử đạt** trên Windows và AWS CloudShell.

Tải hai Snapshot thực tế từ S3 History (lần 2 và lần 3 ở mục 2), sử dụng Comparator mới để so sánh lại mà không cần thay đổi hạ tầng thêm lần nữa.

Kết quả:

- Added: 0.
- Removed: 0.
- Modified: 1.
- Unchanged: 13.
- Added relationships: 0.
- Removed relationships: 0.

Trích kết quả `detailed_changes`:

```json
{
  "name": {
    "before": "diagram-ec2-1",
    "after": "diagram-ec2-1-test",
    "change_type": "modified"
  },
  "tags.Name": {
    "before": "diagram-ec2-1",
    "after": "diagram-ec2-1-test",
    "change_type": "modified"
  }
}
```

Hệ thống đã xác định được thuộc tính thay đổi cụ thể cùng giá trị trước và sau, đáp ứng yêu cầu bổ sung của tuần 3.

**Giới hạn hiện tại:** các danh sách vẫn được so sánh ở cấp danh sách, chưa phân tích chi tiết từng phần tử; cơ chế loại bỏ thay đổi giả hiện được kiểm chứng đối với Route Table Associations, chưa khẳng định áp dụng cho mọi thuộc tính AWS.

### Minh chứng

**Hình 3.1.** Báo cáo so sánh chi tiết hai Snapshot thực tế bằng Comparator đã mở rộng.

![So sánh chi tiết thuộc tính](images/3.1-detailed-comparison.png)

## 4. Rà soát bảo mật và quyền truy cập AWS

**Thời lượng theo kế hoạch:** 2 giờ.

### Công việc thực hiện và kết quả

**4.1. Security Group**

Kiểm tra ba Security Group của dự án bằng AWS Console và AWS CLI.

| Security Group | Inbound | Outbound |
| --- | --- | --- |
| diagram-alb-sg | TCP 80 từ 0.0.0.0/0 | Toàn bộ lưu lượng IPv4 |
| diagram-ec2-sg | TCP 80 từ Security Group của ALB | TCP 443 đến 0.0.0.0/0 |
| diagram-rds-sg | Không có quy tắc inbound | TCP 3306 đến Security Group của EC2 |

EC2 không mở cổng HTTP trực tiếp cho Internet. ALB cho phép truy cập HTTP công khai phục vụ mô hình thử nghiệm. RDS chưa có inbound cho kết nối cơ sở dữ liệu; cấu hình hiện tại không chứng minh được EC2 có thể kết nối đến RDS.

**Hình 4.1.** Danh sách Security Group của dự án.

![Security Groups](images/4.1-security-groups.png)

**Hình 4.1a.** Inbound của EC2.

![EC2 inbound](images/4.1a-ec2-inbound.png)

**Hình 4.1b.** Inbound của ALB.

![ALB inbound](images/4.1b-alb-inbound.png)

**Hình 4.1c.** Inbound của RDS.

![RDS inbound](images/4.1c-rds-inbound.png)

**4.2. RDS**

Kiểm tra `diagram-rds`: trạng thái available, không cho phép truy cập công khai (PubliclyAccessible = false), bật mã hóa lưu trữ (StorageEncrypted = true), cổng 3306 và Security Group đang hoạt động.

**Hình 4.2.** Cấu hình kết nối và bảo mật RDS.

![RDS connectivity and security](images/4.2-rds-connectivity-security.png)

**4.3. S3**

Kiểm tra bucket `architecture-diagrams-471112592917`:

- Bật cả bốn thiết lập Block Public Access.
- Bucket Policy không công khai (IsPublic = false).
- Mã hóa mặc định SSE-S3 (AES256).
- S3 Versioning đang Enabled.
- Bucket Policy cấp quyền cho dịch vụ AWS Config kiểm tra bucket và ghi dữ liệu vào prefix `aws-config/AWSLogs/471112592917/Config/` tương ứng, giới hạn theo tài khoản nguồn.

**Hình 4.3.** Block Public Access.

![S3 Block Public Access](images/4.3-s3-block-public-access.png)

**Hình 4.4.** Mã hóa mặc định của bucket.

![S3 encryption](images/4.4-s3-encryption.png)

**Hình 4.5.** S3 Versioning được bật.

![S3 versioning](images/4.5-s3-versioning.png)

**4.4. IAM và Lambda**

- Lambda `diagram-test-lambda` sử dụng IAM Role `LabRole` của Learner Lab, runtime Python 3.12, bộ nhớ 1024 MB và timeout 120 giây.
- Kiểm tra Trust Policy, danh sách 7 managed policies và xác nhận không có inline policy.
- Learner Lab hạn chế một số thao tác IAM, trong đó có thao tác đọc chi tiết policy. Vì vậy, chưa thể xác minh đầy đủ quyền hiệu lực hoặc kết luận Role tuân thủ nguyên tắc quyền tối thiểu.
- Resource-based policy của Lambda cho phép EventBridge gọi hàm bằng `lambda:InvokeFunction` và giới hạn SourceArn theo rule `architecture-config-change-rule`.

**Hình 4.6.** Execution Role và giới hạn quyền IAM trong Learner Lab.

![Lambda execution role](images/4.6-lambda-execution-role.png)

**Hình 4.7.** Resource-based policy cho EventBridge.

![Lambda resource policy](images/4.7-lambda-resource-policy.png)

**Hình 4.8.** Kết quả kiểm tra Security Group bằng AWS CLI.

![Kiểm tra Security Group bằng CLI](images/4.8-cli-security-groups.png)

**Hình 4.9.** Kết quả kiểm tra bảo mật RDS và S3 bằng AWS CLI.

![Kiểm tra RDS và S3 bằng CLI](images/4.9-cli-rds-s3-security.png)

### Nhận xét và đề xuất

Không thay đổi cấu hình bảo mật trong quá trình rà soát. Đối với môi trường triển khai thực tế, nên dùng IAM Role riêng theo nguyên tắc quyền tối thiểu, HTTPS cho ALB, thu hẹp các quy tắc outbound và chỉ cấu hình kết nối EC2–RDS khi ứng dụng thực sự cần.

## 5. Kiểm thử tích hợp, rà soát chi phí và tài nguyên không còn sử dụng

**Thời lượng theo kế hoạch:** 2 giờ.

### Công việc thực hiện

**5.1. Kiểm thử tích hợp**

- Chạy lại pipeline trên AWS CloudShell sau khi tích hợp mã nguồn của nhóm và bổ sung Comparator.
- Kiểm tra dữ liệu mới được lưu tại `week3-hoang/history/` và `week3-hoang/latest/`.
- Kiểm tra trạng thái các dịch vụ tự động hóa do Trung triển khai: AWS Config, EventBridge, Lambda và CloudWatch.

### Kết quả tích hợp

- Pipeline chạy thành công với 14 tài nguyên và 24 mối quan hệ.
- Baseline Comparison và Previous Comparison đều ghi nhận 14 tài nguyên không thay đổi.
- S3 Latest chứa đủ ba file: `architecture.png`, `comparison_report.json`, `snapshot.json`.
- AWS Config Recorder đang recording = true, lastStatus = SUCCESS.
- EventBridge rule `architecture-config-change-rule` đang ENABLED, nhận thông báo thay đổi Configuration Item và có target là `diagram-test-lambda`.
- CloudWatch ghi nhận các lần thực thi Lambda của hệ thống tự động đã triển khai, thời gian chạy quan sát được khoảng 4 giây.

Lần chạy kiểm thử tích hợp bằng CloudShell ngày 24/12 được lưu tại `week3-hoang/history/2026-12-24T130103Z-01f12d67/` (thời gian UTC).

**Lưu ý:** kiểm thử trên CloudShell xác nhận mã Comparator mới hoạt động; log CloudWatch xác nhận hệ thống tự động đã triển khai hoạt động, nhưng chưa xác nhận phiên bản Comparator mới nhất của Hoàng đã được triển khai lên Lambda.

**Hình 5.1.** Kiểm tra pipeline trên CloudShell và các file kết quả S3.

![Pipeline integration](images/5.1-pipeline-integration.png)

**Hình 5.2.** CloudWatch Logs của Lambda.

![CloudWatch Logs](images/5.2-cloudwatch-logs.png)

**5.2. Rà soát chi phí**

Tại thời điểm kiểm tra ngày 24/12/2026:

- AWS Cost Explorer hiển thị tổng chi phí khoảng **3,30 USD** trong giai đoạn 01–24/12/2026. Các nhóm chi phí chính quan sát được là RDS, VPC, EC2 và AWS Config.
- AWS Learner Lab hiển thị đã sử dụng **7,40 USD/50 USD**, tương ứng 14,8% ngân sách, còn 42,60 USD.
- Hai số liệu thuộc hai giao diện theo dõi khác nhau, không cộng gộp hoặc coi là cùng phạm vi chi phí.

**Hình 5.3.** Thống kê chi phí trên AWS Cost Explorer.

![Cost Explorer](images/5.3-cost-explorer.png)

**Hình 5.4.** Ngân sách AWS Learner Lab.

![Learner Lab Budget](images/5.4-lab-budget.png)

**5.3. Rà soát tài nguyên không còn sử dụng**

- Kiểm tra EBS Volume chưa gắn với EC2 và Elastic IP chưa được liên kết tại Region us-east-1; không phát hiện tài nguyên thuộc hai trường hợp này.
- Kiểm tra dữ liệu thử nghiệm tại prefix `week3-hoang-test/`: 13 object hiện hành, dung lượng khoảng 2,1 MiB; tính cả các phiên bản S3 có 19 phiên bản, tổng dung lượng khoảng 3,18 MiB.
- Giữ lại các Snapshot thử nghiệm làm minh chứng và các tài nguyên cần thiết cho tuần 4. Không thực hiện xóa tài nguyên hoặc dữ liệu S3 trong lần rà soát này.
- Đề xuất dọn dữ liệu thử nghiệm không còn cần thiết và xem xét các chi phí phát sinh từ EC2, ALB, RDS, AWS Config sau khi hoàn thành demo.

**Hình 5.5.** Kiểm tra tài nguyên EBS và Elastic IP không sử dụng.

![Rà soát tài nguyên không sử dụng](images/5.5-unused-resources.png)


### Liên kết mã nguồn

- [Repository Architecture-Diagrams-as-Code](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code)
- [Lịch sử commit nhánh week3-hoang](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week3-hoang/)
- [Commit tích hợp mã nguồn của hai thành viên – 009d8ae](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/009d8ae)

### Khai báo sử dụng AI

Sử dụng ChatGPT/Codex để hỗ trợ tổ chức lại mã nguồn, cập nhật import, xây dựng hàm so sánh thuộc tính chi tiết, bổ sung unit test, hướng dẫn lệnh AWS CLI, phân tích kết quả và soạn thảo worklog. Hoàng thực hiện các thao tác kiểm thử trên môi trường thực tế, đối chiếu dữ liệu và thu thập ảnh minh chứng.

## Tổng kết tuần 3

| Nội dung | Kết quả |
| --- | --- |
| Rà soát hạ tầng và mã nguồn | 14 tài nguyên, 24 mối quan hệ |
| Kiểm thử thay đổi có chủ đích | Xác định đúng 1 EC2 thay đổi; khôi phục thành công |
| Comparator | Bổ sung so sánh chi tiết thuộc tính và giá trị trước/sau |
| Unit test | 166 bài kiểm thử đạt |
| Bảo mật | Đã rà soát Security Group, RDS, S3, IAM và Lambda |
| Tích hợp | Pipeline và lưu kết quả S3 thành công; đã kiểm tra hệ thống tự động hiện có |
| Chi phí | Learner Lab đã sử dụng 7,40 USD/50 USD tại thời điểm kiểm tra |
| Minh chứng | 22 ảnh |

Các nội dung kỹ thuật chính được phân công cho Hoàng trong tuần 3 đã được thực hiện. Công việc tiếp theo là đưa worklog và ảnh minh chứng lên GitHub, tổng hợp báo cáo tuần 3 của nhóm, kiểm tra phiên bản triển khai Lambda và tiếp tục các nhiệm vụ tuần 4.
