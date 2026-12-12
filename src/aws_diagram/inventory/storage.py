from botocore.exceptions import ClientError, BotoCoreError
from typing import Any

class StorageCollector:
    def __init__(self, s3_client, region: str, tags: dict[str, str]) -> None:
        self.s3 = s3_client
        self.region = region
        self.tags = tags

    def collect_buckets(self) -> list[dict[str, Any]]:
        resources = []

        try:
            for bucket in self._list_buckets():
                bucket_name = bucket["Name"]
                bucket_region = self.get_bucket_region(bucket_name)

                if bucket_region != self.region:
                    continue

                bucket_tags = self.get_bucket_tags(bucket_name)

                if self.matches_tags(bucket_tags):
                    bucket["Region"] = bucket_region
                    bucket["Tags"] = bucket_tags
                    bucket["Versioning"] = self.get_bucket_versioning(bucket_name)

                    resources.append(bucket)

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(f"Failed to collect S3 buckets: {e}") from e

        return resources

    def _list_buckets(self) -> list[dict[str, Any]]:
        buckets = []

        paginator = self.s3.get_paginator("list_buckets")

        for page in paginator.paginate():
            buckets.extend(page["Buckets"])

        return buckets

    def get_bucket_region(self, bucket_name: str) -> str:
        response = self.s3.get_bucket_location(Bucket=bucket_name)

        return response["LocationConstraint"] or "us-east-1"

    def get_bucket_tags(self, bucket_name: str) -> dict[str, str]:
        try:
            response = self.s3.get_bucket_tagging(Bucket=bucket_name)

            tags = {}

            for tag in response["TagSet"]:
                tags[tag["Key"]] = tag["Value"]

            return tags

        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchTagSet":
                return {}

            raise

    def matches_tags(self, bucket_tags: dict[str, str]) -> bool:
        for key, value in self.tags.items():
            if bucket_tags.get(key) != value:
                return False

        return True

    def get_bucket_versioning(self, bucket_name: str) -> str:
        response = self.s3.get_bucket_versioning(Bucket=bucket_name)

        return response.get("Status", "Disabled")