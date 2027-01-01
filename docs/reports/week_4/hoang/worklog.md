# BÁO CÁO TUẦN 4

**Đề tài:** Architecture Diagrams as Code: Auto-Generating Diagrams from Running AWS Resources

**Nhóm:** DevOps & IaC  
**Sinh viên:** Lê Minh Hoàng – 24110216  
**GVHD:** Huỳnh Xuân Phụng  
**Ngày báo cáo:** 01/01/2027

## 1. Rà soát và kiểm thử hệ thống

Trong tuần 4, em tập trung cải tiến sơ đồ kiến trúc, tối ưu mã nguồn, kiểm thử hồi quy và triển khai phiên bản hoàn thiện lên AWS. Các chức năng thu thập tài nguyên, xây dựng quan hệ, tạo snapshot và so sánh thay đổi từ các tuần trước được giữ nguyên.

Sau khi cải tiến, bộ 166 bài kiểm thử gốc vẫn đạt. Bổ sung 3 bài kiểm thử liên quan đến tích hợp hai định dạng sơ đồ, lưu kết quả trên S3 và xử lý lỗi cập nhật dữ liệu. Kết quả cuối cùng: **169/169 bài kiểm thử đạt trong 6,67 giây**.

![Kết quả kiểm thử hồi quy](images/01-regression-tests.webp)

*Hình 1. Kết quả chạy pytest sau khi tối ưu hệ thống.*

## 2. Cải tiến sơ đồ kiến trúc

### 2.1. Sơ đồ PNG tổng quan

Sử dụng lại Graphviz, thay thế cách bố trí nhiều tài nguyên và đường nối trên một ảnh bằng bố cục tổng quan gồm ba khu vực có kích thước đồng đều: Region Overview, VPC Detail và AZ/Subnet Detail.

Mỗi loại tài nguyên được thể hiện bằng biểu tượng AWS và số lượng ×N. Các quan hệ được tổng hợp theo loại ở phần dưới của ảnh. Cách bố trí này giúp ảnh tổng quan giữ được tính dễ đọc khi số lượng tài nguyên tăng lên.

![Sơ đồ PNG tổng quan trên AWS](images/02-architecture-overview.webp)

*Hình 2. Sơ đồ PNG tổng quan của hệ thống thực tế với 14 tài nguyên và 24 quan hệ.*

### 2.2. Sơ đồ HTML tương tác

Xây dựng sơ đồ HTML theo cấu trúc phân cấp Region → VPC → Availability Zone → Subnet. Người dùng có thể mở từng phạm vi, xem thông tin tài nguyên và lọc quan hệ. Mỗi nhóm hiển thị tối đa 4 tài nguyên riêng lẻ; khi vượt giới hạn, hệ thống gom nhóm và cung cấp danh sách để xem chi tiết.

Đường nét liền thể hiện quan hệ trực tiếp, đường nét đứt thể hiện quan hệ đại diện tới tài nguyên bên trong; ký hiệu ×N cho biết số quan hệ được gom. Thuật toán định tuyến ưu tiên tránh vật cản, hạn chế giao cắt và đường nối chồng lên nhau.

![Sơ đồ HTML tương tác](images/03-interactive-architecture.webp)

*Hình 3. Sơ đồ HTML tại phạm vi VPC, hiển thị mạng, Availability Zone, các dịch vụ dùng chung và quan hệ giữa chúng.*

## 3. Kiểm thử khả năng xử lý nhiều tài nguyên

Sử dụng dữ liệu mô phỏng để kiểm tra các trường hợp quá tải: 100 EC2, nhiều ALB và EC2, nhiều RDS, quan hệ tham chiếu hỗn hợp, nhiều VPC, AZ, subnet và region, trường hợp kết hợp và dữ liệu rỗng.

Kịch bản tổng hợp (Stress Test 9) được sử dụng để kiểm tra đầu ra khi nhiều loại tài nguyên cùng tăng số lượng.

