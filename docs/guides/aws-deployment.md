# Hướng dẫn triển khai Architecture Diagrams as Code trên AWS

## 1. Mục đích

Tài liệu hướng dẫn thiết lập, triển khai, vận hành và cập nhật hệ thống Architecture Diagrams as Code trên AWS.

Hệ thống sử dụng AWS Config để ghi nhận thay đổi cấu hình tài nguyên, Amazon EventBridge để định tuyến sự kiện, AWS Lambda để thực thi Architecture Pipeline, Amazon S3 để lưu trữ kết quả và Amazon CloudWatch để giám sát quá trình thực thi.

## 2. Kiến trúc triển khai

```mermaid
flowchart TD
    A[AWS Resources] --> B[AWS Config]
    B --> C[Amazon EventBridge]
    C --> D[AWS Lambda]
    D --> E[Architecture Pipeline]
    E --> F[Amazon S3]
    D --> G[Amazon CloudWatch]
    B --> H[S3 Config Delivery]
```

## 3. Điều kiện triển khai

- Tài khoản AWS hoặc AWS Academy Learner Lab.
- AWS CloudShell hoặc môi trường Linux tương thích.
- AWS CLI và thông tin xác thực hợp lệ.
- Python 3.12 trở lên.
- Docker, Graphviz và Git.
- Quyền IAM phù hợp để đọc tài nguyên, truy cập S3, cấu hình AWS Config, EventBridge, Lambda và CloudWatch.

Trong môi trường AWS Academy Learner Lab, một số thao tác quản lý IAM có thể bị giới hạn. Cần sử dụng các IAM Role được cấp phép trong môi trường thực hành.

### 3.1. Cấu hình môi trường của nhóm

| Thành phần | Giá trị |
|---|---|
| Region | us-east-1 |
| Project Tag | ArchitectureDiagramsAsCode |
| Owner Tag | LeMinhHoang |
| S3 Bucket | architecture-diagrams-471112592917 |
| Architecture Prefix | architecture |
| AWS Config Prefix | aws-config |
| Deployment Prefix | deployment |
| Lambda Function | diagram-test-lambda |
| EventBridge Rule | architecture-config-change-rule |
| CloudWatch Log Group | /aws/lambda/diagram-test-lambda |
| Lambda Execution Role | LabRole |

Các giá trị trên thuộc môi trường thực hành của nhóm. Khi triển khai trên tài khoản khác, cần thay đổi tên tài nguyên và cấu hình tương ứng.

## 4. Chuẩn bị Amazon S3

### 4.1. Tạo Bucket

Trong AWS Management Console:

1. Truy cập Amazon S3.
2. Chọn Create bucket.
3. Nhập tên Bucket duy nhất.
4. Chọn Region phù hợp.
5. Giữ Block Public Access được bật.
6. Bật Bucket Versioning.
7. Tạo Bucket.

### 4.2. Kiểm tra Versioning

```bash
aws s3api get-bucket-versioning \
  --bucket architecture-diagrams-471112592917 \
  --region us-east-1
```

Kết quả mong muốn:

```json
{
  "Status": "Enabled"
}
```

### 4.3. Tổ chức dữ liệu

```text
S3 Bucket/
├── architecture/
│   ├── baseline/
│   ├── latest/
│   └── history/
├── aws-config/
└── deployment/
```

- architecture: lưu trữ kết quả Architecture Pipeline.
- aws-config: lưu dữ liệu do AWS Config cung cấp.
- deployment: lưu các gói triển khai Lambda.

Bucket Policy và IAM Policy cần cấp quyền phù hợp cho AWS Config và Lambda, đồng thời giới hạn truy cập theo nguyên tắc quyền tối thiểu.

## 5. Cấu hình AWS Config

### 5.1. Configuration Recorder

Truy cập AWS Config trong Region us-east-1 và thiết lập Configuration Recorder với chế độ Continuous Recording.

