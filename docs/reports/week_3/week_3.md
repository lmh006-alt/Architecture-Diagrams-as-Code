# BÁO CÁO TIẾN ĐỘ TUẦN 3 (22/12 – 25/12/2026)

Môn học: Cloud Computing  
Đề tài: Architecture Diagrams as Code – Auto-Generating Diagrams from Running AWS Resources  
GVHD: Huỳnh Xuân Phụng

Thành viên 1: Lê Minh Hoàng – MSSV: 24110216  
Thành viên 2: Nguyễn Quốc Trung – MSSV: 24110364

# I. Nội dung công việc

## 1. Rà soát hạ tầng và tích hợp mã nguồn

- Tiếp tục sử dụng hạ tầng AWS tuần 1 và 2 tại region `us-east-1`, gồm 14 tài nguyên thuộc 9 loại: VPC, Subnet, Internet Gateway, Route Table, S3, EC2, ALB, RDS và Lambda.
- Tổ chức lại mã nguồn thành các nhóm `core/`, `diagram/`, `tracking/`, `storage/`; chuyển demo vào `examples/` và cập nhật import.
- Tích hợp nhánh của Trung vào `week3-hoang`, bao gồm phần tuần 3 và một số kiểm thử, sửa lỗi thực hiện sớm trong tuần 4.

**Kết quả:** Pipeline tiếp tục thu thập 14 tài nguyên, 24 mối quan hệ và sinh sơ đồ PNG. Số bài kiểm thử đạt tăng từ 68 sau refactor lên 158 sau tích hợp và 166 sau khi bổ sung Comparator. Kết quả 166/166 được xác nhận trên Windows và CloudShell, bao gồm cả các bài test tuần 4 đã tích hợp.

![Kiểm thử tổng hợp](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/hoang/images/1.1-unit-test.png)

*Hình 1. Kết quả kiểm thử mã nguồn.*

![Sơ đồ AWS](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/hoang/images/1.2-architecture-diagram.png)

*Hình 2. Sơ đồ kiến trúc từ tài nguyên AWS thực tế.*

## 2. Kiểm thử thay đổi hạ tầng và hoàn thiện Comparator

Hoàng kiểm thử đổi tên EC2 từ `diagram-ec2-1` thành `diagram-ec2-1-test`. Trong lần thử đầu, Comparator ghi nhận thêm sai khác giả tại Route Table do thứ tự danh sách Associations thay đổi. Nhóm tích hợp bản sửa lỗi chuẩn hóa thứ tự của Trung và kiểm thử lại trên AWS.

Hoàng mở rộng `tracking/comparator.py` bằng hàm `compare_fields()`, bổ sung trường `detailed_changes` cho phép xác định đường dẫn thuộc tính, giá trị trước/sau và loại thay đổi; giữ nguyên trường `changes` để tương thích. Bổ sung 8 bài Unit Test trong `tests/tracking/test_comparator_detailed.py`.

**Kết quả kiểm thử tại prefix riêng `week3-hoang/`:**

| Lần | Trạng thái | Baseline: Modified | Previous: Modified |
|---|---|---:|---:|
| 1 | Khởi tạo Baseline | 0 | 0 |
| 2 | Không thay đổi | 0 | 0 |
| 3 | Đổi tên EC2 | 1 | 1 |
| 4 | Khôi phục tên EC2 | 0 | 1 |
| 5 | Không thay đổi | 0 | 0 |

Cả năm lần không có tài nguyên hay quan hệ được thêm/xóa. Lần 3 phát hiện đúng một EC2 thay đổi, 13 tài nguyên không đổi; không còn sai khác giả tại Route Table trong các lần kiểm thử sau khi sửa lỗi.

Báo cáo chi tiết xác định hai trường `name` và `tags.Name` đều đổi từ `diagram-ec2-1` sang `diagram-ec2-1-test`. Hai trường này cùng phản ánh một thao tác đổi tên tài nguyên.

![Kết quả so sánh chi tiết](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/hoang/images/3.1-detailed-comparison.png)

*Hình 3. Giá trị trước và sau của thuộc tính thay đổi.*

## 3. Tích hợp AWS Config và EventBridge

Trung thiết lập AWS Config Continuous Recording cho 10 loại tài nguyên liên quan, sử dụng service-linked role và Delivery Channel lưu vào S3 tại prefix `aws-config/`. Khắc phục lỗi Bucket Policy và trùng Service-linked Role; kiểm tra lịch sử cấu hình và Configuration Snapshot.

