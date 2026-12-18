from typing import Any

from botocore.exceptions import ClientError, BotoCoreError


class LoadBalancerCollector:

    ALB_FIELDS = (
        "LoadBalancerArn",
        "LoadBalancerName",
        "Type",
        "Scheme",
        "VpcId",
        "State",
        "AvailabilityZones",
        "SecurityGroups",
        "IpAddressType"
    )

    TARGET_GROUP_FIELDS = (
        "TargetGroupArn",
        "TargetGroupName",
        "TargetType",
        "Protocol",
        "Port",
        "VpcId",
        "HealthCheckEnabled",
        "HealthCheckProtocol",
        "HealthCheckPort",
        "HealthCheckPath"
    )

    def __init__(
        self,
        elbv2_client,
        tags: dict[str, str]
    ) -> None:

        self.elbv2 = elbv2_client
        self.tags = tags

    def select_fields(self, resource, fields):

        return {
            key: resource[key]
            for key in fields
            if key in resource
        }

    def collect_load_balancers(self) -> list[dict[str, Any]]:
        """Thu thap Application Load Balancer theo Tags."""

        load_balancers = []

        try:
            paginator = self.elbv2.get_paginator(
                "describe_load_balancers"
            )

            for page in paginator.paginate():

                for alb in page.get("LoadBalancers", []):

                    # Chi thu thap Application Load Balancer
                    if alb.get("Type") != "application":
                        continue

                    arn = alb["LoadBalancerArn"]

                    # Lay Tags cua ALB
                    response = self.elbv2.describe_tags(
                        ResourceArns=[arn]
                    )

                    tag_descriptions = response.get(
                        "TagDescriptions", []
                    )

                    alb_tags = {}

                    for description in tag_descriptions:
                        for tag in description.get("Tags", []):
                            alb_tags[tag["Key"]] = tag["Value"]

                    # Kiem tra Tags cua du an
                    matched = all(
                        alb_tags.get(key) == value
                        for key, value in self.tags.items()
                    )

                    if not matched:
                        continue

                    # Thu thap Target Groups
                    target_groups = []

                    target_paginator = self.elbv2.get_paginator(
                        "describe_target_groups"
                    )

                    for target_page in target_paginator.paginate(
                        LoadBalancerArn=arn
                    ):

                        for group in target_page.get(
                            "TargetGroups", []
                        ):

                            health = self.elbv2.describe_target_health(
                                TargetGroupArn=group["TargetGroupArn"]
                            )

                            targets = []

                            for item in health.get(
                                "TargetHealthDescriptions", []
                            ):

                                selected_target = self.select_fields(
                                    item,
                                    ("Target", "TargetHealth")
                                )

                                if "TargetHealth" in selected_target:

                                    selected_target["TargetHealth"] = (
                                        self.select_fields(
                                            selected_target["TargetHealth"],
                                            ("State",)
                                        )
                                    )

                                targets.append(selected_target)

                            selected_group = self.select_fields(
                                group,
                                self.TARGET_GROUP_FIELDS
                            )

                            selected_group[
                                "TargetHealthDescriptions"
                            ] = targets

                            target_groups.append(selected_group)

                    # Chi giu cac thuoc tinh can thiet
                    selected_alb = self.select_fields(
                        alb,
                        self.ALB_FIELDS
                    )

                    selected_alb["Tags"] = alb_tags
                    selected_alb["TargetGroups"] = target_groups

                    load_balancers.append(selected_alb)

        except (ClientError, BotoCoreError) as e:
            raise RuntimeError(
                f"Failed to collect ALB resources: {e}"
            ) from e

        return load_balancers