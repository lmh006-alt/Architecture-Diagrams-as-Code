# NHẬT KÝ CÔNG VIỆC TUẦN 2

**Đề tài:** Architecture Diagrams as Code

**Người thực hiện:** Nguyễn Quốc Trung

## Mục 4. Hoàn thiện chức năng sinh sơ đồ và cải thiện bố cục

### Công việc đã thực hiện

- Cài đặt và cấu hình môi trường Python, Graphviz.
- Bổ sung icon cho EC2, ALB, RDS và Lambda.
- Cải thiện nhãn hiển thị thông tin tài nguyên.
- Phân nhóm tài nguyên theo VPC, Availability Zone và Subnet.
- Phân biệt Public Subnet và Private Subnet bằng màu sắc.
- Cải thiện đường kết nối và bố cục sơ đồ.
- Xây dựng chương trình kiểm thử bằng dữ liệu giả lập.
- Khắc phục lỗi sinh sơ đồ không hiển thị tài nguyên.

### Kết quả đạt được

Sinh thành công sơ đồ kiến trúc AWS từ dữ liệu giả lập gồm 11 tài nguyên và 9 mối quan hệ. Sơ đồ hiển thị đầy đủ các tài nguyên, thông tin và đường kết nối.

![Sơ đồ kiến trúc sau khi cải tiến](images/4.1-architecture.png)

Bổ sung 4 bài kiểm thử mới và cải tiến bài kiểm thử hiện có. Kết quả 13/13 bài kiểm thử thành công, xác nhận khả năng sinh sơ đồ, lựa chọn icon, phân biệt Public/Private Subnet và xử lý tài nguyên chưa được hỗ trợ.

**Minh chứng:**

![Kết quả kiểm thử](images/4.2-pytest.png)

### Công việc còn lại

Kiểm thử tích hợp chức năng sinh sơ đồ với dữ liệu AWS thực tế

### Khai báo sử dụng AI

Sử dụng ChatGPT để hỗ trợ xây dựng mã nguồn, cải thiện bố cục sơ đồ, phân tích lỗi và hướng dẫn kiểm thử. Người thực hiện trực tiếp chỉnh sửa, chạy chương trình và kiểm tra kết quả.

## Mục 5. So sánh Baseline và Previous Snapshot

### Công việc thực hiện

- Xây dựng module `snapshot.py` để tạo, lưu và đọc Snapshot dưới dạng JSON.
- Xây dựng module `comparator.py` để so sánh Current Snapshot với Baseline và Previous Snapshot.
- Phát hiện tài nguyên được thêm mới, bị xóa, thay đổi cấu hình và thay đổi mối quan hệ.
- Xây dựng dữ liệu giả lập và bổ sung 9 bài Unit Test.

### Kết quả đạt được

- Tạo thành công 3 Snapshot và báo cáo `comparison_report.json`.
- Phát hiện chính xác các thay đổi trên dữ liệu giả lập.
- Kết quả kiểm thử: 22/22 bài Unit Test thành công.

### Minh chứng

![Kết quả so sánh Snapshot](images/5.1-comparison-demo.png)

![Kết quả Unit Test](images/5.2-pytest.png)

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng module Snapshot, Comparator, dữ liệu giả lập và Unit Test. Sinh viên thực hiện triển khai, chạy thử và kiểm tra kết quả trên môi trường cục bộ.

### Công việc còn lại

Tích hợp với dữ liệu thu thập từ AWS thực tế và lưu trữ kết quả trên S3.

## Mục 6. Lưu trữ kết quả và quản lý phiên bản trên Amazon S3

### Công việc thực hiện

- Xây dựng module `storage.py` sử dụng thư viện Boto3 để tương tác với Amazon S3.
- Tổ chức lưu trữ dữ liệu theo cấu trúc baseline, latest và history.
- Xây dựng cơ chế bảo vệ Baseline Snapshot, không ghi đè khi đã tồn tại.
- Đọc Previous Snapshot từ S3 để phục vụ quá trình so sánh.
- Bổ sung prefix riêng để kiểm thử mà không ảnh hưởng đến dữ liệu chính của nhóm.
- Kiểm thử upload, đọc dữ liệu và quản lý phiên bản trên S3 thực tế.
- Bổ sung 14 bài Unit Test cho module lưu trữ.

### Kết quả đạt được

- Kết nối thành công với AWS Learner Lab tại region us-east-1.
- Sử dụng bucket architecture-diagrams-471112592917 đã bật S3 Versioning.
- Upload thành công sơ đồ PNG, Snapshot JSON và báo cáo so sánh.
- Lưu trữ lịch sử riêng biệt cho từng lần chạy.
- Đọc lại thành công Previous Snapshot và bảo vệ Baseline.
- Kiểm tra các phiên bản object trên Amazon S3.
- Kết quả kiểm thử tổng hợp: 36/36 bài Unit Test thành công.

### Minh chứng

![Kết quả Unit Test S3](images/6.1-pytest.png)

![Trạng thái S3 Versioning](images/6.2-s3-versioning.png)

![Kết quả upload lần đầu](images/6.3-s3-upload.png)

![Kết quả upload lần thứ hai](images/6.4-s3-second-run.png)

![Cấu trúc lưu trữ trên S3](images/6.5-s3-objects.png)

![Lịch sử các lần chạy](images/6.6-s3-history.png)

![Các phiên bản object trên S3](images/6.7-s3-object-versions.png)

![Kết quả kiểm thử tổng hợp](images/6.8-final-pytest.png)

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng module lưu trữ S3, chương trình demo, Unit Test và hướng dẫn kết nối AWS Learner Lab. Sinh viên trực tiếp triển khai, kiểm thử và thu thập minh chứng trên AWS.

### Công việc còn lại

Phối hợp với thành viên phụ trách Resource Collector và Graph Builder để tích hợp các module thành một quy trình hoàn chỉnh. Dữ liệu upload trong quá trình kiểm thử là dữ liệu giả lập, chưa phải kết quả thu thập toàn bộ hạ tầng AWS thực tế.