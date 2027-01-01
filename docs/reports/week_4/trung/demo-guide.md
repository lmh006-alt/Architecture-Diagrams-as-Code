# Hướng dẫn và kết quả kiểm thử demo – Tuần 4

## 1. Mục tiêu

Kiểm tra khả năng triển khai và vận hành hệ thống Architecture Diagrams as Code sau khi tích hợp mã nguồn của các thành viên, bảo đảm hệ thống có thể tự động phát hiện thay đổi tài nguyên AWS, sinh sơ đồ kiến trúc, tạo snapshot, so sánh thay đổi và lưu kết quả lên Amazon S3.

### Cách trình diễn phiên bản week4-final

Các mục 2–7 và 9 ghi lại lần thử AWS ngày 25/12/2026 trên `week4-trung`. Tên ZIP, ID tài nguyên, đường dẫn lịch sử và ảnh thuộc lần thử đó. Khi trình diễn bản mới, dùng [hướng dẫn AWS](../../../guides/aws-deployment.md) và đúng gói từ Git HEAD đã tích hợp. Không dùng lại đường dẫn ZIP tạm của lần trước.

1. Sau khi [cài đặt dự án](../../../../README.md), chạy `python main.py` để đọc tài nguyên AWS mà không upload. Nếu cần demo HTML ngoại tuyến, chạy `python -m examples.demo_large_architecture` với dữ liệu giả lập và mở `output/demo/small/architecture.html`.
2. Với pipeline chính, mở `output/architecture.png` và giới thiệu Region Overview, VPC Detail, AZ/Subnet Detail. Mở `output/architecture.html` bằng trình duyệt, đi từ Region → VPC → AZ → Subnet, chọn nhóm và xem thành viên.
3. Tìm theo tên, ID hoặc loại. Chọn đường nối để xem quan hệ, thử lọc theo tài nguyên và loại liên kết, rồi **Bỏ chọn**. Thử **+**, **−**, **Vừa khung**, **Quay lại** và **Tổng quan**.
4. Nếu đã triển khai bản mới, kiểm tra đủ `architecture.png`, `architecture.html`, `comparison_report.json` và `snapshot.json` trong `architecture/latest/` và `architecture/history/<run_id>/`. Tải HTML về máy để mở. So sánh VersionId của Baseline trước và sau demo.
5. Nếu upload lỗi, kiểm tra lịch sử và các phiên bản trong `latest/`. Snapshot được ghi cuối. Pipeline chỉ có thể khôi phục các file vừa cập nhật có bản cũ. Rollback mã Lambda bằng `previous.zip` là quy trình riêng.

**Stress Test 9 dùng dữ liệu giả lập** với 201 tài nguyên, 2436 quan hệ, 43 phạm vi hiển thị và 0 cảnh báo định tuyến. Kết quả này độc lập với lần thử AWS dưới đây.

## 2. Môi trường thực hiện

- Người thực hiện: Nguyễn Quốc Trung – 24110364.
- Ngày kiểm thử: 25/12/2026.
- Nhánh mã nguồn: `week4-trung`.
- Commit triển khai: `c151015`.
- AWS Region: `us-east-1`.
- Lambda: `diagram-test-lambda`.
- EventBridge Rule: `architecture-config-change-rule`.
- S3 Bucket: `architecture-diagrams-471112592917`.
- S3 Prefix: `architecture/`.
- Lambda Runtime: Python 3.12.
- Lambda Memory: 1024 MB.
- Lambda Timeout: 120 giây.

## 3. Kiểm tra môi trường trước triển khai

Trước khi triển khai, kiểm tra các thành phần:

- AWS Config đang ghi nhận cấu hình tài nguyên.
- EventBridge Rule ở trạng thái ENABLED.
- Lambda ở trạng thái Active và Successful.
- S3 Versioning được bật.
- Baseline tồn tại và được ghi nhận thông tin phiên bản trước khi kiểm thử.

Mã nguồn được lấy từ nhánh `week4-trung` thông qua Git worktree riêng trong CloudShell để không ảnh hưởng đến thư mục làm việc của thành viên khác.

**Minh chứng:**

- [7.1 – Kiểm tra môi trường triển khai](images/7.1-deployment-environment-verification.png)
- [7.2 – Trạng thái dịch vụ AWS](images/7.2-aws-services-before-deployment.png)
- [7.3 – S3 và Baseline trước triển khai](images/7.3-s3-baseline-before-deployment.png)

## 4. Đóng gói và triển khai Lambda

### 4.1. Đóng gói tự động

Sử dụng script:

`bash scripts/build_lambda.sh`

Script thực hiện đóng gói mã nguồn, cài đặt thư viện, Graphviz, font chữ, kiểm thử khả năng sinh ảnh PNG và kiểm tra tính toàn vẹn của file ZIP.

Kết quả:

