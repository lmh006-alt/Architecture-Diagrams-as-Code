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
| `tests/pipeline/test_pipeline_extended.py` | 11 |
| `tests/core/test_config.py` | 23 |
| `tests/core/test_utils.py` | 12 |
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

## Nhiệm vụ 3 – Kiểm thử các trường hợp ngoại lệ và xử lý lỗi

**Ngày thực hiện:** 23/12/2026.

### 1. Mục tiêu

- Kiểm tra khả năng xử lý các trường hợp ngoại lệ của hệ thống.
- Tái hiện lỗi False Positive phát hiện trong quá trình kiểm thử độ ổn định ở nhiệm vụ 2.
- Kiểm tra khả năng xử lý sự kiện không hợp lệ của Lambda.
- Kiểm tra cơ chế bảo vệ Baseline và xử lý lỗi S3.
- Đảm bảo Pipeline dừng thực thi khi một giai đoạn xảy ra lỗi.

### 2. Nội dung thực hiện

#### 2.1. Kiểm thử Comparator

Bổ sung file `tests/tracking/test_comparator_regression.py` gồm 7 test nhằm kiểm tra việc thay đổi thứ tự Associations, thêm, xóa và thay đổi cấu hình Route Table.

Kết quả: 6 passed, 1 failed.

Phát hiện Comparator báo thay đổi tài nguyên khi thứ tự phần tử trong danh sách Associations thay đổi mặc dù nội dung cấu hình không thay đổi.

![Kiểm thử Comparator trước khi sửa lỗi](images/3.1-comparator-regression-before-fix.png)

#### 2.2. Kiểm thử Lambda

Bổ sung file `tests/lambda/test_lambda_exceptions.py` gồm 10 test, tập trung vào sự kiện thiếu dữ liệu, lỗi truy cập S3, lỗi cấu hình và môi trường Graphviz.

Kết quả: 8 passed, 2 failed.

Phát hiện Lambda phát sinh AttributeError khi trường `detail` hoặc `configurationItem` có giá trị None.

![Kiểm thử ngoại lệ Lambda](images/3.2-lambda-exception-tests-before-fix.png)

#### 2.3. Kiểm thử S3 Storage

Bổ sung file `tests/storage/test_storage_exceptions.py` gồm 9 test để kiểm tra lỗi quyền truy cập, dữ liệu JSON không hợp lệ, lỗi mã hóa, Versioning bị tạm ngưng và lỗi trong quá trình upload.

Kết quả: 9 passed, 0 failed.

Hệ thống truyền lỗi phù hợp và không tiếp tục cập nhật Snapshot Latest khi các thao tác lưu trữ trước đó thất bại.

![Kiểm thử ngoại lệ S3 Storage](images/3.3-storage-exception-tests.png)

#### 2.4. Kiểm thử Pipeline

Bổ sung file `tests/pipeline/test_pipeline_exceptions.py` gồm 8 test để kiểm tra lỗi tại từng giai đoạn thực thi, trạng thái Versioning và cơ chế bảo vệ Baseline.

Kết quả: 8 passed, 0 failed.

Pipeline dừng thực thi khi một giai đoạn xảy ra lỗi, không tiếp tục thực hiện các giai đoạn phía sau và không tự ý khởi tạo Baseline.

![Kiểm thử ngoại lệ Pipeline](images/3.4-pipeline-exception-tests.png)

### 3. Tổng hợp kết quả

| Nhóm kiểm thử | Tổng số test | Passed | Failed |
|---|---:|---:|---:|
| Comparator Regression | 7 | 6 | 1 |
| Lambda Exceptions | 10 | 8 | 2 |
| S3 Storage Exceptions | 9 | 9 | 0 |
| Pipeline Exceptions | 8 | 8 | 0 |
| Tổng cộng | 34 | 31 | 3 |

Sau khi bổ sung 34 test mới, tổng số test của dự án tăng từ 124 lên 158.

Kết quả kiểm thử toàn bộ dự án:

- Tổng số test: 158.
- Thành công: 155.
- Thất bại: 3.
- Tỷ lệ thành công: 98,10%.

