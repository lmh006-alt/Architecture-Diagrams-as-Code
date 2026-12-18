import boto3
from typing import Any

from .network import NetworkCollector
from .storage import StorageCollector
from .compute import ComputeCollector
from .load_balancer import LoadBalancerCollector
from .database import DatabaseCollector


class InventoryCollector:

    def __init__(
        self,
        region: str,
        tags: dict[str, str]
    ) -> None:

        self.region = region
        self.tags = tags

        # Khoi tao AWS Clients
        self.ec2 = boto3.client("ec2", region_name=region)
        self.s3 = boto3.client("s3", region_name=region)
        self.lambda_client = boto3.client(
            "lambda", region_name=region
        )
        self.elbv2 = boto3.client("elbv2", region_name=region)
        self.rds = boto3.client("rds", region_name=region)

        self.tagging = boto3.client(
            "resourcegroupstaggingapi",
            region_name=region
        )

        # Khoi tao cac Collector
        self.network = NetworkCollector(self.ec2, tags)

        self.storage = StorageCollector(
            self.s3, region, tags
        )

        self.compute = ComputeCollector(
            self.ec2,
            self.lambda_client,
            tags,
            self.tagging
        )

        self.load_balancer = LoadBalancerCollector(
            self.elbv2, tags
        )

        self.database = DatabaseCollector(
            self.rds, tags
        )

    def collect(self) -> dict[str, Any]:

        return {
            "region": self.region,

            # Network resources
            "vpcs": self.network.collect_vpcs(),
            "subnets": self.network.collect_subnets(),
            "internet_gateways":
                self.network.collect_internet_gateways(),
            "route_tables":
                self.network.collect_route_tables(),

            # Storage resources
            "buckets": self.storage.collect_buckets(),

            # Compute resources
            "instances": self.compute.collect_instances(),
            "functions": self.compute.collect_functions(),

            # Load Balancer resources
            "load_balancers":
                self.load_balancer.collect_load_balancers(),

            # Database resources
            "db_instances":
                self.database.collect_db_instances()
        }