Tạo EventBridge rule `architecture-config-change-rule` nhận sự kiện thay đổi cấu hình AWS Config. Rule liên kết Lambda `diagram-test-lambda`, với quyền `lambda:InvokeFunction` giới hạn theo SourceArn. Phạm vi event pattern gồm Target Group bên cạnh 9 loại tài nguyên thu thập độc lập.

**Kết quả:** Recorder có trạng thái SUCCESS, AWS Config ghi nhận lịch sử cấu hình EC2 và xuất Snapshot lên S3; kiểm thử event pattern phù hợp và không phù hợp đều đạt. EventBridge được bật sau khi Lambda sẵn sàng.

![AWS Config Recorder](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/1.2-config-recorder.png)

*Hình 4. AWS Config Recorder hoạt động.*

![EventBridge Lambda target](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/2.4-eventbridge-lambda-target.png)

*Hình 5. EventBridge được liên kết với Lambda.*

## 4. Triển khai Lambda và giám sát CloudWatch

Trung phát triển `lambda_function.py` để lọc sự kiện, xác định tài nguyên thuộc dự án theo tag hoặc snapshot trước đó và gọi Architecture Pipeline. Lambda sử dụng thư mục tạm `/tmp`, lưu sơ đồ, snapshot và báo cáo lên S3 mà không ghi đè Baseline.

Đóng gói Python 3.12, Graphviz và các thư viện Linux bằng Docker x86_64; khắc phục lỗi nhãn chữ hiển thị ô vuông bằng DejaVu Sans và Fontconfig. Cấu hình Lambda 1024 MB RAM, Timeout 120 giây, sử dụng LabRole có sẵn.

CloudWatch ghi log từng giai đoạn thực thi, hỗ trợ giám sát lỗi và hiệu năng. Log Retention được đặt 30 ngày.

| Nội dung | Kết quả |
|---|---:|
| Unit Test Lambda Handler | 10/10 |
| Kiểm thử tổng hợp của Trung tại tuần 3 | 78/78 |
| Duration quan sát | 4358,94 ms |
| Max Memory Used quan sát | 183 MB / 1024 MB |

Số liệu hiệu năng là kết quả của một lần thực thi, chưa phải trung bình kiểm thử tải.

![Lambda thực thi pipeline](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/3.15-lambda-full-pipeline-test.png)

*Hình 6. Lambda xử lý sự kiện và thực thi pipeline.*

![CloudWatch Logs](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/4.3-cloudwatch-pipeline-execution-logs.png)

*Hình 7. Log thực thi trên CloudWatch.*

## 5. Kiểm thử tự động và tự động hóa triển khai Lambda

### 5.1. Kiểm thử end-to-end

Trung thay đổi tên EC2 thành `diagram-ec2-1-week3-test` và xác nhận quy trình:

```mermaid
flowchart LR
    A[Thay đổi tài nguyên AWS] --> B[AWS Config]
    B --> C[EventBridge]
    C --> D[Lambda]
    D --> E[Architecture Pipeline]
    E --> F[Amazon S3]
    D --> G[CloudWatch Logs]
```

Hệ thống tự động sinh sơ đồ và báo cáo so sánh; sau đó tên EC2 được khôi phục. Hoàng thực hiện lại quy trình triển khai thủ công để đưa Comparator mới lên Lambda, kiểm thử sự kiện giả lập và thay đổi EC2 thực tế thành công.

![Báo cáo so sánh tự động](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/5.8-automatic-comparison-report.png)

*Hình 8. Báo cáo được tạo tự động khi EC2 thay đổi.*

![Sơ đồ được sinh tự động](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/trung/images/5.16-final-automatic-architecture-diagram.png)

*Hình 9. Sơ đồ sau khi khôi phục tài nguyên và sửa lỗi font.*

### 5.2. Tự động hóa đóng gói và triển khai

Hoàng bổ sung hai script nhằm thay thế thao tác đóng gói, triển khai thủ công:

| Script | Chức năng |
|---|---|
| `setup.sh` (có sẵn) | Chuẩn bị môi trường CloudShell |
| `run.sh` (có sẵn) | Chạy pipeline thủ công |
| `build_lambda.sh` (mới) | Đóng gói source từ Git HEAD, Python, Graphviz, font; kiểm thử và tạo ZIP |
| `deploy_lambda.sh` (mới) | Sao lưu code cũ, upload S3, cập nhật Lambda, xác minh hash, kiểm thử và khôi phục EventBridge |

