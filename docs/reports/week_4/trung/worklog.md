# WORKLOG – WEEK 4

**Sinh viên:** Nguyễn Quốc Trung  
**MSSV:** 24110364  
**Đề tài:** Architecture Diagrams as Code  
**Nhánh làm việc:** `week4-trung`

---

## 1. Rà soát và kiểm thử toàn bộ mã nguồn

**Ngày thực hiện:** 23/12/2026

### 1.1. Mục tiêu

- Rà soát cấu trúc mã nguồn và bộ kiểm thử hiện có.
- Đánh giá độ bao phủ mã nguồn bằng pytest-cov.
- Xác định các chức năng chưa được kiểm thử đầy đủ.
- Bổ sung các trường hợp kiểm thử nhằm nâng cao độ tin cậy của hệ thống.

### 1.2. Công việc thực hiện

- Tạo nhánh `week4-trung` kế thừa mã nguồn từ `week3-trung`.
- Kiểm tra cấu trúc thư mục mã nguồn và các file kiểm thử.
- Chạy toàn bộ bộ kiểm thử ban đầu.
- Cài đặt pytest-cov và đo Statement Coverage.
- Rà soát mã nguồn của các module Pipeline, Config và Utils.
- Bổ sung ba file kiểm thử mới mà không thay đổi mã nguồn chức năng hiện có.

| File kiểm thử bổ sung | Số test |
|---|---:|
| `tests/test_pipeline_extended.py` | 11 |
| `tests/test_config.py` | 23 |
| `tests/test_utils.py` | 12 |
| Tổng cộng | 46 |

### 1.3. Nội dung kiểm thử bổ sung

**Pipeline:**

- Thu thập tài nguyên.
- Chuẩn hóa dữ liệu và xây dựng Graph.
- Xử lý trường hợp không có tài nguyên phù hợp.
- Sinh sơ đồ và xử lý trường hợp thiếu file đầu ra.
- Tạo Snapshot.
- Kiểm tra điều kiện khởi tạo Baseline.
- Kiểm tra cấu hình S3 và định dạng ảnh.
- Xử lý lỗi khởi tạo Baseline.
- Kiểm tra chế độ chạy có upload.

**Config:**

- Kiểm tra cấu hình hợp lệ.
- Kiểm tra cấu hình AWS và Output bị thiếu.
- Kiểm tra Region, Tags và Resource Types không hợp lệ.
- Kiểm tra thư mục đầu ra và định dạng sơ đồ.
- Xử lý file YAML không tồn tại hoặc sai cấu trúc.

**Utils:**

- Chuyển đổi dataclass, datetime, date và Path sang JSON.
- Đọc và ghi dữ liệu JSON.
- Tự động tạo thư mục đầu ra.
- Kiểm tra khả năng lưu dữ liệu Unicode.
- Xử lý file JSON không tồn tại, sai định dạng và đối tượng không hỗ trợ chuyển đổi.

### 1.4. Kết quả kiểm thử

| Chỉ tiêu | Trước cải tiến | Sau cải tiến |
|---|---:|---:|
| Số test thành công | 78 | 124 |
| Số test thất bại | 0 | 0 |
| Tổng số câu lệnh | 865 | 865 |
| Câu lệnh chưa được bao phủ | 83 | 32 |
| Coverage toàn dự án | 90% | 96% |
| Coverage Pipeline | 62% | 100% |
| Coverage Config | 75% | 100% |
| Coverage Utils | 72% | 100% |

Kết quả cuối cùng: **124 passed in 2.18s**.

Bổ sung thành công 46 trường hợp kiểm thử và bao phủ thêm 51 câu lệnh. Toàn bộ các test cũ vẫn hoạt động bình thường.

### 1.5. Minh chứng

**Kết quả kiểm thử ban đầu:**

![Initial full test suite](images/1.1-initial-full-test-suite.png)

**Độ bao phủ mã nguồn ban đầu:**

![Initial code coverage](images/1.2-initial-code-coverage.png)

**Kiểm thử Pipeline bổ sung:**

![Extended pipeline tests](images/1.3-extended-pipeline-tests.png)

**Coverage sau khi bổ sung kiểm thử Pipeline:**

![Pipeline coverage](images/1.4-code-coverage-after-pipeline-tests.png)

**Kiểm thử Config:**

![Config validation tests](images/1.5-config-validation-tests.png)

**Kiểm thử Utils:**

![Utils serialization tests](images/1.6-utils-serialization-tests.png)

**Kết quả Coverage cuối cùng:**

![Final code coverage](images/1.7-final-code-coverage.png)

### 1.6. Đánh giá và hạn chế