![Kết quả kiểm thử toàn bộ dự án trước khi sửa lỗi](images/3.5-full-test-suite-before-fix.png)

### 4. Các lỗi cần khắc phục

| Mã lỗi | Thành phần | Mô tả |
|---|---|---|
| BUG-01 | Comparator | Phát hiện thay đổi giả khi đảo thứ tự Route Table Associations. |
| BUG-02 | Lambda | Phát sinh AttributeError khi detail có giá trị None. |
| BUG-03 | Lambda | Phát sinh AttributeError khi configurationItem có giá trị None. |

Các lỗi trên sẽ được xử lý trong nhiệm vụ 4.

### 5. Hạn chế

- Các trường hợp ngoại lệ AWS được mô phỏng bằng Mock, chưa thực hiện gây lỗi trực tiếp trên môi trường AWS.
- Quá trình lưu nhiều file lên S3 chưa đảm bảo tính nguyên tử. Một số file có thể được lưu thành công trước khi thao tác tiếp theo thất bại.
- Chưa kiểm thử các trường hợp Lambda thực thi đồng thời.
- Chưa commit bộ kiểm thử mới do còn 3 test thất bại cần được xử lý.

### 6. Kết luận

Hoàn thành kiểm thử các trường hợp ngoại lệ và xác định được ba lỗi cần khắc phục. Các kết quả kiểm thử là cơ sở để sửa lỗi, tối ưu và hoàn thiện mã nguồn trong nhiệm vụ tiếp theo.

### 7. Khai báo sử dụng AI

Sử dụng ChatGPT để hỗ trợ rà soát mã nguồn, đề xuất các trường hợp ngoại lệ, xây dựng Regression Test, phân tích nguyên nhân lỗi và tổng hợp tài liệu kỹ thuật. Sinh viên trực tiếp thực hiện kiểm thử, xác nhận kết quả và lưu ảnh minh chứng.

## Nhiệm vụ 4: Sửa lỗi, tối ưu và hoàn thiện mã nguồn

**Ngày thực hiện:** 23/12/2026

### 4.1. Mục tiêu

- Khắc phục ba lỗi phát hiện trong quá trình kiểm thử nhiệm vụ 2 và nhiệm vụ 3.
- Đảm bảo các thay đổi không ảnh hưởng đến chức năng hiện có.
- Triển khai phiên bản Lambda đã sửa lỗi và kiểm thử trên môi trường AWS.
- Bảo toàn Baseline và khả năng khôi phục phiên bản triển khai trước đó.

### 4.2. Nội dung sửa lỗi

| Mã lỗi | Nguyên nhân | Giải pháp |
|---|---|---|
| BUG-01 | Thứ tự phần tử trong danh sách Associations của Route Table thay đổi, gây phát hiện sai thay đổi hạ tầng. | Chuẩn hóa thứ tự Associations trước khi so sánh thuộc tính. |
| BUG-02 | Lambda không xử lý trường hợp detail có giá trị null. | Kiểm tra kiểu dữ liệu của detail và bỏ qua sự kiện không hợp lệ. |
| BUG-03 | Lambda không xử lý trường hợp configurationItem có giá trị null. | Kiểm tra kiểu dữ liệu của configurationItem và bỏ qua sự kiện không hợp lệ. |

Các file mã nguồn được chỉnh sửa:

- `src/aws_diagram/comparator.py`
- `lambda_function.py`

Việc chuẩn hóa chỉ áp dụng cho danh sách Associations của Route Table, không thay đổi thứ tự các danh sách khác hoặc dữ liệu snapshot gốc.

### 4.3. Kiểm thử mã nguồn sau khi sửa lỗi

| Nội dung kiểm thử | Kết quả |
|---|---|
| Comparator | 13/13 passed |
| Lambda handler | 20/20 passed |
| Toàn bộ bộ kiểm thử trước khi sửa | 155 passed, 3 failed |
| Toàn bộ bộ kiểm thử sau khi sửa | 158 passed, 0 failed |

![Kiểm thử Comparator sau khi sửa lỗi](images/4.1-comparator-regression-after-fix.png)