Cách sử dụng:

```bash
bash scripts/build_lambda.sh
bash scripts/deploy_lambda.sh /tmp/<ten-goi-zip-vua-tao>.zip
```

**Kết quả:** Gói ZIP dung lượng 81,6 MiB (143,4 MiB khi giải nén), vượt qua kiểm thử import, sinh PNG trên package chỉ đọc và kiểm tra toàn vẹn ZIP. Script deploy cập nhật Lambda thành công, xác minh CodeSha256, kiểm thử sự kiện skipped/success và bật lại EventBridge.

Lần triển khai đầu gặp lỗi thứ tự tham số AWS CLI waiter. Nhóm xác minh rollback bằng lệnh trực tiếp, khôi phục EventBridge, sửa lỗi tại commit `0fdaf9b` và chạy lại thành công với thông báo `Deployment complete`. Nhánh rollback sau sửa lỗi chưa được kiểm thử đầy đủ bằng kịch bản lỗi mới.

### 5.3. Xác minh sau triển khai tự động

Đổi tên EC2 thành `diagram-ec2-1-script-test` mà không gọi Lambda thủ công. Báo cáo lần chạy 21:43:26 UTC ngày 24/12 ghi nhận 1 tài nguyên thay đổi, 13 không đổi, không thêm/xóa tài nguyên hoặc quan hệ; `detailed_changes` xác định đúng tên trước và sau.

Lần chạy lúc 21:43:33 UTC không có thêm thay đổi, nên Latest báo Modified = 0. Báo cáo phát hiện thay đổi vẫn được lưu tại:

`architecture/history/2026-12-24T214326Z-c570fbc0/comparison_report.json`

Tên EC2 được khôi phục và xác nhận trong snapshot cuối. Baseline dùng chung không bị cập nhật; sai khác MemorySize 128 → 1024 MB và Timeout 3 → 120 giây của Lambda so với Baseline cũ là thay đổi cấu hình thật.

## 6. Rà soát bảo mật và chi phí

- ALB mở HTTP cổng 80, EC2 chỉ nhận HTTP từ Security Group ALB. RDS không có inbound tại thời điểm rà soát, không truy cập công khai và bật mã hóa lưu trữ; chưa xác nhận được kết nối EC2–RDS.
- S3 bật Block Public Access, SSE-S3 (AES256) và Versioning; Bucket Policy không công khai.
- Lambda dùng LabRole và quyền gọi hàm giới hạn theo EventBridge rule. Do hạn chế IAM của Learner Lab, chưa xác nhận được quyền tối thiểu của Role.
- Rà soát các EC2, RDS, ALB, EBS và Elastic IP; không phát hiện tài nguyên dư thừa trong phạm vi đã kiểm tra. Giữ hạ tầng phục vụ demo, chưa xóa dữ liệu thử nghiệm hoặc các package S3.

| Nội dung | Kết quả tại thời điểm kiểm tra |
|---|---:|
| Learner Lab – lần kiểm tra của Trung | 4,70/50 USD |
| Learner Lab – lần kiểm tra của Hoàng | 7,40/50 USD (14,8%) |
| Ngân sách còn lại (lần kiểm tra của Hoàng) | 42,60 USD |
| Cost Explorer (01–24/12/2026) | Khoảng 3,30 USD |

Số liệu Learner Lab và Cost Explorer khác phạm vi, không cộng gộp; chưa cập nhật chi phí sau lần triển khai script cuối.

![Rà soát bảo mật RDS và S3](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/hoang/images/4.9-cli-rds-s3-security.png)

*Hình 10. Kiểm tra cấu hình bảo mật trên AWS CLI.*

![Ngân sách Learner Lab](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week3-hoang/docs/reports/week_3/hoang/images/5.4-lab-budget.png)

*Hình 11. Ngân sách tại lần rà soát của Hoàng.*

## 7. Mã nguồn và tài liệu

- [Repository GitHub](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code)
- [Worklog Hoàng](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week3-hoang/docs/reports/week_3/hoang/worklog.md) và [Worklog Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week3-hoang/docs/reports/week_3/trung/worklog.md)
- [Tài liệu triển khai Lambda](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week3-hoang/docs/reports/week_3/trung/lambda-deployment.md)
- [Lịch sử commit Hoàng](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week3-hoang/) và [Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week3-trung/)