| Chỉ tiêu | Dữ liệu AWS thực tế | Stress Test 9 |
|---|---:|---:|
| Tài nguyên | 14 | 201 |
| Quan hệ | 24 | 2.436 |
| VPC | 1 | 10 |
| Availability Zone | 2 | 6 |
| Subnet | 4 | 26 |
| Phạm vi điều hướng HTML | 8 | 43 |
| Cảnh báo định tuyến | 0 | 0 |
| Đường nối chưa định tuyến | 0 | 0 |
| File PNG tổng quan | 1 | 1 |

![Sơ đồ tổng quan Stress Test 9](images/04-stress-test-9.webp)

*Hình 4. PNG của kịch bản tổng hợp 201 tài nguyên và 2.436 quan hệ.*

Kết quả cho thấy việc gom nhóm giúp PNG duy trì bố cục tổng quan cố định, trong khi HTML cung cấp khả năng xem chi tiết từng phạm vi. Dữ liệu Stress Test 9 là dữ liệu mô phỏng, không phải số tài nguyên được triển khai trên AWS Learner Lab.

## 4. Tối ưu mã nguồn và tích hợp đầu ra

Rà soát các module có logic trùng lặp, dùng chung nguồn biểu tượng AWS, chuẩn hóa các hàm hỗ trợ thu thập dữ liệu và ghi JSON. Giữ riêng các module phân cấp, bố cục, phép chiếu quan hệ và định tuyến để bảo đảm trách nhiệm của từng thành phần.

Pipeline thu thập tài nguyên một lần, chuẩn hóa và xây dựng một ArchitectureGraph dùng chung cho PNG, HTML và snapshot. Kết quả đối chiếu trước và sau refactor trên dữ liệu thực tế và Stress Test 9 cho thấy hai định dạng sơ đồ được giữ nguyên.

Đầu ra sau mỗi lần chạy gồm:

| File | Nội dung |
|---|---|
| `architecture.png` | Sơ đồ kiến trúc tổng quan |
| `architecture.html` | Sơ đồ kiến trúc tương tác |
| `inventory.json` | Dữ liệu thu thập từ AWS |
| `normalized.json` | Dữ liệu tài nguyên đã chuẩn hóa |
| `graph.json` | Danh sách tài nguyên và quan hệ |
| `snapshot.json` | Trạng thái kiến trúc tại thời điểm chạy |
| `comparison_report.json` | Báo cáo so sánh khi bật lưu trữ S3 |

## 5. Triển khai và kiểm thử trên AWS

### 5.1. Triển khai phiên bản mới

Đóng gói mã nguồn cùng Graphviz trên AWS CloudShell bằng script build hiện có. Gói Lambda được kiểm tra import, khả năng sinh PNG và tính toàn vẹn ZIP trước khi triển khai.

Triển khai lên Lambda `diagram-test-lambda` tại `us-east-1`, sử dụng Python 3.12, bộ nhớ 1.024 MB và timeout 120 giây. Script triển khai sao lưu mã cũ, xác minh mã mới, kiểm thử sự kiện hợp lệ và không hợp lệ, sau đó bật lại EventBridge.

![Triển khai Lambda thành công](images/05-lambda-deployment.webp)

*Hình 5. Kết quả kiểm tra và cập nhật Lambda trên AWS CloudShell.*

Kiểm tra S3 cho thấy `latest/` chứa đủ PNG, HTML, snapshot và comparison report; `history/` lưu kết quả theo từng lần chạy. VersionId và ETag của snapshot baseline không đổi sau triển khai.

![Kiểm tra đầu ra trên S3 và baseline](images/06-s3-output-verification.webp)

*Hình 6. Các tệp đầu ra trên S3 và thông tin baseline sau triển khai.*

### 5.2. Kiểm thử thay đổi tài nguyên thực tế