Các loại tài nguyên được ghi nhận trong môi trường của nhóm:

| STT | Resource Type |
|---:|---|
| 1 | AWS::EC2::VPC |
| 2 | AWS::EC2::Subnet |
| 3 | AWS::EC2::InternetGateway |
| 4 | AWS::EC2::RouteTable |
| 5 | AWS::EC2::Instance |
| 6 | AWS::ElasticLoadBalancingV2::LoadBalancer |
| 7 | AWS::ElasticLoadBalancingV2::TargetGroup |
| 8 | AWS::RDS::DBInstance |
| 9 | AWS::Lambda::Function |
| 10 | AWS::S3::Bucket |

Danh sách tài nguyên được AWS Config ghi nhận không hoàn toàn đồng nhất với danh sách loại tài nguyên được biểu diễn thành node trong sơ đồ kiến trúc.

### 5.2. Delivery Channel

Cấu hình Delivery Channel sử dụng:

- S3 Bucket: architecture-diagrams-471112592917.
- S3 Prefix: aws-config.
- IAM Role: Service-linked role phù hợp với AWS Config.

Đảm bảo AWS Config có quyền ghi dữ liệu vào Bucket.

### 5.3. Kiểm tra trạng thái

```bash
aws configservice describe-configuration-recorders \
  --region us-east-1
```

```bash
aws configservice describe-configuration-recorder-status \
  --region us-east-1
```

```bash
aws configservice describe-delivery-channel-status \
  --region us-east-1
```

Kiểm tra Recorder đang ghi nhận tài nguyên và Delivery Channel hoạt động thành công.

## 6. Chuẩn bị Baseline

Trước khi kích hoạt cơ chế tự động, cần chuẩn bị Baseline đã được phê duyệt.

Cài đặt dự án theo hướng dẫn trong README và chỉnh sửa file config/settings.yaml phù hợp với môi trường triển khai.

Chạy chương trình để sinh sơ đồ local:

```bash
python main.py
```

Kiểm tra sơ đồ kiến trúc và dữ liệu snapshot.

Chỉ khi kiến trúc đã được phê duyệt và Baseline chưa tồn tại, thực hiện:

```bash
python main.py --upload --init-baseline
```

Kiểm tra Baseline trên S3:

```bash
aws s3api head-object \
  --bucket architecture-diagrams-471112592917 \
  --key architecture/baseline/snapshot.json \
  --region us-east-1
```

Không khởi tạo lại Baseline đã được phê duyệt trong quá trình kiểm thử hoặc cập nhật Lambda.

## 7. Triển khai AWS Lambda

### 7.1. Cấu hình Lambda Function

| Thành phần | Giá trị |
|---|---|
| Function Name | diagram-test-lambda |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| Handler | lambda_function.lambda_handler |
| Memory | 1024 MB |
| Timeout | 120 giây |
| Ephemeral Storage | 512 MB |
| Execution Role | LabRole |

Execution Role cần có quyền đọc các tài nguyên AWS thuộc phạm vi dự án, đọc và ghi dữ liệu S3, kiểm tra Bucket Versioning và ghi CloudWatch Logs.

### 7.2. Đóng gói mã nguồn

Gói triển khai bao gồm:

- Mã nguồn aws_diagram.
- File lambda_function.py.
- Thư mục config.
- Các thư viện Python cần thiết.
- Graphviz và thư viện Linux tương thích.
- Font chữ DejaVu Sans.
- Cấu hình Fontconfig.
- Tài nguyên hình ảnh phục vụ thư viện Diagrams.

Sử dụng Docker Image:

```text
public.ecr.aws/lambda/python:3.12
```

Gói triển khai phải tương thích với kiến trúc Linux x86_64 của Lambda.

Tham khảo quy trình đóng gói chi tiết đã được thực hiện tại:

[Hướng dẫn đóng gói Lambda](../reports/week_3/trung/lambda-deployment.md).

