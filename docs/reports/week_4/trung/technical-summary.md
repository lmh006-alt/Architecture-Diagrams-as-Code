# BÁO CÁO TỔNG HỢP KỸ THUẬT – TUẦN 4

## 1. Thông tin chung

- **Đề tài:** Architecture Diagrams as Code.
- **Nhóm chủ đề:** DevOps & IaC.
- **Giảng viên hướng dẫn:** Huỳnh Xuân Phụng.
- **Sinh viên thực hiện:** Nguyễn Quốc Trung.
- **MSSV:** 24110364.
- **Nhánh phát triển:** week4-trung.
- **Ngày tổng hợp:** 25/12/2026.

## 2. Mục tiêu

Tuần 4 tập trung vào việc kiểm thử, nâng cao độ ổn định, xử lý các trường hợp ngoại lệ, khắc phục lỗi và hoàn thiện tài liệu kỹ thuật của hệ thống.

Các mục tiêu chính bao gồm:

- Rà soát và kiểm thử toàn bộ mã nguồn.
- Nâng cao độ bao phủ kiểm thử.
- Đánh giá độ ổn định của Architecture Pipeline.
- Phát hiện và khắc phục các lỗi trong quá trình vận hành.
- Hoàn thiện tài liệu cài đặt, triển khai và bảo trì.
- Tích hợp mã nguồn của các thành viên.
- Chuẩn bị cơ sở kỹ thuật cho quá trình demo cuối kỳ.

## 3. Tổng quan hệ thống

Architecture Diagrams as Code là hệ thống tự động thu thập thông tin tài nguyên AWS, chuẩn hóa dữ liệu, xác định mối quan hệ giữa các tài nguyên và sinh sơ đồ kiến trúc.

Hệ thống hỗ trợ tạo snapshot, so sánh trạng thái hạ tầng và quản lý lịch sử kiến trúc trên Amazon S3.

### 3.1. Luồng xử lý chính

```mermaid
flowchart TD
    A[AWS Resources] --> B[Inventory Collector]
    B --> C[Resource Normalizer]
    C --> D[Graph Builder]
    D --> E[Diagram Generator]
    E --> F[Snapshot Generator]
    F --> G[Architecture Comparator]
    H[Baseline Snapshot] --> G
    I[Previous Snapshot] --> G
    G --> J[Comparison Report]
    E --> K[Amazon S3]
    F --> K
    J --> K
```

### 3.2. Luồng thực thi tự động

```mermaid
flowchart LR
    A[AWS Resources] --> B[AWS Config]
    B --> C[EventBridge]
    C --> D[AWS Lambda]
    D --> E[Architecture Pipeline]
    E --> F[Amazon S3]
    D --> G[CloudWatch]
```

AWS Config ghi nhận sự thay đổi cấu hình tài nguyên. EventBridge định tuyến sự kiện đến Lambda. Lambda kiểm tra sự kiện và phạm vi dự án trước khi thực thi Architecture Pipeline.

## 4. Môi trường kiểm thử

### 4.1. Môi trường phát triển

| Thành phần | Công nghệ |
|---|---|
| Hệ điều hành | Windows |
| IDE | Visual Studio Code |
| Ngôn ngữ | Python |
| Yêu cầu phiên bản Python | 3.12 trở lên |
| Kiểm thử | Pytest |
| Đo độ bao phủ | pytest-cov |
| Sinh sơ đồ | Diagrams và Graphviz |
| Quản lý mã nguồn | Git và GitHub |

### 4.2. Môi trường AWS

| Thành phần | Cấu hình |
|---|---|
| Môi trường | AWS Academy Learner Lab |
| Region | us-east-1 |
| Lambda Function | diagram-test-lambda |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| Lambda Memory | 1024 MB |
| Lambda Timeout | 120 giây |
| S3 Bucket | architecture-diagrams-471112592917 |
| S3 Versioning | Enabled |
| EventBridge Rule | architecture-config-change-rule |
| CloudWatch Log Retention | 30 ngày |

## 5. Tổng hợp kết quả kiểm thử mã nguồn

### 5.1. Quá trình mở rộng bộ kiểm thử