![Kiểm thử Lambda sau khi sửa lỗi](images/4.2-lambda-exception-tests-after-fix.png)

![Kết quả toàn bộ bộ kiểm thử](images/4.3-full-test-suite-after-fix.png)

### 4.4. Chuẩn bị và triển khai Lambda

Kiểm tra mã SHA-256 của Lambda đang hoạt động và đối chiếu với gói triển khai tuần 3.

![Phiên bản Lambda trước khi cập nhật](images/4.4-lambda-version-before-update.png)

Tạo gói triển khai `architecture-lambda-week4.zip` từ gói tuần 3, chỉ thay thế hai file mã nguồn đã sửa lỗi. Giữ nguyên các thư viện phụ thuộc, Graphviz và cấu hình font chữ.

Kiểm tra tính toàn vẹn của gói ZIP và đối chiếu nội dung hai file mã nguồn.

![Kiểm tra gói triển khai](images/4.5-lambda-deployment-package-validation.png)

Upload gói triển khai mới lên S3 tại:

`deployment/architecture-lambda-week4.zip`

![Gói triển khai trên S3](images/4.6-week4-deployment-package-s3.png)

Sau khi thống nhất với thành viên Lê Minh Hoàng, tiến hành cập nhật Lambda `diagram-test-lambda`. Sử dụng RevisionId để tránh ghi đè phiên bản nếu cấu hình Lambda bị thay đổi trong quá trình triển khai.

Kết quả triển khai:

- State: Active.
- LastUpdateStatus: Successful.
- Runtime: Python 3.12.
- Gói triển khai tuần 3 được giữ lại để rollback khi cần thiết.

![Kết quả triển khai Lambda](images/4.7-lambda-week4-deployment-success.png)

Xác minh mã SHA-256 của gói triển khai mới trùng khớp với phiên bản Lambda đang hoạt động.

![Xác minh phiên bản Lambda mới](images/4.8-lambda-week4-code-hash-verification.png)

### 4.5. Kiểm thử trên môi trường AWS

Thực hiện kiểm thử trực tiếp Lambda bằng hai sự kiện giả lập không hợp lệ.

| Trường hợp | Kết quả |
|---|---|
| detail = null | skipped |
| configurationItem = null | skipped |

Lambda bỏ qua sự kiện không hợp lệ thay vì phát sinh lỗi.

![Kiểm thử sự kiện không hợp lệ](images/4.9-lambda-invalid-event-tests.png)

Tiếp tục thực hiện hai lần gọi Lambda liên tiếp bằng sự kiện hợp lệ, không chủ động thay đổi hạ tầng. Cả hai lần đều thực thi thành công.

![Kiểm thử pipeline sau khi sửa lỗi](images/4.10-pipeline-regression-after-fix.png)

Kiểm tra báo cáo so sánh snapshot mới nhất trên S3.

| Chỉ số | Kết quả |
|---|---:|
| Added | 0 |
| Removed | 0 |
| Modified | 0 |
| Unchanged | 14 |
| Added relationships | 0 |
| Removed relationships | 0 |

![Kết quả so sánh snapshot sau khi sửa lỗi](images/4.11-snapshot-comparison-after-fix.png)

Kết quả cho thấy không còn phát hiện thay đổi giả trong lần kiểm thử này.

### 4.6. Kiểm tra tính toàn vẹn của Baseline

Sau khi triển khai và kiểm thử Lambda, kiểm tra thông tin Baseline trên S3.

| Thuộc tính | Giá trị |
|---|---|
| ETag | 25234fbce62b69503b126222e14f5f0f |
| LastModified | 2026-12-18T07:02:34+00:00 |
| Size | 19790 bytes |
| VersionId | xiRkpiO1hi9H3IWLm5dHUo..gP1BE1he |

ETag, thời gian chỉnh sửa và kích thước khớp với thông tin Baseline trước khi triển khai.

![Kiểm tra Baseline sau khi triển khai](images/4.12-baseline-after-week4-deployment.png)

### 4.7. Đánh giá kết quả và giới hạn

