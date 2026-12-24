import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from aws_diagram.utils import json_serializer

class S3Storage:

    def __init__(
        self,
        bucket_name,
        region="us-east-1",
        client=None,
        prefix=""
    ):
        self.bucket_name = bucket_name
        self.prefix = prefix.strip("/")

        self.s3 = client if client is not None else boto3.client(
            "s3",
            region_name=region
        )

    def make_key(self, key):
        """Them prefix vao duong dan S3."""

        key = key.lstrip("/")

        if self.prefix:
            return f"{self.prefix}/{key}"

        return key

    def upload_file(self, file_path, key):
        """Upload file len S3."""

        path = Path(file_path)
        key = self.make_key(key)

        content_types = {
            ".png": "image/png",
            ".json": "application/json",
            ".svg": "image/svg+xml"
        }

        content_type = content_types.get(
            path.suffix.lower(),
            "application/octet-stream"
        )

        self.s3.upload_file(
            str(path),
            self.bucket_name,
            key,
            ExtraArgs={
                "ContentType": content_type
            }
        )

        return f"s3://{self.bucket_name}/{key}"

    def upload_json(self, data, key):
        """Luu du lieu JSON len S3."""

        key = self.make_key(key)

        body = json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
            default=json_serializer
        ).encode("utf-8")

        self.s3.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=body,
            ContentType="application/json"
        )

        return f"s3://{self.bucket_name}/{key}"

    def download_json(self, key):
        """Doc du lieu JSON tu S3."""

        key = self.make_key(key)

        try:
            response = self.s3.get_object(
                Bucket=self.bucket_name,
                Key=key
            )

            return json.loads(
                response["Body"].read().decode("utf-8")
            )

        except ClientError as error:
            code = error.response["Error"]["Code"]

            if code in ("NoSuchKey", "404", "NotFound"):
                return None

            raise

    def get_baseline(self):
        return self.download_json(
            "baseline/snapshot.json"
        )

    def get_previous(self):
        return self.download_json(
            "latest/snapshot.json"
        )

    def save_baseline(self, snapshot):
        """Tao Baseline neu chua ton tai."""

        try:
            self.s3.put_object(
                Bucket=self.bucket_name,
                Key=self.make_key(
                    "baseline/snapshot.json"
                ),
                Body=json.dumps(
                    snapshot,
                    ensure_ascii=False,
                    indent=2,
                    default=json_serializer
                ).encode("utf-8"),
                ContentType="application/json",
                IfNoneMatch="*"
            )

            return True

        except ClientError as error:
            code = error.response["Error"]["Code"]

            if code in ("PreconditionFailed", "412"):
                return False

            raise

    def check_versioning(self):
        response = self.s3.get_bucket_versioning(
            Bucket=self.bucket_name
        )

        return response.get("Status", "Disabled")

    def save_results(
        self,
        diagram_path,
        snapshot,
        comparison_report
    ):
        """Luu ket qua hien tai va lich su."""

        # Kiem tra file so do
        diagram_path = Path(diagram_path)

        if not diagram_path.is_file():
            raise FileNotFoundError(
                f"Diagram file not found: {diagram_path}"
            )

        # Chuan hoa va kiem tra JSON truoc khi upload
        snapshot = json.loads(
            json.dumps(snapshot, default=json_serializer)
        )

        comparison_report = json.loads(
            json.dumps(comparison_report, default=json_serializer)
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%dT%H%M%SZ")

        run_id = f"{timestamp}-{uuid4().hex[:8]}"

        history_prefix = f"history/{run_id}"

        # Luu lich su
        self.upload_file(
            diagram_path,
            f"{history_prefix}/architecture.png"
        )

        self.upload_json(
            snapshot,
            f"{history_prefix}/snapshot.json"
        )

        self.upload_json(
            comparison_report,
            f"{history_prefix}/comparison_report.json"
        )

        # Cap nhat ket qua moi nhat
        self.upload_file(
            diagram_path,
            "latest/architecture.png"
        )

        self.upload_json(
            comparison_report,
            "latest/comparison_report.json"
        )

        self.upload_json(
            snapshot,
            "latest/snapshot.json"
        )

        return {
            "bucket": self.bucket_name,
            "run_id": run_id,
            "history_prefix": self.make_key(history_prefix),
            "latest_prefix": self.make_key("latest")
        }