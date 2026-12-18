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
        tags: dict[str, str]
    ) -> None:

        self.ec2 = ec2_client
        self.lambda_client = lambda_client
        self.tags = tags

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
        """Thu thap Lambda Function theo Tags."""

        functions = []

        try:
            paginator = self.lambda_client.get_paginator(
                "list_functions"
            )

            for page in paginator.paginate():

                for function in page.get("Functions", []):

                    arn = function["FunctionArn"]

                    response = self.lambda_client.list_tags(
                        Resource=arn
                    )

                    function_tags = response.get("Tags", {})

                    matched = all(
                        function_tags.get(key) == value
                        for key, value in self.tags.items()
                    )

                    if matched:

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