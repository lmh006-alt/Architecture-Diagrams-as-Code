# BÁO CÁO TIẾN ĐỘ TUẦN 4

Môn học: Cloud Computing  
Đề tài: Architecture Diagrams as Code – Auto-Generating Diagrams from Running AWS Resources  
GVHD: Huỳnh Xuân Phụng

Thành viên 1: Lê Minh Hoàng – MSSV: 24110216  
Thành viên 2: Nguyễn Quốc Trung – MSSV: 24110364

# I. Nội dung công việc

## 1. Rà soát và kiểm thử tổng thể

Các kết quả kiểm thử và sửa lỗi Trung thực hiện sớm ngày 23/12 được nhắc lại để thể hiện quá trình phát triển; phần đã báo cáo tuần 3 không được tính là kết quả mới độc lập.

Trung rà soát mã nguồn, bổ sung 46 bài kiểm thử cho Pipeline, Config và Utils. Số bài kiểm thử tăng từ 78 lên 124; Statement Coverage toàn dự án tăng từ 90% lên 96%, ba module trên đạt 100% tại lần đo này.

![Độ bao phủ kiểm thử](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/1.7-final-code-coverage.png)

*Hình 1. Kết quả đo độ bao phủ kiểm thử của Trung.*

Hoàng kiểm thử hồi quy sau khi cải tiến và tích hợp các chức năng trực quan hóa. Bộ kiểm thử tăng từ 166 lên 169, đạt 169/169 trong 6,67 giây. Đây là lần kiểm thử khác với lần đo Coverage của Trung.

![Kiểm thử tổng thể](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/01-regression-tests.webp)

*Hình 2. Kết quả kiểm thử phiên bản cải tiến.*

## 2. Kiểm thử độ ổn định, ngoại lệ và sửa lỗi

Trung thực hiện năm lần gọi Lambda tuần tự bằng sự kiện giả lập trên AWS. Cả năm lần thành công, thời gian trung bình 3,04 giây, bộ nhớ sử dụng tối đa 198 MB. Kết quả được lưu trên S3 và Baseline không thay đổi.

![Kiểm thử độ ổn định](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/2.6-consecutive-stability-tests.png)

*Hình 3. Kiểm thử Lambda liên tiếp.*

Qua kiểm thử ngoại lệ Comparator, Lambda Handler, S3 Storage và Pipeline, Trung phát hiện và khắc phục ba lỗi: sai khác giả do thứ tự Route Table Associations, sự kiện có detail = null và configurationItem = null. Sau khi sửa lỗi, 158/158 bài kiểm thử đạt. Kiểm thử trên AWS xác nhận Lambda bỏ qua sự kiện không hợp lệ và không ghi nhận sai khác khi hạ tầng không thay đổi.

![Kiểm thử sau sửa lỗi](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/4.3-full-test-suite-after-fix.png)

*Hình 4. Kết quả kiểm thử sau khi sửa lỗi.*

## 3. Cải tiến sơ đồ và đánh giá khả năng mở rộng

Hoàng cải tiến PNG thành ba khu vực Region Overview, VPC Detail và AZ/Subnet Detail; tổng hợp tài nguyên theo loại và số lượng, thống kê các quan hệ riêng để giảm chồng chéo.

![PNG tổng quan](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/02-architecture-overview.webp)

*Hình 5. Sơ đồ PNG từ hạ tầng AWS thực tế.*

Bổ sung HTML tương tác theo phân cấp Region → VPC → Availability Zone → Subnet, hỗ trợ tìm kiếm, lọc quan hệ, xem thông tin tài nguyên, gom nhóm và định tuyến tránh vật cản.

![HTML tương tác](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/03-interactive-architecture.webp)

*Hình 6. Sơ đồ HTML tại phạm vi VPC.*

Kiểm thử kiến trúc mô phỏng quy mô lớn cho kết quả:

| Chỉ tiêu | AWS thực tế | Stress Test 9 |
|---|---:|---:|
| Tài nguyên | 14 | 201 |
| Quan hệ | 24 | 2.436 |
| VPC | 1 | 10 |
| Subnet | 4 | 26 |
| Phạm vi HTML | 8 | 43 |
| Cảnh báo định tuyến | 0 | 0 |

![Stress Test 9](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/04-stress-test-9.webp)