- Đạt mục tiêu Statement Coverage trên 95%.
- Ba module Pipeline, Config và Utils đạt 100% Statement Coverage.
- Không thay đổi mã nguồn chức năng hiện có.
- Không tác động đến tài nguyên AWS và Baseline thực tế.
- Các kiểm thử sử dụng dữ liệu giả lập và thư mục tạm.
- Statement Coverage không bảo đảm tất cả nhánh điều kiện và tình huống thực tế đã được kiểm thử.
- Cần kiểm thử độ ổn định trên môi trường AWS thực tế ở nhiệm vụ tiếp theo.
- Cần chạy lại toàn bộ bộ kiểm thử sau khi tích hợp mã nguồn của các thành viên vào nhánh chính.

### 1.7. Khai báo sử dụng AI

- **Công cụ:** ChatGPT.
- **Mục đích:** Hỗ trợ phân tích Code Coverage, rà soát mã nguồn, xây dựng các trường hợp kiểm thử và tổng hợp Worklog.
- **Kiểm chứng:** Sinh viên trực tiếp tạo file kiểm thử, thực thi pytest, kiểm tra kết quả và lưu ảnh minh chứng trên máy cá nhân.

**Trạng thái nhiệm vụ: Hoàn thành.**

---

## 2. Kiểm thử độ ổn định của Pipeline tự động

**Ngày thực hiện:** 23/12/2026

### 2.1. Mục tiêu

- Đánh giá khả năng thực thi liên tiếp của Lambda và Pipeline trên môi trường AWS thực tế.
- Kiểm tra tính ổn định của quá trình thu thập tài nguyên, sinh sơ đồ, tạo Snapshot và so sánh kiến trúc.
- Kiểm tra khả năng lưu trữ kết quả trên Amazon S3.
- Đánh giá hiệu năng thông qua CloudWatch Logs.
- Đảm bảo Baseline không bị ghi đè trong quá trình kiểm thử.

### 2.2. Công việc thực hiện

- Kiểm tra trạng thái AWS Config Recorder, EventBridge Rule và Lambda Function.
- Ghi nhận thông tin Baseline trước khi kiểm thử.
- Tạo sự kiện AWS Config giả lập với Event ID `week4-stability-test`.
- Thực thi Lambda 5 lần tuần tự bằng AWS CLI.
- Kiểm tra báo cáo so sánh Snapshot.
- Kiểm tra các file kết quả trong thư mục History trên S3.
- Thu thập thông tin hiệu năng từ CloudWatch Logs.
- Đối chiếu thông tin Baseline trước và sau kiểm thử.

### 2.3. Kết quả thực thi và hiệu năng

| Lần chạy | Duration (ms) | Max Memory Used (MB) | Kết quả |
|---|---:|---:|---|
| Run 1 | 3268.99 | 192 | Success |
| Run 2 | 2961.37 | 195 | Success |
| Run 3 | 3149.27 | 198 | Success |
| Run 4 | 2906.99 | 198 | Success |
| Run 5 | 2902.02 | 198 | Success |

**Tổng hợp:**

- Số lần thực thi thành công: 5/5.
- Tỷ lệ thành công: 100%.
- Thời gian thực thi trung bình: 3,04 giây.
- Thời gian thực thi nhanh nhất: 2,90 giây.
- Thời gian thực thi chậm nhất: 3,27 giây.
- Bộ nhớ Lambda được cấp: 1024 MB.
- Bộ nhớ sử dụng cao nhất: 198 MB (19,34%).
- Không ghi nhận lỗi thực thi hoặc Timeout trong 5 lần kiểm thử.

### 2.4. Kết quả kiểm tra lưu trữ S3

Cả 5 lần thực thi đều tạo thư mục History riêng biệt, mỗi thư mục chứa đầy đủ ba file:

- `architecture.png`
- `snapshot.json`
- `comparison_report.json`

| Chỉ tiêu | Kết quả |
|---|---:|
| Số thư mục History mới | 5 |
| Số file sơ đồ | 5 |
| Số file Snapshot | 5 |
| Số file báo cáo so sánh | 5 |
| Tổng số file | 15/15 |

Các file sơ đồ có cùng kích thước 483.430 bytes. Các file Snapshot có cùng kích thước 19.793 bytes. Kích thước giống nhau không đồng nghĩa với nội dung hoàn toàn giống nhau.

### 2.5. Phát hiện lỗi False Positive

Báo cáo so sánh Snapshot gần nhất ghi nhận:

| Chỉ tiêu | Số lượng |
|---|---:|
| Added | 0 |
| Removed | 0 |
| Modified | 2 |
| Unchanged | 12 |
| Added Relationships | 0 |
| Removed Relationships | 0 |

