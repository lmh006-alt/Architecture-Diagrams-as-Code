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

## Mục 3. Tích hợp EventBridge → Lambda và Architecture Pipeline

### Công việc đã thực hiện

- Phát triển Lambda Handler tiếp nhận sự kiện thay đổi cấu hình từ AWS Config.
- Kiểm tra nguồn sự kiện, loại sự kiện và phạm vi tài nguyên thuộc dự án.
- Bổ sung cơ chế đối chiếu Previous Snapshot và Baseline để hỗ trợ nhận diện tài nguyên bị xóa hoặc bị gỡ Tags.
- Tích hợp Handler với Architecture Pipeline hiện có.
- Sử dụng thư mục tạm `/tmp` trong môi trường Lambda.
- Đóng gói thư viện Python và Graphviz bằng Docker tương thích với môi trường Lambda Python 3.12, kiến trúc x86_64.
- Kiểm thử khả năng import thư viện và tạo ảnh PNG trong môi trường chỉ đọc.
- Cấu hình Lambda với Memory 1024 MB và Timeout 120 giây.
- Upload gói triển khai lên S3 và cập nhật Lambda.
- Kiểm thử sự kiện không hợp lệ, tài nguyên ngoài dự án và quy trình thực thi đầy đủ.

### Kết quả đạt được

- Lambda Handler vượt qua 10 Unit Test.
- Toàn bộ dự án đạt 78/78 test thành công.
- Lambda được triển khai thành công trên AWS Learner Lab.
- Lambda có khả năng lọc sự kiện và tài nguyên ngoài phạm vi dự án.
- Pipeline thực hiện thành công quá trình thu thập tài nguyên, chuẩn hóa dữ liệu, xây dựng đồ thị, tạo sơ đồ và so sánh Snapshot.
- Kết quả được lưu vào các thư mục latest và history trên Amazon S3.
- Không ghi đè Baseline đã được phê duyệt.

### Commit

- [a458299 – feat: integrate AWS Config events with Lambda architecture pipeline](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/a458299)

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ xây dựng Lambda Handler, Unit Test, hướng dẫn đóng gói Graphviz, cấu hình môi trường thực thi và phân tích kết quả kiểm thử. Người thực hiện trực tiếp cập nhật mã nguồn, chạy kiểm thử, triển khai Lambda và thu thập minh chứng.

## Mục 4. Tích hợp CloudWatch và logging

### Công việc đã thực hiện

- Kiểm tra Log Group được tạo tự động tại `/aws/lambda/diagram-test-lambda`.
- Cấu hình thời gian lưu trữ log là 30 ngày.
- Kiểm tra Log Stream của các lần thực thi Lambda.
- Xác minh log của từng giai đoạn trong Architecture Pipeline.
- Kiểm tra thông tin lỗi, trạng thái xử lý và kết quả lưu dữ liệu lên S3.
- Theo dõi các chỉ số Invocations, Duration, Errors và Throttles.
- Đánh giá thời gian thực thi và mức sử dụng bộ nhớ.

### Kết quả đạt được

| Chỉ số | Kết quả |
|---|---:|
| Duration | 4358.94 ms |
| Billed Duration | 4359 ms |
| Memory Size | 1024 MB |
| Max Memory Used | 183 MB |
| Tỷ lệ sử dụng bộ nhớ | 17.87% |
| Log Retention | 30 ngày |

- CloudWatch ghi nhận thành công các giai đoạn thực thi Pipeline.
- Có thể theo dõi trạng thái hoạt động và phân tích lỗi thông qua CloudWatch Logs.
- Giữ nguyên cấu hình Memory 1024 MB để đảm bảo điều kiện kiểm thử tự động hóa.
- Việc tối ưu Memory sẽ được đánh giá thêm trong tuần 4.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ hướng dẫn cấu hình CloudWatch, phân tích log, đánh giá hiệu năng và đề xuất phương án tối ưu chi phí. Người thực hiện trực tiếp kiểm tra các chỉ số và thu thập minh chứng.

## Mục 5. Kiểm thử quy trình tự động hóa

### Công việc đã thực hiện

- Kiểm tra trạng thái EventBridge Rule và Lambda Target.
- Kích hoạt Rule architecture-config-change-rule.
- Ghi nhận trạng thái EC2 và Previous Snapshot trước khi thay đổi.
- Thực hiện thay đổi có chủ đích đối với Tag Name của EC2 thuộc dự án.
- Kiểm tra lịch sử cấu hình trên AWS Config.
- Xác minh Lambda được kích hoạt tự động thông qua EventBridge.
- Kiểm tra CloudWatch Logs và kết quả so sánh Snapshot trên S3.
- Kiểm tra sơ đồ kiến trúc được tạo tự động.
- Phát hiện và khắc phục lỗi hiển thị font chữ trong môi trường Lambda.
- Khôi phục Tag Name ban đầu và kiểm thử lại quy trình tự động hóa.

### Thay đổi hạ tầng có chủ đích

| Thuộc tính | Giá trị |
|---|---|
| Resource Type | AWS::EC2::Instance |
| Resource ID | i-0b51b5dc3b142d071 |
| Thuộc tính kiểm thử | Name và tags.Name |
| Giá trị ban đầu | diagram-ec2-1 |
| Giá trị sau thay đổi | diagram-ec2-1-week3-test |
| Giá trị sau khôi phục | diagram-ec2-1 |

Thay đổi không yêu cầu khởi động lại EC2, không thay đổi loại Instance và không tạo thêm tài nguyên AWS. Các Tag Project và Owner được giữ nguyên.