| Giai đoạn | Tổng số test | Passed | Failed | Coverage |
|---|---:|---:|---:|---:|
| Đầu tuần 4 | 78 | 78 | 0 | 90% |
| Mở rộng bộ kiểm thử | 124 | 124 | 0 | 96% |
| Kiểm thử ngoại lệ trước sửa lỗi | 158 | 155 | 3 | — |
| Sau khi khắc phục lỗi | 158 | 158 | 0 | — |
| Kiểm tra môi trường và tài liệu | 158 | 158 | 0 | 97% |
| Sau tích hợp mã nguồn hai thành viên | 166 | 166 | 0 | 97% |

So với thời điểm đầu tuần 4:

- Tổng số test case tăng từ 78 lên 166.
- Bổ sung tổng cộng 88 test case, bao gồm các test của hai thành viên.
- Độ bao phủ mã nguồn tăng từ 90% lên 97%, tương ứng 7 điểm phần trăm.
- Không còn test case thất bại trong lần kiểm thử cuối cùng sau tích hợp.

### 5.2. Phạm vi kiểm thử

| Nhóm kiểm thử | Nội dung |
|---|---|
| Inventory | Thu thập thông tin tài nguyên AWS |
| Configuration | Kiểm tra cấu hình và dữ liệu đầu vào |
| Normalization | Chuẩn hóa thông tin tài nguyên |
| Graph Builder | Xây dựng tài nguyên và mối quan hệ |
| Diagram Generator | Sinh sơ đồ kiến trúc |
| Snapshot | Tạo và lưu trạng thái kiến trúc |
| Comparator | So sánh tài nguyên và thuộc tính |
| S3 Storage | Lưu trữ, tải dữ liệu và quản lý phiên bản |
| Pipeline | Kiểm tra luồng xử lý và điều kiện thực thi |
| Lambda Handler | Kiểm tra sự kiện hợp lệ và không hợp lệ |
| Exception Handling | Kiểm tra hành vi khi phát sinh lỗi |
| Utilities | Kiểm tra đọc, ghi và tuần tự hóa dữ liệu |

### 5.3. Kết quả kiểm thử sau tích hợp

Thực hiện đồng bộ mã nguồn mới từ nhánh main vào nhánh week4-trung, xử lý xung đột README và chạy lại toàn bộ bộ kiểm thử.

Lệnh kiểm thử:

```bash
python -m pytest -v --cov=aws_diagram --cov=lambda_function --cov-report=term-missing
```

Kết quả:

| Chỉ số | Giá trị |
|---|---:|
| Tổng số test case | 166 |
| Passed | 166 |
| Failed | 0 |
| Tỷ lệ test thành công | 100% |
| Statement coverage | 97% |

![Kết quả kiểm thử sau tích hợp](images/6.1-integrated-code-test-results.png)

Kết quả cho thấy các bộ kiểm thử hiện tại tiếp tục hoạt động thành công sau khi thay đổi cấu trúc package, cập nhật đường dẫn import và bổ sung chức năng so sánh chi tiết thuộc tính.

## 6. Tổng hợp kiểm thử thực tế trên AWS

### 6.1. Kiểm thử độ ổn định Lambda

Thực hiện năm lần gọi Lambda liên tiếp bằng sự kiện AWS Config mô phỏng hợp lệ.

| Lần kiểm thử | Duration (ms) | Max Memory Used (MB) | Kết quả |
|---:|---:|---:|---|
| 1 | 3268,99 | 192 | Success |
| 2 | 2961,37 | 195 | Success |
| 3 | 3149,27 | 198 | Success |
| 4 | 2906,99 | 198 | Success |
| 5 | 2902,02 | 198 | Success |

### 6.2. Đánh giá hiệu năng

| Chỉ số | Kết quả |
|---|---:|
| Tổng số lần thực thi | 5 |
| Số lần thành công | 5 |
| Tỷ lệ thành công | 100% |
| Thời gian thực thi trung bình | 3,04 giây |
| Thời gian thực thi thấp nhất | 2,90 giây |
| Thời gian thực thi cao nhất | 3,27 giây |
| Bộ nhớ sử dụng cao nhất | 198 MB |
| Bộ nhớ Lambda được cấp | 1024 MB |
| Tỷ lệ bộ nhớ sử dụng cao nhất | 19,34% |
| Timeout trong đợt kiểm thử | 0 |

![Kết quả hiệu năng Lambda](images/2.10-stability-cloudwatch-performance.png)

