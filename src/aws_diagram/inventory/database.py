from typing import Any

from botocore.exceptions import ClientError, BotoCoreError


class DatabaseCollector:

    RDS_FIELDS = (
        "DBInstanceArn",
        "DBInstanceIdentifier",
        "DBInstanceClass",
        "Engine",
        "EngineVersion",
        "DBInstanceStatus",
        "AvailabilityZone",
        "MultiAZ",
        "DBSubnetGroup",
        "VpcSecurityGroups",
        "PubliclyAccessible",
        "StorageEncrypted",
        "AllocatedStorage",
        "StorageType"
    )

    def __init__(
        self,
        rds_client,
        tags: dict[str, str]
    ) -> None:

        self.rds = rds_client
        self.tags = tags

    def collect_db_instances(self) -> list[dict[str, Any]]:
        """Thu thap RDS DB Instance theo Tags."""

        databases = []

        try:
            paginator = self.rds.get_paginator(
                "describe_db_instances"
            )

            for page in paginator.paginate():

                for database in page.get("DBInstances", []):

                    arn = database["DBInstanceArn"]

                    # Lay Tags cua RDS
                    response = self.rds.list_tags_for_resource(
                        ResourceName=arn
                    )

                    database_tags = {
                        tag["Key"]: tag["Value"]
                        for tag in response.get("TagList", [])
                    }

                    # Kiem tra Tags cua du an
                    matched = all(
                        database_tags.get(key) == value
                        for key, value in self.tags.items()
                    )

                    if not matched:
                        continue

                    # Chi giu cac thuoc tinh can thiet
                    selected = {
                        key: database[key]
                        for key in self.RDS_FIELDS
                        if key in database
                    }

                    selected["Tags"] = database_tags

                    databases.append(selected)

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(
                f"Failed to collect RDS instances: {e}"
            ) from e

        return databases