- Khắc phục thành công ba lỗi được phát hiện trong quá trình kiểm thử.
- Toàn bộ 158 test case đều vượt qua kiểm thử.
- Lambda phiên bản mới được triển khai và kiểm thử thành công trên AWS.
- Báo cáo so sánh không ghi nhận thay đổi tài nguyên hoặc quan hệ trong lần kiểm thử cuối.
- Không thực hiện khởi tạo lại Baseline.
- Kiểm thử hồi quy bằng unit test xác nhận việc đảo thứ tự Associations không gây phát hiện thay đổi giả. Tuy nhiên, chưa xác nhận AWS thực sự đảo thứ tự Associations trong hai lần chạy thực tế sau khi sửa lỗi.
- Kiểm thử trên AWS sử dụng phương thức gọi Lambda trực tiếp bằng sự kiện giả lập, chưa kiểm thử lại toàn bộ luồng AWS Config → EventBridge → Lambda.
- Chưa kiểm thử các trường hợp thực thi đồng thời.
- Cần kiểm thử lại toàn bộ mã nguồn sau khi tích hợp các thay đổi của thành viên còn lại.

### 4.8. Khai báo sử dụng AI

Sử dụng ChatGPT để hỗ trợ phân tích nguyên nhân lỗi, đề xuất giải pháp sửa mã nguồn, xây dựng test case, hướng dẫn đóng gói và triển khai Lambda, đối chiếu kết quả kiểm thử và soạn thảo worklog.

Sinh viên trực tiếp thực hiện chỉnh sửa mã nguồn, chạy kiểm thử, triển khai trên AWS, kiểm tra kết quả và thu thập ảnh minh chứng.

## Nhiệm vụ 5: Hoàn thiện README và tài liệu hướng dẫn triển khai

**Ngày thực hiện:** 24/12/2026

### 5.1. Mục tiêu

- Cập nhật README phù hợp với các chức năng đã triển khai.
- Chuẩn hóa yêu cầu môi trường phát triển và kiểm thử.
- Hoàn thiện tài liệu hướng dẫn cài đặt, sử dụng và triển khai hệ thống trên AWS.
- Hỗ trợ quá trình bàn giao, bảo trì và chuẩn bị demo cuối kỳ.

### 5.2. Rà soát tài liệu hiện tại

Tiến hành rà soát cấu trúc thư mục, mã nguồn, các file cấu hình, script cài đặt và tài liệu triển khai từ các tuần trước.

README ban đầu chủ yếu mô tả chức năng của tuần 1, chưa cập nhật đầy đủ các chức năng quản lý snapshot, so sánh kiến trúc, lưu trữ S3 và tự động thực thi pipeline trên AWS.

Ngoài ra, yêu cầu phiên bản Python trong pyproject.toml chưa thống nhất với script setup.sh và môi trường AWS Lambda.

### 5.3. Chuẩn hóa môi trường phát triển

Thực hiện các thay đổi:

- Cập nhật yêu cầu Python trong pyproject.toml từ 3.9 trở lên thành 3.12 trở lên.
- Tạo file requirements-dev.txt để quản lý dependency phục vụ phát triển và đo độ bao phủ mã nguồn.
- Bổ sung pytest-cov vào môi trường phát triển.
- Giữ nguyên logic xử lý của hệ thống và các thư viện triển khai Lambda.

Sau khi cập nhật, thực hiện cài đặt package và chạy lại toàn bộ bộ kiểm thử.

| Chỉ số | Kết quả |
|---|---:|
| Tổng số test case | 158 |
| Passed | 158 |
| Failed | 0 |
| Thời gian kiểm thử | 3,36 giây |
| Tổng số câu lệnh được đo | 887 |
| Số câu lệnh chưa được bao phủ | 27 |
| Statement coverage | 97% |

![Kiểm tra môi trường phát triển](images/5.1-development-environment-verification.png)

### 5.4. Hoàn thiện README

Cập nhật file README.md với các nội dung:

- Giới thiệu dự án và thông tin nhóm.
- Chức năng chính và công nghệ sử dụng.
- Danh sách chín loại tài nguyên AWS được hỗ trợ.
- Sơ đồ Architecture Pipeline và luồng tự động thực thi.
- Cấu trúc thư mục mã nguồn.
- Hướng dẫn cài đặt trên Windows và AWS CloudShell.
- Hướng dẫn cấu hình và sử dụng tham số dòng lệnh.
- Quản lý Baseline, Previous Snapshot và S3 Versioning.
- Cấu hình triển khai tự động trên AWS.
- Kết quả kiểm thử và độ bao phủ mã nguồn.
- Giới hạn hiện tại và định hướng phát triển.
- Liên kết đến các tài liệu kỹ thuật và báo cáo tiến độ.

![README sau khi cập nhật](images/5.2-readme-updated-preview.png)

### 5.5. Hoàn thiện tài liệu triển khai AWS

Tạo tài liệu docs/guides/aws-deployment.md để tổng hợp quy trình triển khai và vận hành hệ thống.

Tài liệu bao gồm:

- Kiến trúc triển khai trên AWS.
- Cấu hình Amazon S3 và Versioning.
- Cấu hình AWS Config và Delivery Channel.
- Chuẩn bị Baseline.
- Đóng gói và triển khai AWS Lambda.
- Cấu hình Amazon EventBridge và quyền gọi Lambda.
- Giám sát bằng Amazon CloudWatch.
- Kiểm thử sau triển khai.
- Quy trình cập nhật mã nguồn và xác minh SHA-256.
- Sử dụng RevisionId để hạn chế xung đột khi cập nhật.
- Hướng dẫn rollback phiên bản Lambda.
- Xử lý lỗi thường gặp.
- Bảo mật và quản lý chi phí.

Giữ nguyên tài liệu triển khai tuần 3 để bảo toàn lịch sử phát triển và minh chứng thực hiện.

![Tài liệu hướng dẫn triển khai AWS](images/5.3-aws-deployment-guide-preview.png)

### 5.6. Rà soát tài liệu

Thực hiện kiểm tra:

- Hiển thị tiếng Việt bằng UTF-8.
- Định dạng tiêu đề, bảng biểu và các đoạn mã Markdown.
- Liên kết giữa README và tài liệu triển khai.
- Sự tồn tại của các file Markdown được tham chiếu.
- Các thay đổi mã nguồn và tài liệu bằng Git.

![Kiểm tra tài liệu và đường dẫn](images/5.4-documentation-validation.png)

### 5.7. Kết quả thực hiện

| Hạng mục | Kết quả |
|---|---|
| Chuẩn hóa yêu cầu Python | Hoàn thành |
| Dependency kiểm thử | Hoàn thành |
| README.md | Hoàn thành |
| Hướng dẫn cài đặt Windows và CloudShell | Hoàn thành |
| Hướng dẫn triển khai AWS | Hoàn thành |
| Hướng dẫn cập nhật và rollback Lambda | Hoàn thành |
| Kiểm thử môi trường phát triển | 158/158 passed |
| Statement coverage | 97% |

### 5.8. Giới hạn

- Tài liệu được xây dựng dựa trên phiên bản mã nguồn hiện tại của nhánh week4-trung.
- Cần rà soát lại README sau khi tích hợp toàn bộ mã nguồn của nhóm.
- Quy trình triển khai được tổng hợp từ các lần thực hiện trước, chưa kiểm thử lại toàn bộ quá trình thiết lập từ đầu trên một môi trường AWS mới.
- Quy trình rollback được mô tả trong tài liệu nhưng chưa thực hiện kiểm thử rollback thực tế.
- Chưa tự động hóa hoàn toàn quy trình đóng gói và triển khai Lambda.

### 5.9. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ rà soát cấu trúc dự án, chuẩn hóa cấu hình môi trường phát triển, tổng hợp README, xây dựng tài liệu hướng dẫn triển khai AWS và soạn thảo worklog.

Sinh viên trực tiếp chỉnh sửa file, cài đặt thư viện, chạy kiểm thử, kiểm tra tài liệu và thu thập ảnh minh chứng.

## Nhiệm vụ 6: Tổng hợp kết quả kiểm thử và nội dung kỹ thuật cho báo cáo

**Ngày thực hiện:** 25/12/2026.