Hai tài nguyên được ghi nhận thay đổi:

- Private Route Table: `diagram-private-rt`.
- Public Route Table: `diagram-public-rt`.

Qua phân tích chi tiết thuộc tính `properties.Associations`, các phần tử trong danh sách trước và sau có cùng nội dung nhưng khác thứ tự.

Bộ so sánh hiện tại ghi nhận sự khác biệt về thứ tự danh sách thành thay đổi tài nguyên, mặc dù nội dung cấu hình không thay đổi.

Đây là lỗi phát hiện thay đổi giả (False Positive), ảnh hưởng đến độ chính xác của báo cáo so sánh kiến trúc.

**Hướng xử lý:**

- Bổ sung Regression Test để tái hiện lỗi trong nhiệm vụ 3.
- Điều chỉnh cơ chế so sánh các thuộc tính không phụ thuộc thứ tự trong nhiệm vụ 4.
- Kiểm thử lại để đảm bảo hệ thống vẫn phát hiện được những thay đổi cấu hình thực sự.

### 2.6. Kiểm tra tính toàn vẹn của Baseline

| Thuộc tính | Trước kiểm thử | Sau kiểm thử |
|---|---|---|
| ETag | 25234fbce62b69503b126222e14f5f0f | Không đổi |
| LastModified | 2026-12-18T07:02:34+00:00 | Không đổi |
| Size | 19790 bytes | 19790 bytes |
| VersionId | Phiên bản ban đầu | Không đổi |

Kết quả xác nhận phiên bản Baseline hiện tại được giữ nguyên sau 5 lần kiểm thử.

### 2.7. Minh chứng

**Trạng thái AWS Config Recorder:**

![Config recorder status](images/2.1-config-recorder-status.png)

**Trạng thái EventBridge Rule:**

![EventBridge rule status](images/2.2-eventbridge-rule-status.png)

**Trạng thái Lambda Function:**

![Lambda function status](images/2.3-lambda-function-status.png)

**Baseline trước kiểm thử:**

![Baseline before stability test](images/2.4-baseline-before-stability-test.png)

**Lần thực thi đầu tiên:**

![Stability test run 1](images/2.5-stability-test-run-1.png)

**Các lần thực thi liên tiếp:**

![Consecutive stability tests](images/2.6-consecutive-stability-tests.png)

**Kết quả so sánh Snapshot:**

![Snapshot comparison](images/2.7-stability-snapshot-comparison.png)

**Minh chứng lỗi False Positive:**

![False positive route table order](images/2.8-false-positive-route-table-order.png)

**Kết quả lưu trữ S3:**

![S3 history results](images/2.9-stability-s3-history-results.png)

**Kết quả hiệu năng CloudWatch:**

![CloudWatch performance](images/2.10-stability-cloudwatch-performance.png)

**Baseline sau kiểm thử:**

![Baseline after stability test](images/2.11-baseline-after-stability-test.png)

### 2.8. Đánh giá và hạn chế

- Pipeline thực thi thành công trong cả 5 lần kiểm thử tuần tự.
- Thời gian thực thi tương đối ổn định.
- Kết quả được lưu trữ đầy đủ trên S3.
- Baseline được bảo toàn.
- Phát hiện lỗi False Positive liên quan đến thứ tự phần tử trong Route Table Associations.
- Có thể nghiên cứu tối ưu cấu hình bộ nhớ Lambda nhưng cần đánh giá ảnh hưởng đến hiệu năng.
- Chưa kiểm thử khả năng xử lý nhiều sự kiện đồng thời.
- Sự kiện được truyền trực tiếp vào Lambda, chưa kiểm thử lại toàn bộ luồng AWS Config → EventBridge → Lambda.
- Chưa đối chiếu toàn bộ nội dung của cả 5 Snapshot.
- Cần kiểm thử lại sau khi sửa lỗi và tích hợp mã nguồn cuối cùng của nhóm.

### 2.9. Khai báo sử dụng AI

- **Công cụ:** ChatGPT.
- **Mục đích:** Hỗ trợ xây dựng kịch bản kiểm thử độ ổn định, cung cấp lệnh AWS CLI, phân tích báo cáo Snapshot, đánh giá hiệu năng và tổng hợp Worklog.
- **Kiểm chứng:** Sinh viên trực tiếp thực hiện kiểm thử trên AWS Learner Lab, kiểm tra kết quả S3, CloudWatch Logs và lưu ảnh minh chứng.

**Trạng thái nhiệm vụ: Hoàn thành kiểm thử độ ổn định; lỗi phát hiện được chuyển sang nhiệm vụ 3 và 4 để xử lý.**