### 7.3. Cấu hình biến môi trường

| Key | Value |
|---|---|
| GV_PLUGIN_PATH | /var/task/lib/graphviz |
| FONTCONFIG_PATH | /var/task/etc/fonts |
| FONTCONFIG_FILE | /var/task/etc/fonts/fonts.conf |

PATH và LD_LIBRARY_PATH được bổ sung trong Lambda Handler.

Các file kết quả trung gian được lưu trong thư mục /tmp trước khi upload lên S3.

### 7.4. Kiểm tra Lambda

```bash
aws lambda get-function-configuration \
  --function-name diagram-test-lambda \
  --region us-east-1 \
  --query '{FunctionName:FunctionName,Runtime:Runtime,State:State,LastUpdateStatus:LastUpdateStatus}' \
  --output json
```

Trạng thái mong muốn:

- State: Active.
- LastUpdateStatus: Successful.

## 8. Cấu hình Amazon EventBridge

### 8.1. Tạo Rule

Trong Amazon EventBridge:

1. Chọn Rules.
2. Tạo Rule có tên architecture-config-change-rule.
3. Chọn default event bus.
4. Sử dụng Event Pattern.
5. Cấu hình Target là Lambda diagram-test-lambda.

Chưa kích hoạt luồng tự động cho đến khi Lambda, Baseline và quyền truy cập đã được kiểm tra.

### 8.2. Event Pattern

```json
{
  "source": [
    "aws.config"
  ],
  "detail-type": [
    "Config Configuration Item Change"
  ],
  "detail": {
    "messageType": [
      "ConfigurationItemChangeNotification"
    ],
    "configurationItem": {
      "resourceType": [
        "AWS::EC2::VPC",
        "AWS::EC2::Subnet",
        "AWS::EC2::InternetGateway",
        "AWS::EC2::RouteTable",
        "AWS::EC2::Instance",
        "AWS::ElasticLoadBalancingV2::LoadBalancer",
        "AWS::ElasticLoadBalancingV2::TargetGroup",
        "AWS::RDS::DBInstance",
        "AWS::Lambda::Function",
        "AWS::S3::Bucket"
      ]
    }
  }
}
```

### 8.3. Quyền gọi Lambda

Lambda Resource-based Policy cần cho phép dịch vụ events.amazonaws.com gọi Lambda từ EventBridge Rule tương ứng.

Kiểm tra quyền:

```bash
aws lambda get-policy \
  --function-name diagram-test-lambda \
  --region us-east-1
```

Giới hạn quyền gọi Lambda theo ARN của Rule được sử dụng.

### 8.4. Kiểm tra Rule và Target

```bash
aws events describe-rule \
  --name architecture-config-change-rule \
  --region us-east-1
```

```bash
aws events list-targets-by-rule \
  --rule architecture-config-change-rule \
  --region us-east-1
```

Sau khi kiểm thử Lambda thành công, kích hoạt Rule:

```bash
aws events enable-rule \
  --name architecture-config-change-rule \
  --region us-east-1
```

## 9. Giám sát bằng Amazon CloudWatch

### 9.1. Log Group

```text
/aws/lambda/diagram-test-lambda
```

Cấu hình thời gian lưu trữ nhật ký:

```bash
aws logs put-retention-policy \
  --log-group-name /aws/lambda/diagram-test-lambda \
  --retention-in-days 30 \
  --region us-east-1
```

### 9.2. Theo dõi nhật ký

```bash
aws logs tail /aws/lambda/diagram-test-lambda \
  --since 10m \
  --region us-east-1
```

### 9.3. Các thông tin cần theo dõi

- Sự kiện Lambda tiếp nhận.
- Resource ID và Resource Type.
- Trạng thái thực thi Architecture Pipeline.
- Sự kiện bị bỏ qua.
- Thông báo lỗi và exception.
- Duration.
- Max Memory Used.
- Invocations.
- Errors.
- Throttles.

