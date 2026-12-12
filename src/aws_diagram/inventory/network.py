from botocore.exceptions import ClientError, BotoCoreError
from typing import Any


class NetworkCollector:
    def __init__(self, ec2_client, tags: dict[str, str]) -> None:
        self.ec2 = ec2_client
        self.filters = []

        for key, value in tags.items():
            self.filters.append({"Name": f"tag:{key}", "Values": [value]})

    def _collect(self, operation: str, result_key: str) -> list[dict[str, Any]]:
        resources = []
        try:
            paginator = self.ec2.get_paginator(operation)

            for page in paginator.paginate(Filters=self.filters):
                resources.extend(page[result_key])

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(f"Failed to execute {operation}: {e}") from e    
        return resources

    def collect_vpcs(self) -> list[dict[str, Any]]:
        return self._collect("describe_vpcs", "Vpcs")

    def collect_subnets(self) -> list[dict[str, Any]]:
        return self._collect("describe_subnets", "Subnets")

    def collect_internet_gateways(self) -> list[dict[str, Any]]:
        return self._collect("describe_internet_gateways", "InternetGateways")

    def collect_route_tables(self) -> list[dict[str, Any]]:
        return self._collect("describe_route_tables", "RouteTables")