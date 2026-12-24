from ..core.models import Resource, Relationship, ArchitectureGraph


class GraphBuilder:

    def __init__(self, resources: list[Resource]) -> None:
        self.resources = resources
        self.relationships: list[Relationship] = []

        self.resource_map = {
            resource.id: resource
            for resource in resources
        }

    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str
    ) -> None:

        if source_id not in self.resource_map:
            return

        if target_id not in self.resource_map:
            return

        relationship = Relationship(
            source_id=source_id,
            target_id=target_id,
            type=relationship_type
        )

        if relationship not in self.relationships:
            self.relationships.append(relationship)

    def build_vpc_relationships(self) -> None:

        for resource in self.resources:

            if resource.type in ("subnet", "route_table"):

                vpc_id = resource.properties.get("VpcId")

                if vpc_id:
                    self.add_relationship(
                        vpc_id,
                        resource.id,
                        "contains"
                    )

            elif resource.type == "internet_gateway":

                for attachment in resource.properties.get(
                    "Attachments", []
                ):

                    vpc_id = attachment.get("VpcId")

                    if vpc_id:
                        self.add_relationship(
                            vpc_id,
                            resource.id,
                            "attached_to"
                        )

    def build_subnet_relationships(self) -> None:

        explicit_associations = {}
        main_route_tables = {}

        for resource in self.resources:

            if resource.type != "route_table":
                continue

            vpc_id = resource.properties.get("VpcId")

            for association in resource.properties.get(
                "Associations", []
            ):

                subnet_id = association.get("SubnetId")

                if subnet_id:
                    explicit_associations[subnet_id] = resource.id

                if association.get("Main") and vpc_id:
                    main_route_tables[vpc_id] = resource.id

        for resource in self.resources:

            if resource.type != "subnet":
                continue

            vpc_id = resource.properties.get("VpcId")

            route_table_id = explicit_associations.get(
                resource.id
            )

            if not route_table_id:
                route_table_id = main_route_tables.get(vpc_id)

            if route_table_id:
                self.add_relationship(
                    resource.id,
                    route_table_id,
                    "associated_with"
                )

    def build_route_relationships(self) -> None:

        for resource in self.resources:

            if resource.type != "route_table":
                continue

            for route in resource.properties.get("Routes", []):

                gateway_id = route.get("GatewayId")

                if not gateway_id:
                    continue

                if not gateway_id.startswith("igw-"):
                    continue

                if route.get("State") != "active":
                    continue

                self.add_relationship(
                    resource.id,
                    gateway_id,
                    "routes_to"
                )

    def build_compute_relationships(self) -> None:

        for resource in self.resources:

            properties = resource.properties

            if resource.type == "ec2":

                vpc_id = properties.get("VpcId")
                subnet_id = properties.get("SubnetId")

                if vpc_id:
                    self.add_relationship(
                        vpc_id,
                        resource.id,
                        "contains"
                    )

                if subnet_id:
                    self.add_relationship(
                        subnet_id,
                        resource.id,
                        "contains"
                    )

            elif resource.type == "lambda":

                vpc_config = properties.get("VpcConfig") or {}

                vpc_id = vpc_config.get("VpcId")

                if vpc_id:
                    self.add_relationship(
                        vpc_id,
                        resource.id,
                        "contains"
                    )

                for subnet_id in vpc_config.get("SubnetIds", []):

                    self.add_relationship(
                        resource.id,
                        subnet_id,
                        "configured_in"
                    )

    def build_load_balancer_relationships(self) -> None:

        for resource in self.resources:

            if resource.type != "alb":
                continue

            properties = resource.properties

            vpc_id = properties.get("VpcId")

            if vpc_id:
                self.add_relationship(
                    vpc_id,
                    resource.id,
                    "contains"
                )

            for zone in properties.get("AvailabilityZones", []):

                subnet_id = zone.get("SubnetId")

                if subnet_id:
                    self.add_relationship(
                        resource.id,
                        subnet_id,
                        "configured_in"
                    )

            for group in properties.get("TargetGroups", []):

                target_type = group.get("TargetType")

                if target_type not in ("instance", "lambda"):
                    continue

                for description in group.get(
                    "TargetHealthDescriptions", []
                ):

                    target = description.get("Target", {})
                    target_id = target.get("Id")

                    if target_id:
                        self.add_relationship(
                            resource.id,
                            target_id,
                            "targets"
                        )

    def build_database_relationships(self) -> None:

        for resource in self.resources:

            if resource.type != "rds":
                continue

            subnet_group = resource.properties.get(
                "DBSubnetGroup"
            ) or {}

            vpc_id = subnet_group.get("VpcId")

            if vpc_id:
                self.add_relationship(
                    vpc_id,
                    resource.id,
                    "contains"
                )

            for subnet in subnet_group.get("Subnets", []):

                subnet_id = subnet.get("SubnetIdentifier")

                if subnet_id:
                    self.add_relationship(
                        resource.id,
                        subnet_id,
                        "subnet_group_member"
                    )

    def build(self) -> ArchitectureGraph:

        self.relationships = []

        # Week 1
        self.build_vpc_relationships()
        self.build_subnet_relationships()
        self.build_route_relationships()

        # Week 2
        self.build_compute_relationships()
        self.build_load_balancer_relationships()
        self.build_database_relationships()

        return ArchitectureGraph(
            resources=self.resources,
            relationships=self.relationships
        )