## 10. Kiểm thử sau triển khai

### 10.1. Kiểm thử sự kiện không hợp lệ

Tạo file invalid-event.json:

```json
{
  "id": "invalid-event-test",
  "source": "aws.config",
  "detail-type": "Config Configuration Item Change",
  "detail": null
}
```

Gọi Lambda:

```bash
aws lambda invoke \
  --function-name diagram-test-lambda \
  --payload fileb://invalid-event.json \
  --region us-east-1 \
  /tmp/invalid-event-result.json

cat /tmp/invalid-event-result.json
```

Kết quả mong muốn:

```json
{
  "status": "skipped"
}
```

Thực hiện tương tự với trường hợp configurationItem có giá trị null.

### 10.2. Kiểm thử sự kiện hợp lệ

Tạo file valid-event.json:

```json
{
  "id": "architecture-pipeline-test",
  "source": "aws.config",
  "detail-type": "Config Configuration Item Change",
  "detail": {
    "messageType": "ConfigurationItemChangeNotification",
    "configurationItem": {
      "resourceType": "AWS::EC2::Instance",
      "resourceId": "REPLACE_WITH_EC2_INSTANCE_ID",
      "tags": {
        "Project": "ArchitectureDiagramsAsCode",
        "Owner": "LeMinhHoang"
      }
    }
  }
}
```

Thay Resource ID bằng ID của tài nguyên thuộc phạm vi dự án.

```bash
aws lambda invoke \
  --function-name diagram-test-lambda \
  --payload fileb://valid-event.json \
  --region us-east-1 \
  /tmp/valid-event-result.json

cat /tmp/valid-event-result.json
```

Kết quả mong muốn là status success, không xuất hiện FunctionError.

### 10.3. Kiểm tra kết quả trên S3

```bash
aws s3 ls \
  s3://architecture-diagrams-471112592917/architecture/latest/ \
  --region us-east-1
```

```bash
aws s3 ls \
  s3://architecture-diagrams-471112592917/architecture/history/ \
  --region us-east-1
```

Tải báo cáo so sánh:

```bash
aws s3 cp \
  s3://architecture-diagrams-471112592917/architecture/latest/comparison_report.json \
  /tmp/comparison_report.json \
  --region us-east-1
```

Kiểm tra kết quả bằng jq:

```bash
jq '.previous_comparison.summary' \
  /tmp/comparison_report.json
```

Khi không có thay đổi hạ tầng giữa hai lần thực thi, các chỉ số added, removed, modified, added_relationships và removed_relationships được kỳ vọng bằng 0.

### 10.4. Kiểm thử luồng tự động

Sau khi kiểm thử trực tiếp Lambda thành công:

1. Thống nhất với thành viên nhóm về tài nguyên kiểm thử.
2. Thực hiện một thay đổi có chủ đích trên tài nguyên thuộc phạm vi dự án.
3. Kiểm tra AWS Config ghi nhận thay đổi.
4. Kiểm tra EventBridge chuyển sự kiện đến Lambda.
5. Kiểm tra CloudWatch Logs.
6. Kiểm tra snapshot và báo cáo so sánh mới trên S3.
7. Khôi phục cấu hình tài nguyên sau khi hoàn thành kiểm thử.

Không sử dụng Baseline Initialization trong quá trình kiểm thử.

## 11. Cập nhật mã nguồn Lambda

### 11.1. Nguyên tắc cập nhật

- Kiểm thử mã nguồn trước khi triển khai.
- Phối hợp với thành viên nhóm.
- Giữ lại gói triển khai đang hoạt động để rollback.
- Không ghi đè gói triển khai cũ.
- Kiểm tra phiên bản Lambda trước và sau khi cập nhật.
- Không thay đổi Baseline trong quá trình triển khai.

Nếu chỉ sửa mã nguồn Python và không thay đổi thư viện phụ thuộc, có thể tạo bản sao từ gói triển khai hiện tại và thay thế các file cần cập nhật.