### 6.1. Mục tiêu

- Tổng hợp kết quả kiểm thử mã nguồn và kiểm thử thực tế trên AWS.
- Tổng hợp các lỗi đã phát hiện, nguyên nhân và giải pháp khắc phục.
- Đồng bộ mã nguồn mới nhất của hai thành viên.
- Hoàn thiện nội dung kỹ thuật phục vụ báo cáo cuối kỳ.

### 6.2. Tích hợp mã nguồn

Kiểm tra lịch sử Git và xác nhận các nhiệm vụ 1–4 của Trung đã được tích hợp vào nhánh main.

Thực hiện:

- Tạo nhánh dự phòng trước khi merge.
- Đồng bộ origin/main vào week4-trung.
- Xử lý xung đột README.md.
- Hợp nhất tài liệu của hai thành viên.
- Cập nhật package theo cấu trúc mã nguồn mới.
- Chạy lại toàn bộ bộ kiểm thử.

| Chỉ số | Trước tích hợp | Sau tích hợp |
|---|---:|---:|
| Tổng số test | 158 | 166 |
| Passed | 158 | 166 |
| Failed | 0 | 0 |
| Statement coverage | 97% | 97% |

![Kết quả kiểm thử sau tích hợp](images/6.1-integrated-code-test-results.png)

Thực hiện merge commit và đồng bộ nhánh week4-trung lên GitHub thành công.

**Commit:** 07a3182.

![Kết quả đồng bộ mã nguồn](images/6.2-integrated-branch-verification.png)

### 6.3. Tổng hợp báo cáo kỹ thuật

Tạo file technical-summary.md để tổng hợp các nội dung:

- Tổng quan kiến trúc và luồng xử lý hệ thống.
- Môi trường phát triển và kiểm thử.
- Quá trình mở rộng bộ kiểm thử.
- Kết quả kiểm thử sau tích hợp.
- Đánh giá độ ổn định và hiệu năng Lambda.
- Kiểm tra kết quả lưu trữ trên S3.
- Kiểm tra tính toàn vẹn Baseline.
- Tổng hợp kiểm thử ngoại lệ.
- Phân tích ba lỗi và giải pháp khắc phục.
- Kết quả kiểm thử hồi quy trên AWS.
- Tổng hợp tài liệu kỹ thuật và các commit chính.
- Đánh giá kết quả, hạn chế và hướng phát triển.

[Tài liệu tổng hợp kỹ thuật tuần 4](technical-summary.md).

![Báo cáo tổng hợp kỹ thuật](images/6.3-technical-summary-preview.png)

### 6.4. Kết quả thực hiện

| Hạng mục | Kết quả |
|---|---|
| Tích hợp mã nguồn | Thành công |
| Xử lý xung đột README | Hoàn thành |
| Kiểm thử sau tích hợp | 166/166 passed |
| Statement coverage | 97% |
| Tổng hợp kết quả kiểm thử AWS | Hoàn thành |
| Tổng hợp lỗi và giải pháp | Hoàn thành |
| Báo cáo tổng hợp kỹ thuật | Hoàn thành |

### 6.5. Giới hạn

Kết quả kiểm thử AWS được tổng hợp từ các đợt kiểm thử trước đó. Phiên bản mã nguồn mới nhất sau tích hợp mới được xác nhận thông qua bộ kiểm thử local.

Việc triển khai và kiểm thử thực tế phiên bản tích hợp trên AWS sẽ được thực hiện trong nhiệm vụ 7.

### 6.6. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ phân tích lịch sử Git, hướng dẫn xử lý xung đột README, tổng hợp số liệu kiểm thử và chuẩn hóa báo cáo kỹ thuật.

Sinh viên trực tiếp thực hiện các thao tác Git, kiểm thử mã nguồn, kiểm tra tài liệu và thu thập ảnh minh chứng.

## 7. Phối hợp chuẩn bị và kiểm tra demo

**Ngày thực hiện:** 25/12/2026.

**Người thực hiện:** Nguyễn Quốc Trung – 24110364.

### 7.1. Xây dựng kịch bản demo