| Nội dung | Kết quả |
|---|---|
| Dung lượng ZIP | 85.543.866 bytes |
| Dung lượng giải nén | 150.342.434 bytes |
| Kiểm thử sinh ảnh PNG | Thành công |
| Kiểm tra tính toàn vẹn | Thành công |
| Giới hạn dung lượng giải nén | Đạt |

SHA-256 của gói triển khai:

`949d5f6e9fb98abce2b17eaae1f8fff2aa9c66503b2a6c2098e488c1c6162b3a`

### 4.2. Triển khai tự động

Sử dụng script:

`bash scripts/deploy_lambda.sh /tmp/architecture-lambda.ch8pcgRQ.zip`

Script thực hiện sao lưu phiên bản Lambda hiện tại, tải gói triển khai lên S3, tạm dừng EventBridge, cập nhật Lambda, kiểm thử và khôi phục trạng thái EventBridge.

Sau triển khai, kiểm tra trạng thái Lambda, mã SHA-256 và trạng thái EventBridge.

Script có cơ chế rollback khi triển khai thất bại. Tuy nhiên, kịch bản kiểm thử lần này không chủ động gây lỗi để kiểm chứng rollback.

**Minh chứng:**

- [7.4 – Đóng gói Lambda thành công](images/7.4-automated-lambda-build-success.png)
- [7.5 – Kiểm tra tính toàn vẹn gói ZIP](images/7.5-lambda-package-integrity-verification.png)
- [7.6 – Triển khai Lambda tự động](images/7.6-automated-lambda-deployment-success.png)
- [7.7 – Kiểm tra Lambda sau triển khai](images/7.7-lambda-post-deployment-verification.png)

## 5. Kịch bản demo End-to-End

### 5.1. Kiểm tra trạng thái ban đầu

Kiểm tra tài nguyên EC2 thuộc dự án và tải snapshot, comparison report hiện tại từ S3 để đối chiếu.

Tài nguyên được lựa chọn kiểm thử:

- Instance ID: `i-0b51b5dc3b142d071`.
- Name ban đầu: `diagram-ec2-1`.

### 5.2. Thay đổi tài nguyên có chủ đích

Thay đổi Tag Name của EC2 từ `diagram-ec2-1` thành `diagram-ec2-1-week4-demo`.

Lệnh thực hiện:

`aws ec2 create-tags --resources i-0b51b5dc3b142d071 --tags Key=Name,Value=diagram-ec2-1-week4-demo --region us-east-1`

Không kích hoạt Lambda thủ công trong quá trình kiểm thử này.

Luồng xử lý:

EC2 → AWS Config → EventBridge → Lambda → S3.

### 5.3. Kiểm tra CloudWatch Logs

AWS Config ghi nhận thay đổi lúc 12:12:29 UTC.

Lambda bắt đầu xử lý lúc 12:12:39 UTC và hoàn thành lúc 12:12:42 UTC.

| Chỉ số | Kết quả |
|---|---:|
| Tổng số tài nguyên | 14 |
| Tổng số quan hệ | 24 |
| Thời gian xử lý Lambda | 3357,93 ms |
| Bộ nhớ sử dụng tối đa | 195 MB |
| Trạng thái pipeline | Thành công |

### 5.4. Kiểm tra kết quả trên S3

Thư mục History của lần kiểm thử:

`architecture/history/2026-12-25T121241Z-1bf73cc1/`

Các file kết quả:

- `architecture.png`: Sơ đồ kiến trúc.
- `snapshot.json`: Trạng thái tài nguyên và quan hệ.
- `comparison_report.json`: Báo cáo so sánh thay đổi.

Kết quả so sánh:

| Trạng thái | Baseline | Previous |
|---|---:|---:|
| Added | 0 | 0 |
| Removed | 0 | 0 |
| Modified | 4 | 1 |
| Unchanged | 10 | 13 |
| Added relationships | 0 | 0 |
| Removed relationships | 0 | 0 |

Previous Comparison ghi nhận đúng một tài nguyên thay đổi trong lần kiểm thử.

### 5.5. Kiểm tra chi tiết thuộc tính

Báo cáo `detailed_changes` xác định:

| Thuộc tính | Before | After |
|---|---|---|
| name | diagram-ec2-1 | diagram-ec2-1-week4-demo |
| tags.Name | diagram-ec2-1 | diagram-ec2-1-week4-demo |

Hai thuộc tính thay đổi thuộc cùng một tài nguyên EC2.

Kết quả chứng minh hệ thống không chỉ phát hiện tài nguyên thay đổi mà còn xác định được thuộc tính và giá trị trước, sau thay đổi.

**Minh chứng:**

- [7.8 – Trạng thái trước thay đổi](images/7.8-e2e-before-resource-change.png)
- [7.9 – Thay đổi Tag EC2](images/7.9-intentional-ec2-tag-change.png)
- [7.10 – Lambda thực thi tự động](images/7.10-e2e-automatic-lambda-execution.png)
- [7.11 – Kết quả History trên S3](images/7.11-e2e-s3-history-results.png)
- [7.12 – So sánh chi tiết thuộc tính](images/7.12-e2e-detailed-property-changes.png)