Nếu thay đổi thư viện, runtime hoặc Graphviz, cần đóng gói lại và kiểm tra tính tương thích.

### 11.2. Kiểm tra phiên bản hiện tại

```bash
aws lambda get-function-configuration \
  --function-name diagram-test-lambda \
  --region us-east-1 \
  --query '{CodeSha256:CodeSha256,RevisionId:RevisionId,State:State,LastUpdateStatus:LastUpdateStatus}' \
  --output json
```

Đối chiếu SHA-256 của gói ZIP hiện tại:

```bash
openssl dgst -sha256 -binary \
  architecture-lambda-fontfix.zip \
  | openssl base64 -A

echo
```

Chỉ sử dụng gói cũ làm cơ sở cập nhật nếu đã xác nhận đúng phiên bản đang hoạt động.

### 11.3. Tạo gói triển khai mới

Ví dụ cập nhật Lambda Handler và Comparator từ bản sửa lỗi tuần 4.

```bash
cp architecture-lambda-fontfix.zip \
  architecture-lambda-week4.zip
```

Chuẩn bị thư mục week4-patch chứa:

```text
week4-patch/
├── lambda_function.py
└── aws_diagram/
    └── comparator.py
```

Cập nhật gói ZIP:

```bash
cd week4-patch

zip ../architecture-lambda-week4.zip \
  lambda_function.py \
  aws_diagram/comparator.py

cd ..
```

Kiểm tra tính toàn vẹn:

```bash
unzip -tq architecture-lambda-week4.zip
```

Đối chiếu nội dung các file đã cập nhật:

```bash
unzip -p architecture-lambda-week4.zip lambda_function.py \
  | cmp - week4-patch/lambda_function.py
```

```bash
unzip -p architecture-lambda-week4.zip aws_diagram/comparator.py \
  | cmp - week4-patch/aws_diagram/comparator.py
```

### 11.4. Upload gói triển khai

```bash
aws s3 cp architecture-lambda-week4.zip \
  s3://architecture-diagrams-471112592917/deployment/architecture-lambda-week4.zip \
  --region us-east-1
```

Khi thực hiện các lần cập nhật tiếp theo, sử dụng tên gói triển khai riêng để tránh ghi đè phiên bản cũ.

### 11.5. Cập nhật Lambda

Lấy RevisionId hiện tại:

```bash
REVISION_ID=$(aws lambda get-function-configuration \
  --function-name diagram-test-lambda \
  --region us-east-1 \
  --query RevisionId \
  --output text)
```

Đảm bảo mã nguồn đang chạy vẫn là phiên bản đã được kiểm tra và thống nhất với nhóm.

```bash
aws lambda update-function-code \
  --function-name diagram-test-lambda \
  --s3-bucket architecture-diagrams-471112592917 \
  --s3-key deployment/architecture-lambda-week4.zip \
  --revision-id "$REVISION_ID" \
  --region us-east-1
```

Chờ cập nhật hoàn tất:

```bash
aws lambda wait function-updated \
  --function-name diagram-test-lambda \
  --region us-east-1
```

Kiểm tra State, LastUpdateStatus và CodeSha256 sau khi cập nhật.

Thực hiện lại các kiểm thử tại mục 10 trước khi xác nhận triển khai thành công.

## 12. Rollback khi xảy ra lỗi

Nếu phiên bản mới gặp lỗi nghiêm trọng, có thể khôi phục gói triển khai trước đó đã được xác nhận hoạt động ổn định.

Ví dụ khôi phục gói triển khai tuần 3:

```bash
aws lambda update-function-code \
  --function-name diagram-test-lambda \
  --s3-bucket architecture-diagrams-471112592917 \
  --s3-key deployment/architecture-lambda-fontfix.zip \
  --region us-east-1
```

```bash
aws lambda wait function-updated \
  --function-name diagram-test-lambda \
  --region us-east-1
```

