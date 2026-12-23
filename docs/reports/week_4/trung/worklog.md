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