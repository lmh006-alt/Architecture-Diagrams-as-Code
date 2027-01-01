import json
import logging
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

import boto3
from botocore.exceptions import ClientError
from aws_diagram.utils import json_serializer

logger = logging.getLogger(__name__)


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

    @staticmethod
    def _content_type(path):
        content_types = {
            ".html": "text/html; charset=utf-8",
            ".png": "image/png",
            ".json": "application/json",
            ".svg": "image/svg+xml"
        }

        return content_types.get(
            path.suffix.lower(),
            "application/octet-stream"
        )

    def upload_file(self, file_path, key):
        """Upload file len S3."""

        path = Path(file_path)
        key = self.make_key(key)

        content_type = self._content_type(path)

        self.s3.upload_file(
            str(path),
            self.bucket_name,
            key,
            ExtraArgs={
                "ContentType": content_type
            }
        )

        return f"s3://{self.bucket_name}/{key}"

    @staticmethod
    def _json_bytes(data):
        return json.dumps(
            data, ensure_ascii=False, indent=2, default=json_serializer
        ).encode("utf-8")

    def upload_json(self, data, key):
        """Luu du lieu JSON len S3."""

        key = self.make_key(key)

        self.s3.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=self._json_bytes(data),
            ContentType="application/json"
        )

        return f"s3://{self.bucket_name}/{key}"

    def _read_object(self, key):

        key = self.make_key(key)

        try:
            response = self.s3.get_object(
                Bucket=self.bucket_name,
                Key=key
            )

            return response["Body"].read()

        except ClientError as error:
            code = error.response["Error"]["Code"]

            if code in ("NoSuchKey", "404", "NotFound"):
                return None

            raise

    def download_json(self, key):
        body = self._read_object(key)
        return None if body is None else json.loads(body.decode("utf-8"))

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
                Body=self._json_bytes(snapshot),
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
        comparison_report,
        *,
        html_path=None
    ):
        """Luu ket qua hien tai va lich su."""

        files = {"architecture.png": Path(diagram_path)}
        if html_path is not None:
            files["architecture.html"] = Path(html_path)
        for path in files.values():
            if not path.is_file():
                raise FileNotFoundError(f"Diagram file not found: {path}")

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

        for name, path in files.items():
            self.upload_file(path, f"{history_prefix}/{name}")
        self.upload_json(snapshot, f"{history_prefix}/snapshot.json")
        self.upload_json(comparison_report, f"{history_prefix}/comparison_report.json")

        # Publish the snapshot last. It is the reference for the next comparison.
        previous = {}
        if html_path is not None:
            for name in (*files, "comparison_report.json"):
                previous[name] = self._read_object(f"latest/{name}")

        published = []
        try:
            for name, path in files.items():
                self.upload_file(path, f"latest/{name}")
                published.append(name)
            self.upload_json(comparison_report, "latest/comparison_report.json")
            published.append("comparison_report.json")
            self.upload_json(snapshot, "latest/snapshot.json")
        except Exception:
            logger.exception("S3 latest update failed for run %s", run_id)
            for name in published:
                if previous.get(name) is not None:
                    try:
                        self.s3.put_object(
                            Bucket=self.bucket_name,
                            Key=self.make_key(f"latest/{name}"),
                            Body=previous[name],
                            ContentType=self._content_type(Path(name)),
                        )
                    except Exception:
                        logger.exception("Failed to restore latest/%s", name)
            raise

        return {
            "bucket": self.bucket_name,
            "run_id": run_id,
            "history_prefix": self.make_key(history_prefix),
            "latest_prefix": self.make_key("latest")
        }