Sau khi rollback:

- Kiểm tra mã SHA-256 và trạng thái Lambda.
- Kiểm thử lại Architecture Pipeline.
- Kiểm tra CloudWatch Logs.
- Kiểm tra trạng thái EventBridge Rule.
- Kiểm tra tính toàn vẹn của Baseline.

Rollback mã nguồn Lambda không tự động khôi phục các đối tượng S3 đã được cập nhật trước đó. Nếu cần khôi phục dữ liệu, phải kiểm tra lịch sử và S3 Versioning riêng.

## 13. Xử lý lỗi thường gặp

| Hiện tượng | Hướng xử lý |
|---|---|
| AccessDenied | Kiểm tra IAM Role, IAM Policy và S3 Bucket Policy |
| No matching resources found | Kiểm tra Region, Tags và tài nguyên AWS |
| Baseline not found | Kiểm tra Bucket, Prefix và Baseline đã được phê duyệt |
| S3 versioning must be enabled | Kiểm tra trạng thái Bucket Versioning |
| Graphviz executable not found | Kiểm tra chương trình dot và PATH |
| Lỗi Graphviz Plugin | Kiểm tra thư viện Linux và GV_PLUGIN_PATH |
| Font chữ hiển thị ô vuông | Kiểm tra font DejaVu Sans và Fontconfig |
| Lambda timeout | Kiểm tra Duration, cấu hình Timeout và nhật ký |
| EventBridge không kích hoạt Lambda | Kiểm tra Event Pattern, Target và Resource-based Policy |
| Snapshot xuất hiện thay đổi bất thường | Kiểm tra thuộc tính thay đổi trong Comparison Report |
| Lambda cập nhật thất bại | Kiểm tra trạng thái triển khai, RevisionId và gói ZIP |

## 14. Bảo mật và quản lý chi phí

- Không lưu thông tin xác thực AWS trong GitHub.
- Giữ S3 Block Public Access được bật.
- Sử dụng quyền IAM tối thiểu trong phạm vi môi trường cho phép.
- Giới hạn phạm vi tài nguyên bằng Region và Tags.
- Theo dõi số lần thực thi Lambda và CloudWatch Logs.
- Theo dõi chi phí ghi nhận tài nguyên của AWS Config.
- Kiểm tra dung lượng S3 và các phiên bản đối tượng.
- Rà soát tài nguyên không còn sử dụng.
- Dừng Learner Lab khi kết thúc phiên làm việc.
- Không xóa tài nguyên dùng chung khi chưa thống nhất với nhóm.

## 15. Giới hạn hiện tại

- Quy trình đóng gói và triển khai Lambda vẫn được thực hiện thủ công.
- Chưa kiểm chứng đầy đủ khả năng xử lý nhiều sự kiện đồng thời.
- Việc cập nhật nhiều đối tượng S3 chưa bảo đảm tính nguyên tử.
- Quyền IAM trong AWS Academy Learner Lab có thể giới hạn một số thao tác.
- Các kết quả kiểm thử cần được xác nhận lại sau khi tích hợp toàn bộ mã nguồn của nhóm.

## 16. Tài liệu liên quan

- [README dự án](../../README.md)
- [Hướng dẫn đóng gói Lambda tuần 3](../reports/week_3/trung/lambda-deployment.md)
- [Worklog tuần 3](../reports/week_3/trung/worklog.md)
- [Worklog tuần 4](../reports/week_4/trung/worklog.md)

## 17. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ tổng hợp quy trình triển khai, chuẩn hóa tài liệu kỹ thuật, xây dựng hướng dẫn kiểm thử, cập nhật phiên bản và rollback.

Tài liệu được xây dựng dựa trên mã nguồn và kết quả triển khai thực tế của nhóm. Các thao tác triển khai và kiểm thử được sinh viên trực tiếp thực hiện trên AWS Academy Learner Lab.