## 6. Khôi phục tài nguyên sau kiểm thử

Khôi phục Tag Name của EC2:

`aws ec2 create-tags --resources i-0b51b5dc3b142d071 --tags Key=Name,Value=diagram-ec2-1 --region us-east-1`

AWS Config ghi nhận trạng thái khôi phục lúc 12:19:09 UTC.

CloudWatch ghi nhận hai lượt thực thi Lambda gần đồng thời và cả hai hoàn thành thành công.

| Chỉ số | Lần 1 | Lần 2 |
|---|---:|---:|
| Thời gian xử lý (ms) | 4222,35 | 4252,38 |
| Bộ nhớ sử dụng (MB) | 187 | 187 |
| Baseline Modified | 1 | 1 |
| Baseline Unchanged | 13 | 13 |
| Previous Modified | 3 | 3 |
| Previous Unchanged | 11 | 11 |

Báo cáo chi tiết ghi nhận ba nhóm tài nguyên thay đổi:

- Thay đổi thuộc tính `properties.TargetGroups`.
- Khôi phục `name`, `tags.Name` và thay đổi trạng thái EC2.
- Thay đổi trạng thái của một EC2 khác.

Các thuộc tính trạng thái EC2 ghi nhận giá trị chuyển từ `stopped` sang `running`, tương ứng mã trạng thái từ 80 sang 16.

Chưa xác định nguyên nhân cụ thể của thay đổi TargetGroups và việc xuất hiện hai lượt thực thi gần đồng thời. Đây là những nội dung cần tiếp tục theo dõi, đặc biệt khi đánh giá khả năng xử lý đồng thời của pipeline.

**Minh chứng:**

- [7.13 – Khôi phục Tag EC2](images/7.13-ec2-original-tag-restored.png)
- [7.14 – Lịch sử thay đổi AWS Config](images/7.14-aws-config-resource-change-history.png.png)
- [7.15 – Lambda thực thi sau khôi phục](images/7.15-e2e-restoration-lambda-execution.png)
- [7.16 – Chi tiết thay đổi sau khôi phục](images/7.16-restoration-detailed-property-changes.png)

## 7. Kiểm tra bảo toàn Baseline

Sau khi triển khai và kiểm thử, kiểm tra lại đối tượng `architecture/baseline/snapshot.json`.

| Thông số | Giá trị |
|---|---|
| ETag | 25234fbce62b69503b126222e14f5f0f |
| LastModified | 2026-12-18T07:02:34+00:00 |
| ContentLength | 19790 bytes |
| VersionId | Không thay đổi so với trước kiểm thử |

Baseline được giữ nguyên trong quá trình triển khai và kiểm thử.

**Minh chứng:**

- [7.17 – Kiểm tra bảo toàn Baseline](images/7.17-baseline-preservation-verification.png)

## 8. Trình tự đề xuất khi demo trước giảng viên

1. Giới thiệu ngắn gọn kiến trúc và luồng xử lý của hệ thống.
2. Trình bày cấu trúc mã nguồn và kết quả 169/169 bài kiểm thử local đạt, độ bao phủ câu lệnh 65% trên `week4-final`.
3. Giới thiệu script đóng gói và triển khai Lambda tự động.
4. Kiểm tra trạng thái AWS Config, EventBridge, Lambda và S3.
5. Thay đổi Tag Name của EC2 có chủ đích.
6. Theo dõi quá trình xử lý tự động trên CloudWatch.
7. Tải PNG và HTML từ S3, mở HTML trong trình duyệt rồi đối chiếu snapshot và báo cáo của cùng lần chạy.
8. Trình bày kết quả so sánh Baseline và Previous.
9. Giải thích chức năng so sánh chi tiết thuộc tính.
10. Khôi phục Tag EC2 và kiểm tra Baseline.

Không khởi tạo lại Baseline trong quá trình demo. Nếu AWS Config chuyển sự kiện chậm, sử dụng ảnh minh chứng và kết quả kiểm thử đã lưu để trình bày trong thời gian chờ.

## 9. Kết luận của đợt thử ngày 25/12/2026

Quá trình kiểm thử xác nhận hệ thống có thể tự động tiếp nhận sự kiện thay đổi tài nguyên AWS, thu thập dữ liệu, sinh sơ đồ kiến trúc, tạo snapshot, so sánh chi tiết thuộc tính và lưu kết quả lên S3.

Phiên bản mã nguồn tích hợp đã được đóng gói, triển khai và kiểm thử trên môi trường AWS thực tế. Tài nguyên kiểm thử được khôi phục và Baseline được bảo toàn.

Các giới hạn còn lại gồm kiểm chứng rollback khi xảy ra lỗi triển khai, đánh giá xử lý đồng thời và phân tích nguyên nhân thay đổi TargetGroups.

Kết quả kiểm thử và ảnh minh chứng được sử dụng để chuẩn bị cho buổi báo cáo, trình diễn sản phẩm cuối kỳ.