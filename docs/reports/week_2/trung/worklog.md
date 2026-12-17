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