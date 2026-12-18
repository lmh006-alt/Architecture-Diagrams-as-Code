from typing import Any

from botocore.exceptions import ClientError, BotoCoreError


class ComputeCollector:

    EC2_FIELDS = (
        "InstanceId",
        "InstanceType",
        "VpcId",
        "SubnetId",
        "Placement",
        "State",
        "Architecture",
        "ImageId",
        "PlatformDetails",
        "SecurityGroups",
        "Tags"
    )

    LAMBDA_FIELDS = (
        "FunctionArn",
        "FunctionName",
        "Runtime",
        "MemorySize",
        "Timeout",
        "Architectures",
        "VpcConfig",
        "PackageType"
    )

    def __init__(
        self,
        ec2_client,
        lambda_client,
        tags: dict[str, str],
        tagging_client
    ) -> None:

        self.ec2 = ec2_client
        self.lambda_client = lambda_client
        self.tags = tags
        self.tagging = tagging_client

        self.filters = [
            {
                "Name": f"tag:{key}",
                "Values": [value]
            }
            for key, value in tags.items()
        ]

    def select_fields(self, resource, fields):

        return {
            key: resource[key]
            for key in fields
            if key in resource
        }

    def collect_instances(self) -> list[dict[str, Any]]:
        """Thu thap EC2 Instance theo Tags."""

        instances = []

        try:
            paginator = self.ec2.get_paginator(
                "describe_instances"
            )

            for page in paginator.paginate(
                Filters=self.filters
            ):
                for reservation in page.get(
                    "Reservations", []
                ):
                    for instance in reservation.get(
                        "Instances", []
                    ):
                        instances.append(
                            self.select_fields(
                                instance,
                                self.EC2_FIELDS
                            )
                        )

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(
                f"Failed to collect EC2 instances: {e}"
            ) from e

        return instances

    def collect_functions(self) -> list[dict[str, Any]]:
        """Thu thap Lambda qua Resource Groups Tagging API."""

        functions = []

        tag_filters = [
            {
                "Key": key,
                "Values": [value]
            }
            for key, value in self.tags.items()
        ]

        try:
            paginator = self.tagging.get_paginator(
                "get_resources"
            )

            for page in paginator.paginate(
                ResourceTypeFilters=["lambda:function"],
                TagFilters=tag_filters
            ):
                for resource in page.get(
                    "ResourceTagMappingList", []
                ):
                    arn = resource["ResourceARN"]

                    function_tags = {
                        tag["Key"]: tag["Value"]
                        for tag in resource.get("Tags", [])
                    }

                    if not all(
                        function_tags.get(key) == value
                        for key, value in self.tags.items()
                    ):
                        continue

                    function = (
                        self.lambda_client.get_function_configuration(
                            FunctionName=arn
                        )
                    )

                    selected = self.select_fields(
                        function,
                        self.LAMBDA_FIELDS
                    )

                    selected["Tags"] = function_tags

                    functions.append(selected)

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(
                f"Failed to collect Lambda functions: {e}"
            ) from e

        return functions