*Hình 7. Sơ đồ tổng quan của kiến trúc mô phỏng quy mô lớn.*

## 4. Tối ưu mã nguồn và triển khai AWS

Hoàng giảm logic trùng lặp trong xử lý dữ liệu, quản lý biểu tượng và ghi JSON; tích hợp PNG và HTML từ cùng một đồ thị kiến trúc. Đối chiếu đầu ra trước và sau refactor trên cùng dữ liệu xác nhận kết quả hiển thị được giữ nguyên.

Phiên bản mới được đóng gói và triển khai thành công lên Lambda tại us-east-1, Python 3.12, bộ nhớ 1024 MB, timeout 120 giây. S3 lưu đầy đủ architecture.png, architecture.html, snapshot.json và comparison_report.json tại Latest và History; Baseline được bảo toàn.


![Triển khai Lambda thành công trên AWS CloudShell.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/05-lambda-deployment.webp)

*Hình 8. Triển khai Lambda thành công trên AWS CloudShell..*

![Kết quả S3](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/06-s3-output-verification.webp)

*Hình 9. Kiểm tra kết quả lưu trữ và Baseline.*

## 5. Kiểm thử tự động phát hiện thay đổi

Hoàng đổi tên EC2 từ `diagram-ec2-1` thành `diagram-ec2-1-demo` mà không gọi Lambda thủ công. AWS Config và EventBridge kích hoạt Pipeline tự động, sinh lại sơ đồ và báo cáo so sánh trên S3.

| Chỉ tiêu | Kết quả |
|---|---:|
| Tài nguyên thay đổi so với Previous | 1 |
| Tài nguyên không đổi | 13 |
| Tài nguyên và quan hệ thêm/xóa | 0 |
| Duration | 8.286,31 ms |
| Max Memory Used | 171 MB |

Comparator xác định đúng hai thuộc tính `name` và `tags.Name`. So với Baseline cũ, báo cáo còn ghi nhận thay đổi thực tế của Lambda về bộ nhớ và timeout.

![CloudWatch tự động](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/07-automatic-change-detection.webp)

*Hình 10. Lambda tự động thực thi sau khi EC2 thay đổi.*

Trước đó, ngày 25/12, Trung triển khai phiên bản tại commit `c151015` bằng script build và deploy, kiểm tra SHA-256 gói ZIP và trạng thái Lambda. Khi đổi tên EC2 thành `diagram-ec2-1-week4-demo`, hệ thống tự động thu thập 14 tài nguyên, 24 quan hệ; Previous ghi nhận 1 thay đổi, 13 không đổi; Baseline ghi nhận 4 thay đổi, 10 không đổi. Duration đạt 3.357,93 ms, bộ nhớ tối đa 195 MB. Trung xác minh hai thuộc tính name và tags.Name, khôi phục tên EC2 ban đầu và kiểm tra Baseline không đổi. Sau khôi phục, hai lượt Lambda gần đồng thời đều thành công; Previous ghi nhận 3 tài nguyên thay đổi, nguyên nhân thay đổi TargetGroups và các lượt gọi gần đồng thời chưa được xác định. Cơ chế rollback chưa được kiểm thử bằng lỗi triển khai có chủ đích.

![Kiểm thử tự động trên AWS ngày 25/12.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/7.10-e2e-automatic-lambda-execution.png)

*Hình 11. Kiểm thử tự động trên AWS ngày 25/12..*

![Đối chiếu thuộc tính thay đổi của EC2.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/7.12-e2e-detailed-property-changes.png)

*Hình 12. Đối chiếu thuộc tính thay đổi của EC2..*

## 6. Rà soát chi phí và dọn dữ liệu thử nghiệm

Ngày 25/12, Trung ghi nhận chi phí tích lũy 9,40/50 USD, còn 40,60 USD. Đây là cùng môi trường Learner Lab dùng chung, không cộng với số liệu ngày 01/01.

![Ngân sách Learner Lab ngày 25/12.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/7.19-aws-budget-review.png)

*Hình 13. Ngân sách Learner Lab ngày 25/12..*

Nhóm sử dụng dữ liệu mô phỏng để kiểm thử quy mô lớn mà không tạo thêm hạ tầng AWS. Hoàng rà soát EC2, RDS, ALB và ngân sách Learner Lab; chi phí ghi nhận sơ bộ khoảng 17/50 USD.