### Lỗi phát sinh và cách khắc phục

**Hiện tượng:** Sơ đồ được tạo thành công trên Lambda nhưng các nhãn văn bản hiển thị dưới dạng ô vuông.

**Nguyên nhân:** Gói triển khai Graphviz chưa chứa font chữ cần thiết cho môi trường Lambda.

**Giải pháp:**

- Tạm dừng EventBridge Rule trong quá trình sửa lỗi.
- Bổ sung font DejaVu Sans vào gói triển khai.
- Tạo file cấu hình Fontconfig.
- Cấu hình FONTCONFIG_PATH và FONTCONFIG_FILE.
- Kiểm thử khả năng hiển thị văn bản trong Docker.
- Đóng gói và triển khai lại Lambda.
- Kiểm thử sơ đồ thực tế trên Lambda.
- Kích hoạt lại EventBridge Rule.

**Kết quả:** Sơ đồ hiển thị đúng nội dung văn bản, tên tài nguyên, biểu tượng AWS và các đường kết nối.

### Kết quả đạt được

- AWS Config ghi nhận thay đổi Tag Name của EC2.
- EventBridge tự động kích hoạt Lambda.
- Architecture Pipeline thực thi thành công.
- CloudWatch ghi nhận quá trình xử lý sự kiện.
- S3 lưu trữ sơ đồ, Snapshot và báo cáo so sánh.
- Sơ đồ phản ánh tên EC2 sau khi thay đổi.
- Tag Name được khôi phục về giá trị ban đầu.
- Quy trình tự động hóa tiếp tục hoạt động sau khi khắc phục lỗi font chữ.
- Baseline được giữ nguyên trong quá trình kiểm thử.

### Hạn chế và hướng cải thiện

- AWS Config cần thời gian để ghi nhận thay đổi, do đó quy trình không diễn ra tức thời.
- Một số nhãn tài nguyên trên sơ đồ còn chồng lấn.
- Chưa kiểm thử đầy đủ mọi loại sự kiện thay đổi tài nguyên trên AWS thực tế.
- Cần đánh giá thêm khả năng xử lý nhiều sự kiện đồng thời.
- Quy trình đóng gói Lambda hiện còn thực hiện thủ công.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ thiết kế kịch bản kiểm thử, xây dựng lệnh AWS CLI, phân tích CloudWatch Logs, xác định nguyên nhân lỗi font và hướng dẫn khắc phục. Người thực hiện trực tiếp thay đổi tài nguyên, triển khai, kiểm thử và thu thập minh chứng.

## Mục 6. Tổng hợp minh chứng, commit, worklog và báo cáo

### Công việc đã thực hiện

- Tổng hợp ảnh minh chứng từ bước chuẩn bị môi trường đến kiểm thử tự động hóa.
- Cập nhật Worklog theo từng nhiệm vụ.
- Ghi nhận kết quả kiểm thử, lỗi phát sinh và phương án khắc phục.
- Tổng hợp các commit đã thực hiện trên nhánh week3-trung.

### Danh sách commit

| Commit | Nội dung |
|---|---|
| [785bdff](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/785bdff) | Tích hợp và kiểm chứng AWS Config |
| [d4afaae](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/d4afaae) | Tích hợp EventBridge và kiểm thử Event Pattern |
| [a458299](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/a458299) | Tích hợp AWS Config Event với Lambda và Architecture Pipeline |

### Tổng kết

Hoàn thành các nhiệm vụ kỹ thuật được phân công trong tuần 3, bao gồm tích hợp AWS Config, EventBridge, Lambda, CloudWatch và kiểm thử quy trình tự động tạo sơ đồ kiến trúc AWS khi tài nguyên thay đổi.

Kết quả là nền tảng để tiếp tục kiểm thử mở rộng, tối ưu chi phí, cải thiện bố cục sơ đồ và hoàn thiện báo cáo trong tuần 4.

### Tài liệu triển khai

- Hoàn thành tài liệu [lambda-deployment.md](lambda-deployment.md).
- Ghi lại quy trình đóng gói thư viện Python, Graphviz và Fontconfig.
- Ghi nhận cấu hình Lambda, các biến môi trường và quy trình kiểm thử sau triển khai.

### Rà soát chi phí AWS Learner Lab

| Nội dung | Kết quả |
|---|---:|
| Tổng ngân sách | 50 USD |
| Ngân sách đã sử dụng | 4.70 USD |
| Ngân sách còn lại | 45.30 USD |
| Tỷ lệ sử dụng | 9.4% |

- Rà soát 2 EC2 Instance, 1 RDS Instance và 1 Application Load Balancer.
- Không phát hiện tài nguyên dư thừa trong ba nhóm tài nguyên được kiểm tra.
- Giữ lại hạ tầng phục vụ kiểm thử và demo tuần 4.
- Cấu hình CloudWatch Log Retention là 30 ngày nhằm hạn chế chi phí lưu trữ.
- Không tạo thêm tài nguyên tính phí không cần thiết trong quá trình kiểm thử.

### Công việc tiếp theo

- Commit và push toàn bộ tài liệu, ảnh minh chứng.
- Tạo Pull Request để review và tích hợp vào nhánh main.
- Tiếp tục đánh giá chi phí, tối ưu Lambda và cải thiện bố cục sơ đồ trong tuần 4.

### Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ tổng hợp nội dung Worklog, hệ thống hóa kết quả kiểm thử và trình bày báo cáo. Người thực hiện chịu trách nhiệm kiểm tra tính chính xác của nội dung, minh chứng và mã nguồn.