Thực hiện đổi tag Name của một EC2 từ `diagram-ec2-1` thành `diagram-ec2-1-demo`. AWS Config phát hiện thay đổi, EventBridge kích hoạt Lambda và pipeline tự động tạo lại sơ đồ, snapshot và báo cáo trên S3.

Kết quả so sánh với lần chạy liền trước:

| Chỉ tiêu | Kết quả |
|---|---:|
| Tài nguyên thêm | 0 |
| Tài nguyên xóa | 0 |
| Tài nguyên thay đổi | 1 |
| Tài nguyên không đổi | 13 |
| Quan hệ thêm/xóa | 0 |
| Cảnh báo định tuyến | 0 |

Hai trường được phát hiện thay đổi là `name` và `tags.Name`, cùng có giá trị trước và sau tương ứng với tên EC2 đã đổi. So với baseline ban đầu, báo cáo ghi nhận thêm tài nguyên Lambda thay đổi cấu hình bộ nhớ và timeout.

![Kiểm thử tự động phát hiện thay đổi](images/07-automatic-change-detection.webp)

*Hình 7. CloudWatch ghi nhận sự kiện thay đổi EC2 và toàn bộ pipeline thực thi thành công.*

Lần chạy kiểm thử ghi nhận Duration **8.286,31 ms**, Max Memory Used **171 MB**. Hệ thống tự động phát hiện và xử lý đúng thay đổi có chủ đích.

## 6. Rà soát chi phí và dọn dữ liệu thử nghiệm

Rà soát các thư mục dữ liệu trên S3, phân biệt dữ liệu đang phục vụ hệ thống với dữ liệu thử nghiệm từ tuần 3. Sao lưu dữ liệu tại prefix `week3-hoang-test/` trước khi xóa 13 object hiện hành (khoảng 2,1 MiB).

Sau khi xóa, prefix thử nghiệm không còn xuất hiện trong danh sách object hiện hành. Do bucket bật S3 Versioning, kiểm tra riêng cho thấy vẫn còn 19 phiên bản object và 13 delete marker. Dữ liệu baseline, latest, history chính và dữ liệu của thành viên còn lại được giữ nguyên.

![Dọn dữ liệu thử nghiệm trên S3](images/08-s3-test-data-cleanup.webp)

*Hình 8. Kết quả xóa dữ liệu thử nghiệm hiện hành và kiểm tra các phiên bản trên S3.*

Chi phí Learner Lab ghi nhận trong quá trình rà soát khoảng 17/50 USD. Tại thời điểm kiểm thử, hạ tầng chính vẫn được giữ để phục vụ việc kiểm tra hệ thống thực tế; phạm vi dọn dẹp được minh chứng trong báo cáo là dữ liệu thử nghiệm trên S3.

## 7. Tổng kết

Tuần 4 đã cải tiến đầu ra sơ đồ kiến trúc theo hai hình thức PNG tổng quan và HTML tương tác, tối ưu logic mã nguồn và tích hợp lưu trữ cả hai định dạng trên S3. Kết quả 169 bài kiểm thử đạt, kịch bản tổng hợp 201 tài nguyên được xử lý không có cảnh báo định tuyến và kiểm thử thực tế xác nhận luồng AWS Config – EventBridge – Lambda – S3 hoạt động đúng.

**Commit hoàn thiện:** [b6258de – Finalize architecture renderers, optimize pipeline and integrate S3 outputs](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/b6258de)

**Khai báo sử dụng AI:** Em sử dụng ChatGPT và Codex để hỗ trợ đề xuất bố cục sơ đồ, phát triển và tối ưu mã nguồn, xây dựng dữ liệu mô phỏng, gợi ý lệnh kiểm thử và tổng hợp báo cáo. Em trực tiếp lựa chọn thiết kế, thực hiện kiểm thử, triển khai và kiểm tra kết quả trên AWS; các ảnh minh chứng được lấy từ quá trình thực hiện thực tế và kiểm thử mô phỏng đã nêu.