Sao lưu và xóa 13 đối tượng hiện hành thuộc prefix week3-hoang-test/ trên S3, dung lượng khoảng 2,1 MiB. Do Versioning được bật, 19 phiên bản cũ và 13 delete marker vẫn tồn tại. Hạ tầng chính được giữ tại thời điểm kiểm thử để phục vụ trình diễn; số liệu trên chưa phải chi phí cuối cùng sau tháo hạ tầng.

![Dọn dữ liệu thử nghiệm](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-hoang/docs/reports/week_4/hoang/images/08-s3-test-data-cleanup.webp)

*Hình 14. Kết quả dọn dữ liệu thử nghiệm S3.*

## 7. Hoàn thiện tài liệu, tích hợp và chuẩn bị demo

Ngày 24/12, Trung chuẩn hóa môi trường Python 3.12, bổ sung dependency kiểm thử, hoàn thiện README và hướng dẫn triển khai AWS (cài đặt, cấu hình dịch vụ, đóng gói, cập nhật Lambda, rollback, bảo mật và chi phí). Bộ kiểm thử tại thời điểm này đạt 158/158, Statement Coverage 97%.

![Tài liệu hướng dẫn triển khai AWS.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/5.3-aws-deployment-guide-preview.png)

*Hình 15. Tài liệu hướng dẫn triển khai AWS..*

Ngày 25/12, Trung tích hợp mã nguồn từ main, xử lý xung đột README và kiểm thử lại đạt 166/166, Coverage 97% trên phạm vi mã nguồn tại thời điểm đó. Trung hoàn thiện báo cáo kỹ thuật và hướng dẫn demo, bao gồm kịch bản thay đổi EC2, kiểm tra sơ đồ, snapshot, báo cáo so sánh và khôi phục tài nguyên.

![Kết quả kiểm thử tích hợp của Trung.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/6.1-integrated-code-test-results.png)

*Hình 16. Kết quả kiểm thử tích hợp của Trung..*

