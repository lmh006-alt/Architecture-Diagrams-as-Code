import boto3
from typing import Any

from .network import NetworkCollector
from .storage import StorageCollector

class InventoryCollector:
    def __init__(self, region: str, tags: dict[str, str]) -> None:
        self.region = region
        self.tags = tags

        self.ec2 = boto3.client("ec2", region_name=region)
        self.s3 = boto3.client("s3", region_name=region)

        self.network = NetworkCollector(self.ec2, tags)
        self.storage = StorageCollector(self.s3, region, tags)

    def collect(self) -> dict[str, Any]:
        return {
            "region": self.region,
            "vpcs": self.network.collect_vpcs(),
            "subnets": self.network.collect_subnets(),
            "internet_gateways": self.network.collect_internet_gateways(),
            "route_tables": self.network.collect_route_tables(),
            "buckets": self.storage.collect_buckets()
        }