Trong phạm vi năm lần kiểm thử liên tiếp, Lambda hoạt động ổn định và sử dụng bộ nhớ thấp hơn đáng kể so với mức được cấp.

Các kết quả này chưa đại diện cho khả năng chịu tải hoặc xử lý nhiều sự kiện đồng thời.

### 6.3. Kiểm tra lưu trữ S3

Mỗi lần thực thi thành công tạo một thư mục lịch sử chứa ba file:

- architecture.png.
- snapshot.json.
- comparison_report.json.

| Chỉ số | Kết quả |
|---|---:|
| Số lần thực thi | 5 |
| Số thư mục lịch sử được kiểm tra | 5 |
| Số file mong đợi | 15 |
| Số file được xác nhận | 15 |
| Tỷ lệ đầy đủ | 100% |

![Kết quả lưu trữ lịch sử trên S3](images/2.9-stability-s3-history-results.png)

### 6.4. Kiểm tra tính toàn vẹn Baseline

Thực hiện đối chiếu thông tin đối tượng baseline/snapshot.json trước và sau quá trình kiểm thử.

Các thông tin được kiểm tra bao gồm:

- ETag.
- LastModified.
- ContentLength.
- VersionId.

Kết quả xác nhận Baseline được bảo toàn trong quá trình kiểm thử độ ổn định và triển khai bản sửa lỗi tuần 4.

![Baseline sau khi triển khai bản sửa lỗi](images/4.12-baseline-after-week4-deployment.png)

## 7. Tổng hợp kiểm thử ngoại lệ

Bổ sung 34 test case nhằm kiểm tra các trường hợp ngoại lệ và hành vi của hệ thống khi phát sinh lỗi.

| Nhóm kiểm thử | Tổng số test | Passed trước sửa lỗi | Failed trước sửa lỗi |
|---|---:|---:|---:|
| Comparator Regression | 7 | 6 | 1 |
| Lambda Exceptions | 10 | 8 | 2 |
| Storage Exceptions | 9 | 9 | 0 |
| Pipeline Exceptions | 8 | 8 | 0 |
| Tổng cộng | 34 | 31 | 3 |

Các trường hợp kiểm thử bao gồm:

- Thay đổi thứ tự phần tử trong Route Table Associations.
- Sự kiện Lambda thiếu thông tin.
- Trường detail có giá trị null.
- Trường configurationItem có giá trị null.
- S3 AccessDenied.
- Dữ liệu JSON không hợp lệ.
- S3 Versioning bị tạm dừng.
- Baseline không tồn tại.
- Lỗi trong các giai đoạn xử lý của pipeline.
- Lỗi khi ghi kết quả lên S3.

Ba test case thất bại giúp xác định ba lỗi cần khắc phục trước khi hoàn thiện hệ thống.

![Kết quả kiểm thử trước sửa lỗi](images/3.5-full-test-suite-before-fix.png)

## 8. Tổng hợp lỗi và giải pháp khắc phục

### 8.1. BUG-01: Phát hiện thay đổi giả trong Route Table

**Hiện tượng:** Báo cáo so sánh ghi nhận hai Route Table bị thay đổi mặc dù không có thay đổi thực tế về nội dung cấu hình.

**Nguyên nhân:** AWS API có thể trả về danh sách Associations theo thứ tự khác nhau giữa các lần truy vấn. Comparator ban đầu so sánh trực tiếp danh sách, dẫn đến phát hiện thay đổi giả.

**Giải pháp:**

- Chuẩn hóa thứ tự danh sách Associations trước khi so sánh.
- Chỉ áp dụng chuẩn hóa đối với thuộc tính phù hợp của Route Table.
- Không thay đổi dữ liệu snapshot gốc.
- Tiếp tục phát hiện các thay đổi thực tế về nội dung thuộc tính.

**Kết quả:** Test hồi quy liên quan đến thứ tự Associations thành công sau khi sửa lỗi.

![Minh chứng thay đổi giả Route Table](images/2.8-false-positive-route-table-order.png)

### 8.2. BUG-02: Lambda nhận detail có giá trị null

**Hiện tượng:** Lambda có thể phát sinh exception khi truy cập thuộc tính của detail không hợp lệ.

**Nguyên nhân:** Lambda Handler chưa kiểm tra kiểu dữ liệu của detail trước khi xử lý.

