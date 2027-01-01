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
│   ├── baseline/snapshot.json
│   ├── latest/
│   │   ├── architecture.png
│   │   ├── architecture.html
│   │   ├── comparison_report.json
│   │   └── snapshot.json
│   └── history/<run_id>/
│       ├── architecture.png
│       ├── architecture.html
│       ├── comparison_report.json
│       └── snapshot.json
├── aws-config/
└── deployment/<timestamp>-<suffix>/
    ├── previous.zip
    └── lambda.zip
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

Từ thư mục gốc sau khi chạy `bash scripts/setup.sh`, kích hoạt môi trường và sinh sơ đồ local.

```bash
source .venv/bin/activate
python main.py
```

Kiểm tra `output/architecture.png`, mở `output/architecture.html` trong trình duyệt và đối chiếu với `output/snapshot.json`. Đặt `output.diagram_format: png` để upload.

Chỉ khi kiến trúc đã được phê duyệt và Baseline chưa tồn tại, thực hiện:

```bash
python main.py --upload --init-baseline
```

Pipeline chỉ tạo Baseline khi chưa có, dùng `IfNoneMatch="*"` rồi đọc lại từ S3 kể cả khi có xung đột HTTP 412. Các lần chạy sau dùng `python main.py --upload`. Lambda không khởi tạo Baseline. Nếu thiếu `latest/snapshot.json`, pipeline dùng Baseline thay cho Previous.

Kiểm tra và lưu lại VersionId của Baseline để đối chiếu sau demo.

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

Xem mục 11 để đóng gói phiên bản hiện tại. Tài liệu lịch sử tuần 3 được lưu tại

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

Đối chiếu đủ bốn file trong cùng thư mục `history/<run_id>/` theo dòng log `S3 history:`. Với phiên bản tích hợp, tải HTML mới nhất về máy bằng AWS CLI.

```bash
aws s3 cp s3://architecture-diagrams-471112592917/architecture/latest/architecture.html ./architecture.html --region us-east-1
```

Nếu dùng CloudShell, tải tiếp `architecture.html` từ CloudShell về máy. Mở bằng trình duyệt, chọn VPC, AZ rồi Subnet. Kiểm tra tìm kiếm, lọc liên kết và nút **Vừa khung**. Không cần công khai bucket.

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

Dùng bản build đầy đủ để tránh thiếu module khi cấu trúc package thay đổi.

Nếu thay đổi thư viện, runtime hoặc Graphviz, cần đóng gói lại và kiểm tra tính tương thích.

### 11.2. Đóng gói từ Git HEAD

Từ thư mục gốc trong CloudShell, kiểm tra đúng phiên bản và cấu hình. Script dùng `git archive` từ HEAD nên không lấy thay đổi đang merge. Chỉ tiếp tục khi HEAD chứa đầy đủ mã cần triển khai.

```bash
git status --short
git log -1 --oneline
git show HEAD:config/settings.yaml
bash scripts/build_lambda.sh
```

Docker tạo gói Linux x86_64, kiểm tra import và khả năng tạo PNG. Ghi lại đường dẫn ở dòng `ZIP:`, dung lượng và SHA256. Dùng gói đầy đủ để có cả `aws_diagram/tracking/comparator.py` và các module trong `aws_diagram/diagram/`.

### 11.3. Cập nhật và xác minh

Cần AWS CLI, jq, curl, openssl, unzip và mktemp. Đối chiếu tên hàm, bucket, Rule và Region trong script với mục 3.1. Kiểm tra Baseline, quyền đọc và ghi S3, quyền gọi và cập nhật Lambda, quyền xem và bật/tắt Rule. Hai lần gọi thử gồm một sự kiện bị bỏ qua và một sự kiện hợp lệ chạy pipeline thật, ghi kết quả lên S3.

Trong cùng phiên CloudShell, nhập đường dẫn tuyệt đối vừa nhận từ bước build.

```bash
read -r -p "ZIP path: " package
unzip -tq "$package" && bash scripts/deploy_lambda.sh "$package"
```

1. Script kiểm tra gói và cấu hình, ghi nhận trạng thái Rule, tải mã hiện hành và xác minh SHA256. Hai gói `previous.zip` và `lambda.zip` nằm trong cùng thư mục con của `deployment/`.
2. Script tạm dừng Rule nếu đang bật, cập nhật mã với RevisionId, chờ Lambda cập nhật xong và kiểm tra CodeSha256.
3. Kiểm tra hai phản hồi `skipped` và `success`, trạng thái Rule ban đầu và thông báo `Deployment complete`. Đối chiếu S3 theo mục 10.3.

## 12. Rollback khi xảy ra lỗi

### 12.1. Mã Lambda

Nếu cập nhật hoặc kiểm thử lỗi, script kiểm tra mã đang chạy. Khi mã cũ vẫn hoạt động, script xác minh lại mã đó. Nếu cần phục hồi, script dùng `previous.zip` của chính lần triển khai, chờ cập nhật và xác minh trạng thái cùng CodeSha256 trước khi khôi phục Rule.

Khi thấy `CRITICAL`, kiểm tra thư mục phục hồi trong log và trạng thái Rule. Nếu mã khác cả hai gói hoặc chưa xác minh được rollback, giữ Rule tạm dừng. Chỉ đưa Rule về trạng thái ban đầu sau khi xác minh mã. Rollback mã không hoàn tác các lần ghi dữ liệu S3. Quy trình lỗi này chưa được kiểm chứng đầy đủ trên AWS.

### 12.2. Kết quả pipeline

Pipeline ghi lịch sử trước, đọc bản cũ của PNG, HTML và báo cáo rồi cập nhật `latest/` theo thứ tự PNG → HTML → báo cáo → snapshot. Nếu lỗi, pipeline cố ghi lại bản cũ của các file đã cập nhật thành công và báo lỗi. File chưa từng có bản cũ có thể còn lại. Kiểm tra log, VersionId và bộ bốn file trong cùng lần chạy trước khi phục hồi thủ công. Không dùng Baseline làm đích phục hồi của `latest/`.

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

- Script cập nhật mã của Lambda có sẵn. Nhóm vẫn cần chuẩn bị hạ tầng và cấu hình dịch vụ.
- Chưa kiểm chứng đầy đủ khả năng xử lý nhiều sự kiện đồng thời.
- Việc cập nhật nhiều đối tượng S3 chưa bảo đảm tính nguyên tử.
- Quyền IAM trong AWS Academy Learner Lab có thể giới hạn một số thao tác.
- Kết quả pytest local trên week4-final chưa xác nhận triển khai AWS của phiên bản này.

## 16. Tài liệu liên quan

- [README dự án](../../README.md)
- [Hướng dẫn đóng gói Lambda tuần 3](../reports/week_3/trung/lambda-deployment.md)
- [Worklog tuần 3](../reports/week_3/trung/worklog.md)
- [Worklog tuần 4](../reports/week_4/trung/worklog.md)

## 17. Khai báo sử dụng AI

Sử dụng ChatGPT hỗ trợ tổng hợp quy trình triển khai, chuẩn hóa tài liệu kỹ thuật, xây dựng hướng dẫn kiểm thử, cập nhật phiên bản và rollback.

Tài liệu được xây dựng dựa trên mã nguồn và kết quả triển khai thực tế của nhóm. Các thao tác triển khai và kiểm thử được sinh viên trực tiếp thực hiện trên AWS Academy Learner Lab.