- Xây dựng kịch bản trình diễn toàn bộ luồng xử lý tự động của hệ thống.
- Lựa chọn thay đổi Tag Name của EC2 làm tình huống kiểm thử có chủ đích.
- Xác định các nội dung cần trình bày: sơ đồ kiến trúc, snapshot, Baseline Comparison, Previous Comparison và Detailed Changes.
- Chuẩn bị phương án khôi phục tài nguyên sau kiểm thử.

### 7.2. Kiểm tra môi trường triển khai

- Kiểm tra mã nguồn tích hợp tại commit `c151015` trên nhánh `week4-trung`.
- Sử dụng Git worktree riêng trong CloudShell để không ảnh hưởng đến thư mục làm việc của thành viên khác.
- Kiểm tra môi trường Python, Docker và dung lượng lưu trữ.
- Xác minh AWS Config, EventBridge và Lambda đang hoạt động.
- Kiểm tra S3 Versioning và ghi nhận thông tin Baseline trước triển khai.

### 7.3. Đóng gói và triển khai Lambda tự động

- Sử dụng script `scripts/build_lambda.sh` để đóng gói mã nguồn tích hợp.
- Kiểm tra khả năng import thư viện, hoạt động của Graphviz và sinh ảnh PNG.
- Gói ZIP có dung lượng 85.543.866 bytes, dung lượng giải nén 150.342.434 bytes, nằm trong giới hạn cho phép của AWS Lambda.
- Xác minh tính toàn vẹn và SHA-256 của gói triển khai.
- Sử dụng script `scripts/deploy_lambda.sh` để triển khai Lambda.
- Kiểm tra trạng thái Lambda và EventBridge sau triển khai.
- Cơ chế rollback có trong script nhưng chưa được kiểm thử bằng tình huống triển khai thất bại có chủ đích.

### 7.4. Kiểm thử End-to-End

Thay đổi Tag Name của EC2 `i-0b51b5dc3b142d071` từ `diagram-ec2-1` thành `diagram-ec2-1-week4-demo`.

AWS Config ghi nhận thay đổi và EventBridge kích hoạt Lambda tự động mà không cần thực thi pipeline thủ công.

Kết quả:

- Thu thập 14 tài nguyên và 24 quan hệ.
- Hoàn thành đầy đủ 5 giai đoạn của pipeline.
- Thời gian thực thi Lambda: 3357,93 ms.
- Bộ nhớ sử dụng tối đa: 195 MB trên 1024 MB.
- Baseline Comparison: 4 Modified, 10 Unchanged.
- Previous Comparison: 1 Modified, 13 Unchanged.
- Không phát sinh tài nguyên hoặc quan hệ được thêm mới hay xóa bỏ.

### 7.5. Xác minh kết quả và khôi phục tài nguyên

- Kiểm tra đầy đủ ba file `architecture.png`, `snapshot.json` và `comparison_report.json` trong thư mục History trên S3.
- Xác minh chức năng Detailed Changes ghi nhận chính xác thuộc tính `name` và `tags.Name` của EC2.
- Khôi phục Tag Name về giá trị ban đầu `diagram-ec2-1`.
- Kiểm tra lịch sử AWS Config và CloudWatch Logs sau khi khôi phục.
- Ghi nhận hai lượt thực thi Lambda gần đồng thời, cả hai đều hoàn thành thành công.
- Previous Comparison sau khôi phục ghi nhận 3 tài nguyên thay đổi, bao gồm thuộc tính TargetGroups, Name, Tag Name và trạng thái EC2.
- Chưa xác định nguyên nhân cụ thể của thay đổi TargetGroups và hai lượt thực thi gần đồng thời.
- Kiểm tra ETag, LastModified, ContentLength và VersionId của Baseline, xác nhận Baseline được bảo toàn.

### 7.6. Hoàn thiện tài liệu hướng dẫn demo

- Tạo tài liệu [demo-guide.md](demo-guide.md).
- Tổng hợp kịch bản demo, các bước triển khai, kết quả kiểm thử và những lưu ý khi trình bày.
- Bổ sung các ảnh minh chứng từ quá trình kiểm thử thực tế.
- Kiểm tra khả năng hiển thị tài liệu Markdown và liên kết ảnh.