| Thành viên | Commit | Nội dung |
|---|---|---|
| Trung | [785bdff](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/785bdff) | AWS Config |
| Trung | [d4afaae](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/d4afaae) | EventBridge |
| Trung | [a458299](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/a458299) | Lambda và Pipeline |
| Hoàng | [f7be223](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/f7be223) | Refactor mã nguồn |
| Hoàng | [009d8ae](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/009d8ae) | Tích hợp mã nguồn |
| Hoàng | [faaa6ee](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/faaa6ee) | Comparator chi tiết |
| Hoàng | [8ae898e](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/8ae898e) | Build Lambda |
| Hoàng | [1012e0d](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/1012e0d) | Deploy Lambda |
| Hoàng | [0fdaf9b](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/0fdaf9b) | Sửa lỗi waiter |

# II. Bảng phân công và nhật ký công việc

| Ngày | Thành viên | Công việc | Thời lượng ước tính | Trạng thái |
|---|---|---|---:|---|
| 23/12 | Hoàng | Rà soát hạ tầng, refactor và tích hợp mã nguồn | 1 giờ | Hoàn thành |
| 23–24/12 | Hoàng | Kiểm thử thay đổi hạ tầng có chủ đích | 2 giờ | Hoàn thành |
| 24/12 | Hoàng | Hoàn thiện Comparator và Unit Test | 2 giờ | Hoàn thành |
| 24/12 | Hoàng | Rà soát bảo mật và chi phí | 1 giờ | Hoàn thành |
| 24–25/12 | Hoàng | Tự động hóa đóng gói, triển khai Lambda và kiểm thử | 3 giờ | Hoàn thành luồng chính |
| 25/12 | Hoàng | Cập nhật README, worklog và báo cáo | 1 giờ | Hoàn thành |
| 22/12 | Trung | Tích hợp AWS Config | 2 giờ | Hoàn thành |
| 22/12 | Trung | Tích hợp EventBridge | 2 giờ | Hoàn thành |
| 22/12 | Trung | Xây dựng Lambda Handler và đóng gói triển khai | 2 giờ | Hoàn thành |
| 22–23/12 | Trung | Tích hợp CloudWatch và giám sát | 1 giờ | Hoàn thành |
| 23/12 | Trung | Kiểm thử tự động và khắc phục lỗi font | 2 giờ | Hoàn thành |
| 23/12 | Trung | Rà soát chi phí, tài liệu triển khai và worklog | 1 giờ | Hoàn thành |

**Tổng thời lượng ước tính:**
- Lê Minh Hoàng: 10 giờ.
- Nguyễn Quốc Trung: 10 giờ.
- Tổng cộng: 20 giờ.

# III. Hạn chế hiện tại

- AWS Config có độ trễ; chưa kiểm thử đầy đủ nhiều sự kiện đồng thời và tính nhất quán của các lần upload.
- Comparator so sánh danh sách ở cấp danh sách; mới kiểm chứng việc loại bỏ sai khác giả với Route Table Associations.
- Chưa kiểm thử đầy đủ mọi trường hợp thêm/xóa tài nguyên, thay đổi quan hệ hoặc rollback sau khi sửa waiter.
- Sơ đồ PNG còn hạn chế về bố cục khi nhiều tài nguyên. Chưa tích hợp sơ đồ tương tác.
- Chưa triển khai IaC cho toàn bộ hạ tầng; hai script chỉ đóng gói và cập nhật Lambda hiện có. Cần tối ưu chi phí và dọn dữ liệu thử nghiệm sau demo.

# IV. Kế hoạch tuần 4

| STT | Công việc | Người phụ trách đề xuất |
|---|---|---|
| 1 | Kiểm thử tổng hợp, ổn định pipeline và xử lý ngoại lệ | Cả hai |
| 2 | Hoàn thiện Comparator và kiểm thử hồi quy | Cả hai |
| 3 | Cải thiện bố cục, đánh giá khả năng mở rộng sơ đồ | Hoàng |
| 4 | Đánh giá hiệu năng Lambda, chi phí, rollback | Cả hai |
| 5 | Hoàn thiện tài liệu, tích hợp code, chuẩn bị demo | Cả hai |

Một số kiểm thử tuần 4 của Trung đã được tích hợp sớm; tuần 4 tiếp tục xác minh và hoàn thiện, không tính lại như công việc mới.

**Kết quả tuần 3:** Hoàn thiện luồng tự động tạo sơ đồ từ thay đổi tài nguyên AWS, báo cáo chi tiết thuộc tính, lưu kết quả trên S3, giám sát CloudWatch và tự động hóa đóng gói, triển khai Lambda.