**Giải pháp:** Kiểm tra detail có phải dictionary hay không. Nếu không hợp lệ, ghi nhật ký cảnh báo và trả về trạng thái skipped.

**Kết quả:** Lambda bỏ qua sự kiện không hợp lệ thay vì phát sinh lỗi trong trường hợp đã kiểm thử.

### 8.3. BUG-03: Lambda nhận configurationItem có giá trị null

**Hiện tượng:** Lambda có thể phát sinh exception khi xử lý configurationItem không hợp lệ.

**Nguyên nhân:** Thiếu kiểm tra kiểu dữ liệu trước khi truy cập thông tin tài nguyên.

**Giải pháp:** Kiểm tra configurationItem trước khi xác định phạm vi tài nguyên và thực thi pipeline.

**Kết quả:** Sự kiện không hợp lệ được bỏ qua và không kích hoạt pipeline.

### 8.4. Tổng hợp kết quả khắc phục

| Mã lỗi | Nội dung | Trạng thái |
|---|---|---|
| BUG-01 | Route Table False Positive | Đã khắc phục |
| BUG-02 | Lambda Null Detail | Đã khắc phục |
| BUG-03 | Lambda Null Configuration Item | Đã khắc phục |

Sau khi sửa lỗi, toàn bộ 158 test case đều thành công.

![Kết quả kiểm thử sau sửa lỗi](images/4.3-full-test-suite-after-fix.png)

## 9. Kiểm thử hồi quy trên AWS

Sau khi triển khai gói Lambda chứa các bản sửa lỗi tuần 4, thực hiện kiểm thử lại các trường hợp sự kiện hợp lệ và không hợp lệ.

| Trường hợp | Kết quả |
|---|---|
| detail = null | Skipped |
| configurationItem = null | Skipped |
| Sự kiện hợp lệ lần 1 | Success |
| Sự kiện hợp lệ lần 2 | Success |
| Baseline | Được bảo toàn |

Báo cáo Previous Comparison cuối cùng:

| Chỉ số | Giá trị |
|---|---:|
| Added | 0 |
| Removed | 0 |
| Modified | 0 |
| Unchanged | 14 |
| Added Relationships | 0 |
| Removed Relationships | 0 |

![Kết quả so sánh sau sửa lỗi](images/4.11-snapshot-comparison-after-fix.png)

Kết quả xác nhận pipeline có thể thực thi thành công và không ghi nhận thay đổi trong lần so sánh cuối cùng khi hạ tầng không thay đổi.

Test hồi quy local xác nhận lỗi thay đổi thứ tự Associations đã được xử lý. Đợt kiểm thử AWS sau sửa lỗi chưa xác nhận độc lập rằng AWS API thực sự trả về thứ tự Associations khác nhau trong hai lần gọi.

Các kết quả AWS tại mục này thuộc phiên bản sửa lỗi trước khi tích hợp mã nguồn mới nhất của hai thành viên.

## 10. Hoàn thiện tài liệu kỹ thuật

Các tài liệu và cấu hình đã được hoàn thiện:

| File | Nội dung |
|---|---|
| README.md | Giới thiệu, kiến trúc, cài đặt, sử dụng và kiểm thử |
| requirements-dev.txt | Dependency phục vụ phát triển và kiểm thử |
| pyproject.toml | Chuẩn hóa yêu cầu Python |
| docs/guides/aws-deployment.md | Hướng dẫn triển khai và vận hành AWS |
| worklog.md | Nhật ký thực hiện và ảnh minh chứng |
| technical-summary.md | Tổng hợp kết quả kỹ thuật tuần 4 |

README được cập nhật sau khi tích hợp để phản ánh cấu trúc mã nguồn mới, chức năng so sánh chi tiết thuộc tính và các script tự động hóa triển khai Lambda.

## 11. Tích hợp mã nguồn

Ngày 25/12/2026, thực hiện tích hợp mã nguồn từ origin/main vào week4-trung.

Các nội dung tích hợp bao gồm:

- Tổ chức lại cấu trúc package theo chức năng.
- Tổ chức lại các nhóm kiểm thử.
- Cập nhật đường dẫn import.
- Bổ sung so sánh chi tiết thuộc tính.
- Bổ sung script tự động đóng gói Lambda.
- Bổ sung script triển khai và rollback Lambda.
- Hợp nhất nội dung README của hai thành viên.

Kết quả:

- Xử lý xung đột README thành công.
- Toàn bộ 166 test case thành công.
- Statement coverage đạt 97%.
- Nhánh week4-trung được đồng bộ lên GitHub.

**Merge commit:** 07a3182.

![Kết quả tích hợp và đồng bộ GitHub](images/6.2-integrated-branch-verification.png)

## 12. Tổng hợp các commit chính

| Commit | Nội dung |
|---|---|
| e71fa27 | Mở rộng bộ kiểm thử và nâng coverage lên 96% |
| 295a09f | Kiểm thử độ ổn định và phát hiện Route Table False Positive |
| 0ee88fa | Khắc phục lỗi Comparator và Lambda Handler |
| 964fc46 | Hoàn thiện minh chứng sửa lỗi và triển khai AWS |
| 8bb926a | Hoàn thiện README và hướng dẫn triển khai AWS |
| 07a3182 | Tích hợp mã nguồn mới và kiểm thử toàn bộ hệ thống |

Repository: https://github.com/lmh006-alt/Architecture-Diagrams-as-Code

## 13. Đánh giá kết quả

### 13.1. Kết quả đạt được

- Mở rộng đáng kể phạm vi kiểm thử.
- Nâng độ bao phủ mã nguồn từ 90% lên 97%.
- Phát hiện và khắc phục ba lỗi kỹ thuật.
- Kiểm chứng khả năng thực thi liên tiếp của Lambda.
- Xác nhận kết quả được lưu đầy đủ trên S3 trong đợt kiểm thử.
- Bảo toàn Baseline đã được phê duyệt.
- Hoàn thiện tài liệu kỹ thuật.
- Tích hợp thành công mã nguồn của hai thành viên.
- Đạt 166/166 test case thành công sau tích hợp.

### 13.2. Hạn chế

- Statement coverage 97% không đồng nghĩa với việc hệ thống không còn lỗi.
- Chưa kiểm thử đầy đủ khả năng xử lý nhiều sự kiện đồng thời.
- Chưa thực hiện kiểm thử chịu tải ở quy mô lớn.
- Việc cập nhật nhiều đối tượng trên S3 chưa bảo đảm tính nguyên tử.
- Quyền IAM trong AWS Academy Learner Lab còn giới hạn.
- Cơ chế rollback tự động chưa được kiểm thử đầy đủ trên AWS.
- Phiên bản mã nguồn mới nhất sau tích hợp cần được triển khai và kiểm thử thực tế trước khi demo.
- Quy trình thiết lập toàn bộ hệ thống trên một môi trường AWS mới chưa được kiểm chứng lại từ đầu.

### 13.3. Hướng phát triển

- Mở rộng danh sách tài nguyên AWS được hỗ trợ.
- Tăng độ bao phủ các trường hợp ngoại lệ.
- Cải thiện cơ chế xử lý sự kiện đồng thời.
- Nghiên cứu cơ chế lưu trữ bảo đảm tính nhất quán.
- Kiểm thử đầy đủ cơ chế triển khai và rollback tự động.
- Tích hợp quy trình kiểm thử và triển khai vào CI/CD.
- Cải thiện khả năng trực quan hóa kiến trúc có quy mô lớn.

## 14. Kết luận

Trong tuần 4, hệ thống được tập trung kiểm thử, sửa lỗi, đánh giá độ ổn định và hoàn thiện tài liệu kỹ thuật.

Kết quả kiểm thử sau tích hợp đạt 166 test case thành công với statement coverage 97%. Các lỗi được phát hiện trong quá trình kiểm thử đã được khắc phục và kiểm chứng trong phạm vi các test hồi quy tương ứng.

Các kết quả đạt được tạo cơ sở cho quá trình triển khai phiên bản tích hợp, chuẩn bị demo và hoàn thiện báo cáo cuối kỳ của nhóm.

## 15. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ tổng hợp kết quả kiểm thử, tính toán các chỉ số đánh giá, phân tích lỗi, xây dựng bảng biểu và chuẩn hóa nội dung báo cáo kỹ thuật.

Các số liệu được tổng hợp từ kết quả kiểm thử, nhật ký thực thi, ảnh minh chứng và lịch sử Git của quá trình thực hiện dự án. Sinh viên trực tiếp thực hiện các thao tác phát triển, kiểm thử, triển khai và thu thập minh chứng.