### 7.7. Rà soát chi phí AWS

| Nội dung | Kết quả |
|---|---:|
| Tổng ngân sách | 50 USD |
| Chi phí đã sử dụng | 9,40 USD |
| Ngân sách còn lại | 40,60 USD |
| Tỷ lệ sử dụng | 18,8% |

Chi phí trên là chi phí tích lũy của môi trường AWS Academy Learner Lab dùng chung tại thời điểm kiểm tra ngày 25/12/2026.

Giữ lại các tài nguyên cần thiết phục vụ buổi demo cuối kỳ. Không xóa tài nguyên dùng chung khi chưa thống nhất với thành viên còn lại.

### Kết quả đạt được

- Đóng gói và triển khai thành công phiên bản mã nguồn tích hợp.
- Kiểm thử thành công luồng xử lý tự động trên môi trường AWS thực tế.
- Xác minh chức năng so sánh chi tiết thuộc tính tài nguyên.
- Khôi phục tài nguyên kiểm thử và bảo toàn Baseline.
- Hoàn thiện tài liệu hướng dẫn demo.
- Thu thập 19 ảnh minh chứng.
- Rà soát chi phí và ngân sách AWS.

### Minh chứng

- [7.1 – Kiểm tra môi trường triển khai](images/7.1-deployment-environment-verification.png)
- [7.2 – Kiểm tra dịch vụ AWS](images/7.2-aws-services-before-deployment.png)
- [7.3 – S3 và Baseline trước triển khai](images/7.3-s3-baseline-before-deployment.png)
- [7.4 – Đóng gói Lambda](images/7.4-automated-lambda-build-success.png)
- [7.5 – Kiểm tra tính toàn vẹn gói ZIP](images/7.5-lambda-package-integrity-verification.png)
- [7.6 – Triển khai Lambda](images/7.6-automated-lambda-deployment-success.png)
- [7.7 – Xác minh sau triển khai](images/7.7-lambda-post-deployment-verification.png)
- [7.8 – Trạng thái trước kiểm thử](images/7.8-e2e-before-resource-change.png)
- [7.9 – Thay đổi Tag EC2](images/7.9-intentional-ec2-tag-change.png)
- [7.10 – Lambda thực thi tự động](images/7.10-e2e-automatic-lambda-execution.png)
- [7.11 – Kết quả History trên S3](images/7.11-e2e-s3-history-results.png)
- [7.12 – So sánh chi tiết thuộc tính](images/7.12-e2e-detailed-property-changes.png)
- [7.13 – Khôi phục Tag EC2](images/7.13-ec2-original-tag-restored.png)
- [7.14 – Lịch sử AWS Config](images/7.14-aws-config-resource-change-history.png)
- [7.15 – Lambda thực thi sau khôi phục](images/7.15-e2e-restoration-lambda-execution.png)
- [7.16 – Chi tiết thay đổi sau khôi phục](images/7.16-restoration-detailed-property-changes.png)
- [7.17 – Bảo toàn Baseline](images/7.17-baseline-preservation-verification.png)
- [7.18 – Tài liệu hướng dẫn demo](images/7.18-demo-guide-preview.png)
- [7.19 – Rà soát ngân sách AWS](images/7.19-aws-budget-review.png)

### Khai báo sử dụng AI

- **Công cụ:** ChatGPT.
- **Mục đích:** Hỗ trợ xây dựng kịch bản demo, hướng dẫn sử dụng AWS CLI, phân tích CloudWatch Logs, kiểm tra kết quả so sánh snapshot và hỗ trợ soạn thảo tài liệu kỹ thuật.
- **Phạm vi:** Hỗ trợ hướng dẫn, phân tích kết quả và trình bày tài liệu; không thay thế quá trình triển khai và kiểm thử thực tế.
- **Kiểm chứng:** Sinh viên trực tiếp thực hiện các lệnh trên CloudShell, kiểm tra kết quả AWS, thu thập ảnh minh chứng và đối chiếu thông tin trước khi đưa vào báo cáo.