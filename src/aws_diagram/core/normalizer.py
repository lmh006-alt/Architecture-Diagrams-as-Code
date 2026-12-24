from typing import Any
from .models import Resource


RESOURCE_MAPPING = {
    "vpcs": {
        "type": "vpc",
        "id_key": "VpcId"
    },
    "subnets": {
        "type": "subnet",
        "id_key": "SubnetId"
    },
    "internet_gateways": {
        "type": "internet_gateway",
        "id_key": "InternetGatewayId"
    },
    "route_tables": {
        "type": "route_table",
        "id_key": "RouteTableId"
    },
    "buckets": {
        "type": "s3",
        "id_key": "Name"
    },
    "instances": {
        "type": "ec2",
        "id_key": "InstanceId"
    },
    "functions": {
        "type": "lambda",
        "id_key": "FunctionArn",
        "name_key": "FunctionName"
    },
    "load_balancers": {
        "type": "alb",
        "id_key": "LoadBalancerArn",
        "name_key": "LoadBalancerName"
    },
    "db_instances": {
        "type": "rds",
        "id_key": "DBInstanceArn",
        "name_key": "DBInstanceIdentifier"
    }
}


class ResourceNormalizer:

    def __init__(self, region: str) -> None:
        self.region = region

    def normalize_tags(self, tags: Any) -> dict[str, str]:

        if isinstance(tags, dict):
            return tags

        result = {}

        for tag in tags or []:
            result[tag["Key"]] = tag["Value"]

        return result

    def get_resource_name(
        self,
        resource_id: str,
        tags: dict[str, str],
        default_name: str | None = None
    ) -> str:

        return tags.get("Name") or default_name or resource_id

    def normalize_resource(
        self,
        raw: dict[str, Any],
        resource_type: str,
        id_key: str,
        name_key: str | None = None
    ) -> Resource:

        resource_id = raw[id_key]
        tags = self.normalize_tags(raw.get("Tags"))

        default_name = raw.get(name_key) if name_key else None

        return Resource(
            id=resource_id,
            name=self.get_resource_name(
                resource_id,
                tags,
                default_name
            ),
            type=resource_type,
            region=raw.get("Region", self.region),
            tags=tags,
            properties={
                key: value
                for key, value in raw.items()
                if key not in (id_key, "Tags", "Region")
            }
        )

    def normalize(
        self,
        inventory: dict[str, Any]
    ) -> list[Resource]:

        resources = []

        for key, mapping in RESOURCE_MAPPING.items():

            for raw in inventory.get(key, []):

                resource = self.normalize_resource(
                    raw,
                    mapping["type"],
                    mapping["id_key"],
                    mapping.get("name_key")
                )

                resources.append(resource)

        return resources