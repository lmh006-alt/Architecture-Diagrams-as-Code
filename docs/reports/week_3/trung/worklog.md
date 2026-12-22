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

## Mục 2. Tích hợp Amazon EventBridge

### Công việc đã thực hiện

- Kiểm tra các EventBridge Rule hiện có trong AWS Learner Lab.
- Sử dụng default event bus.
- Xây dựng Event Pattern nhận thông báo thay đổi cấu hình từ AWS Config cho 10 loại tài nguyên.
- Kiểm thử Event Pattern với sự kiện phù hợp và không phù hợp.
- Tạo Rule architecture-config-change-rule.
- Cấu hình Lambda Target là diagram-test-lambda.
- Xác minh Resource-based Policy cho phép EventBridge gọi Lambda.
- Gắn Tags theo quy ước của dự án.

### Kết quả đạt được

- Event Pattern hợp lệ.
- Positive test: PASS.
- Negative test: PASS.
- EventBridge Rule được tạo thành công.
- Lambda Target được cấu hình thành công.
- Quyền lambda:InvokeFunction được cấp và giới hạn theo SourceArn của Rule.
- Không cần tạo thêm IAM Execution Role.
- Rule được giữ ở trạng thái Disabled để tránh kích hoạt khi pipeline chưa sẵn sàng.

### Hạn chế và lưu ý

- AWS Learner Lab giới hạn quyền xem một số IAM Policy và Target của các Rule có sẵn.
- Chưa kiểm thử việc kích hoạt Lambda bằng sự kiện AWS Config thực tế.
- Chưa triển khai mã nguồn pipeline vào Lambda.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng Event Pattern, thiết kế dữ liệu kiểm thử, hướng dẫn cấu hình EventBridge và phân tích quyền IAM. Người thực hiện trực tiếp triển khai, kiểm thử và thu thập minh chứng trên AWS Learner Lab.