![Tài liệu hướng dẫn demo.](https://raw.githubusercontent.com/lmh006-alt/Architecture-Diagrams-as-Code/week4-trung/docs/reports/week_4/trung/images/7.18-demo-guide-preview.png)

*Hình 17. Tài liệu hướng dẫn demo..*

Ngày 01/01, Hoàng tích hợp đóng góp hai thành viên tại commit `0514fcf`, đồng bộ README, hướng dẫn triển khai và hướng dẫn demo với chức năng PNG/HTML mới. Kết quả kiểm thử local của phiên bản tích hợp: 169/169 đạt, không lỗi, không cảnh báo; Statement Coverage 65% (2.147 câu lệnh, 750 chưa được bao phủ). Mức 65% không so sánh trực tiếp với 97% trước đó do phạm vi mã nguồn đã mở rộng. Phiên bản tích hợp cuối chưa được xác minh triển khai lại trên AWS; các minh chứng AWS ở trên thuộc những phiên bản đã triển khai trước đó.

### Liên kết mã nguồn và tài liệu

- [Repository GitHub](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code)
- [Worklog Hoàng](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week4-hoang/docs/reports/week_4/hoang/worklog.md)
- [Worklog Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week4-trung/docs/reports/week_4/trung/worklog.md)
- [Commit b6258de – Tích hợp và tối ưu hệ thống](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/b6258de)
- [Commit tích hợp cuối 0514fcf](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commit/0514fcf)
- [README](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/0514fcf/README.md)
- [Hướng dẫn triển khai AWS](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/0514fcf/docs/guides/aws-deployment.md)
- [Báo cáo kỹ thuật Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/week4-trung/docs/reports/week_4/trung/technical-summary.md)
- [Hướng dẫn demo](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/blob/0514fcf/docs/reports/week_4/trung/demo-guide.md)
- [Lịch sử commit Hoàng](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week4-hoang/) và [Trung](https://github.com/lmh006-alt/Architecture-Diagrams-as-Code/commits/week4-trung/)

# II. Bảng phân công và nhật ký công việc

| Ngày | Thành viên | Công việc | Thời lượng ước tính |
|---|---|---|---:|
| 23/12 | Trung | Rà soát mã nguồn, bổ sung kiểm thử và đo Coverage | 2 giờ |
| 23/12 | Trung | Kiểm thử độ ổn định Lambda và S3 | 1,5 giờ |
| 23/12 | Trung | Kiểm thử ngoại lệ và xác định lỗi | 1,5 giờ |
| 23/12 | Trung | Sửa lỗi, kiểm thử hồi quy và triển khai | 2 giờ |
| 24/12 | Trung | Hoàn thiện README và hướng dẫn triển khai AWS | 2 giờ |
| 25/12 | Trung | Tích hợp mã nguồn, tổng hợp kết quả kỹ thuật | 1 giờ |
| 25/12 | Trung | Kiểm thử End-to-End và xây dựng hướng dẫn demo | 2 giờ |
| | **Tổng Trung** | | **12 giờ** |
| 31/12 | Hoàng | Rà soát và kiểm thử tổng thể | 1 giờ |
| 31/12 | Hoàng | Cải tiến sơ đồ PNG | 1 giờ |
| 31/12 | Hoàng | Xây dựng HTML tương tác và bố cục phân cấp | 3 giờ |
| 31/12 | Hoàng | Kiểm thử kiến trúc quy mô lớn | 1,5 giờ |
| 01/01 | Hoàng | Tối ưu mã nguồn và kiểm thử hồi quy | 1,5 giờ |
| 01/01 | Hoàng | Triển khai AWS và kiểm thử thay đổi tự động | 1,5 giờ |
| 01/01 | Hoàng | Rà soát chi phí và dọn dữ liệu thử nghiệm | 0,5 giờ |
| 01/01 | Hoàng | Tích hợp mã nguồn, đồng bộ tài liệu và tổng hợp báo cáo | 2 giờ |
| | **Tổng Hoàng** | | **12 giờ** |
| | **Tổng nhóm** | | **24 giờ** |

Thời lượng trên là ước tính cho các nhiệm vụ thuộc kế hoạch tuần 4, bao gồm phần thực hiện sớm ngày 23/12. Cần đối chiếu nhật ký tuần 3 để loại trừ giờ đã tính trước đó khi xác nhận tổng giờ riêng của tuần 4.

# III. Khai báo sử dụng AI

## 1. Lê Minh Hoàng – 24110216

| Nhiệm vụ | Công cụ AI | Nội dung hỗ trợ | Kiểm chứng của sinh viên |
|---|---|---|---|
| Rà soát và kiểm thử hệ thống | ChatGPT | Phân tích mã nguồn, hướng dẫn kiểm thử và xử lý lỗi môi trường | Trực tiếp chạy pytest và kiểm tra kết quả |
| Cải tiến sơ đồ PNG | ChatGPT, Codex | Đề xuất bố cục, gom nhóm tài nguyên và chỉnh sửa mã nguồn | Xác định yêu cầu thiết kế, lựa chọn bố cục và kiểm tra sơ đồ |
| Xây dựng HTML tương tác | ChatGPT, Codex | Hỗ trợ xây dựng cấu trúc phân cấp, bố trí tài nguyên, định tuyến và chức năng tương tác | Kiểm tra từng chức năng, đánh giá kết quả hiển thị và điều chỉnh yêu cầu |
| Kiểm thử kiến trúc quy mô lớn | ChatGPT, Codex | Xây dựng dữ liệu mô phỏng và các kịch bản kiểm thử | Thực thi kiểm thử, kiểm tra sơ đồ và đối chiếu số liệu |
| Tối ưu mã nguồn | Codex | Tái cấu trúc mã nguồn, giảm trùng lặp, tích hợp Pipeline và bổ sung kiểm thử | Đối chiếu kết quả trước và sau tối ưu, chạy lại bộ kiểm thử |
| Triển khai trên AWS | ChatGPT | Hướng dẫn đóng gói, triển khai Lambda và kiểm tra dữ liệu trên S3 | Trực tiếp thực hiện trên AWS CloudShell và xác nhận kết quả |
| Kiểm thử End-to-End | ChatGPT | Hướng dẫn kiểm thử thay đổi tài nguyên và phân tích Comparison Report | Trực tiếp thay đổi EC2, kiểm tra CloudWatch và S3 |
| Rà soát chi phí và dọn dữ liệu | ChatGPT | Hướng dẫn kiểm tra tài nguyên, sao lưu và xóa dữ liệu thử nghiệm | Kiểm tra phạm vi dữ liệu và trực tiếp thực hiện thao tác trên AWS |
| Tích hợp cuối và đồng bộ tài liệu | ChatGPT, Codex | Hỗ trợ xử lý xung đột, cập nhật tài liệu và kiểm thử tích hợp | Kiểm tra kết quả tích hợp và lịch sử Git |
| Tổng hợp báo cáo | ChatGPT | Tổng hợp nội dung, lựa chọn và sắp xếp minh chứng | Rà soát nội dung, đối chiếu kết quả thực tế và chỉnh sửa báo cáo |

## 2. Nguyễn Quốc Trung – 24110364

| Nhiệm vụ | Công cụ AI | Nội dung hỗ trợ | Kiểm chứng của sinh viên |
|---|---|---|---|
| Rà soát và kiểm thử toàn bộ mã nguồn | ChatGPT | Phân tích Code Coverage, rà soát mã nguồn, xây dựng các trường hợp kiểm thử và tổng hợp worklog | Trực tiếp tạo file kiểm thử, thực thi pytest, kiểm tra kết quả và lưu ảnh minh chứng |
| Kiểm thử độ ổn định của Pipeline | ChatGPT | Xây dựng kịch bản kiểm thử, cung cấp lệnh AWS CLI, phân tích snapshot và đánh giá hiệu năng | Trực tiếp kiểm thử trên AWS Learner Lab, kiểm tra S3, CloudWatch Logs và lưu minh chứng |
| Kiểm thử ngoại lệ và xử lý lỗi | ChatGPT | Rà soát mã nguồn, đề xuất trường hợp ngoại lệ, xây dựng Regression Test và phân tích nguyên nhân lỗi | Trực tiếp thực hiện kiểm thử, xác nhận kết quả và lưu ảnh minh chứng |
| Sửa lỗi, tối ưu và hoàn thiện mã nguồn | ChatGPT | Phân tích nguyên nhân lỗi, đề xuất giải pháp sửa mã nguồn, xây dựng test case, hướng dẫn triển khai Lambda và tổng hợp worklog | Trực tiếp chỉnh sửa mã nguồn, chạy kiểm thử, triển khai trên AWS và thu thập minh chứng |

| Hoàn thiện README và hướng dẫn triển khai | ChatGPT | Rà soát cấu trúc, chuẩn hóa môi trường và soạn tài liệu | Trực tiếp chỉnh sửa, cài thư viện, kiểm thử và kiểm tra tài liệu |
| Tích hợp mã nguồn và báo cáo kỹ thuật | ChatGPT | Phân tích Git, xử lý xung đột README và tổng hợp số liệu | Trực tiếp thao tác Git, chạy kiểm thử và thu thập minh chứng |
| Chuẩn bị và kiểm thử demo | ChatGPT | Xây dựng kịch bản, hướng dẫn AWS CLI, phân tích log và snapshot | Trực tiếp triển khai, kiểm tra AWS và đối chiếu minh chứng |

Nhóm sử dụng AI với vai trò hỗ trợ phân tích, phát triển mã nguồn, kiểm thử, triển khai và trình bày tài liệu. Các thành viên chịu trách nhiệm lựa chọn giải pháp, kiểm chứng kết quả và xác nhận tính chính xác của nội dung báo cáo.

# IV. Kết luận

Trong tuần 4, nhóm đã hoàn thiện các chức năng chính, cải tiến khả năng trực quan hóa kiến trúc, kiểm thử độ ổn định, khắc phục lỗi và tối ưu mã nguồn. Hệ thống hỗ trợ sơ đồ PNG tổng quan và HTML tương tác theo cấu trúc phân cấp, xử lý thành công kiến trúc mô phỏng gồm 201 tài nguyên và 2.436 quan hệ.

Phiên bản mã nguồn tích hợp cuối đạt 169/169 bài kiểm thử. Kết quả triển khai và kiểm thử thực tế trên AWS xác nhận quy trình AWS Config – EventBridge – Lambda – S3 hoạt động tự động, phát hiện và xác định chính xác các thuộc tính tài nguyên thay đổi.

Nhóm cũng đã hoàn thiện tài liệu kỹ thuật, hướng dẫn triển khai, hướng dẫn demo, rà soát chi phí và dọn một phần dữ liệu thử nghiệm. Hạ tầng chính được duy trì để phục vụ trình diễn trước khi tiến hành tháo tài nguyên và tổng kết chi phí cuối kỳ.