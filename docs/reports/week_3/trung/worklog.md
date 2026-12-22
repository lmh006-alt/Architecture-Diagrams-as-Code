## Mục 1. Tích hợp AWS Config

### Công việc đã thực hiện

- Cấu hình AWS Config tại region us-east-1.
- Thiết lập Continuous Recording cho 10 loại tài nguyên.
- Cấu hình IAM Service-linked Role AWSServiceRoleForConfig.
- Cấu hình Delivery Channel sử dụng S3 bucket hiện có với prefix aws-config.
- Khắc phục lỗi Bucket Policy và lỗi trùng tên Service-linked Role.
- Khởi động Configuration Recorder.
- Kiểm tra khả năng phát hiện tài nguyên và lịch sử cấu hình EC2.
- Yêu cầu xuất configuration snapshot và kiểm tra kết quả trên Amazon S3.

### Kết quả đạt được

- Configuration Recorder hoạt động với trạng thái SUCCESS.
- AWS Config phát hiện 2 EC2 Instance và 2 VPC.
- Ghi nhận thành công thông tin cấu hình và Tags của tài nguyên thuộc dự án.
- Configuration Snapshot được chuyển thành công vào S3.
- Bộ đếm tổng hợp tài nguyên chưa được xác nhận cập nhật đầy đủ tại thời điểm kiểm tra.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ hướng dẫn cấu hình AWS Config, xây dựng lệnh AWS CLI, phân tích lỗi IAM và S3 Bucket Policy. Người thực hiện trực tiếp cấu hình, kiểm thử và thu thập minh chứng trên AWS Learner Lab.