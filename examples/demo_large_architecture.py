
import time
import json

from pathlib import Path
from dataclasses import asdict
from collections import Counter

from aws_diagram.core.models import Resource
from aws_diagram.diagram.graph_builder import GraphBuilder
from aws_diagram.diagram.html_renderer import HTMLRenderer


REGIONS = [
    "us-east-1",
    "us-west-2",
    "ap-southeast-1",
]

SCENARIOS = {
    "small": {
        "vpcs": [1],
        "public": 2,
        "private": 2,
        "ec2": 4,
        "alb": 1,
        "rds": 1,
        "lambda": 2,
        "s3": 2,
    },
    "medium": {
        "vpcs": [2],
        "public": 4,
        "private": 8,
        "ec2": 16,
        "alb": 2,
        "rds": 4,
        "lambda": 5,
        "s3": 4,
    },
    "large": {
        "vpcs": [2, 2],
        "public": 8,
        "private": 24,
        "ec2": 64,
        "alb": 8,
        "rds": 8,
        "lambda": 12,
        "s3": 10,
    },
    "extra_large": {
        "vpcs": [3, 3, 2],
        "public": 16,
        "private": 48,
        "ec2": 200,
        "alb": 16,
        "rds": 16,
        "lambda": 30,
        "s3": 20,
    },
}


def distribute(total, index, groups):
    return total // groups + int(index < total % groups)


def build_demo(config):

    resources = []
    counters = Counter()

    def add(resource_type, prefix, name, region, **properties):

        counters[resource_type] += 1

        resource_id = (
            f"{prefix}-{counters[resource_type]:08x}"
        )

        resource = Resource(
            id=resource_id,
            name=name,
            type=resource_type,
            region=region,
            tags={
                "Name": name,
                "Project": "ArchitectureDiagramsAsCode",
                "Environment": "SyntheticDemo",
            },
            properties=properties,
        )

        resources.append(resource)

        return resource_id

    total_vpcs = sum(config["vpcs"])
    vpc_index = 0

    for region_index, vpc_count in enumerate(config["vpcs"]):

        region = REGIONS[region_index]

        for _ in range(vpc_count):

            number = vpc_index + 1
            label = f"demo-{number:02d}"
            cidr_index = number

            # VPC
            vpc_id = add(
                "vpc",
                "vpc",
                f"{label}-vpc",
                region,
                CidrBlock=f"10.{cidr_index}.0.0/16",
                State="available",
            )

            # Internet Gateway
            igw_id = add(
                "internet_gateway",
                "igw",
                f"{label}-igw",
                region,
                Attachments=[
                    {
                        "VpcId": vpc_id,
                        "State": "available",
                    }
                ],
            )

            public_subnets = []
            private_subnets = []
            subnet_number = 0

            # Public and private subnets
            for kind in ("public", "private"):

                count = distribute(
                    config[kind],
                    vpc_index,
                    total_vpcs,
                )

                for index in range(count):

                    subnet_number += 1

                    az = region + (
                        "a" if index % 2 == 0 else "b"
                    )

                    subnet_id = add(
                        "subnet",
                        "subnet",
                        f"{label}-{kind}-{index + 1}",
                        region,
                        VpcId=vpc_id,
                        AvailabilityZone=az,
                        CidrBlock=(
                            f"10.{cidr_index}."
                            f"{subnet_number}.0/24"
                        ),
                        MapPublicIpOnLaunch=(
                            kind == "public"
                        ),
                        State="available",
                    )

                    subnet_info = {
                        "id": subnet_id,
                        "az": az,
                    }

                    if kind == "public":
                        public_subnets.append(subnet_info)
                    else:
                        private_subnets.append(subnet_info)

            # Public route table
            add(
                "route_table",
                "rtb",
                f"{label}-public-rt",
                region,
                VpcId=vpc_id,
                Associations=[
                    {"SubnetId": subnet["id"]}
                    for subnet in public_subnets
                ],
                Routes=[
                    {
                        "DestinationCidrBlock": (
                            f"10.{cidr_index}.0.0/16"
                        ),
                        "GatewayId": "local",
                        "State": "active",
                    },
                    {
                        "DestinationCidrBlock": "0.0.0.0/0",
                        "GatewayId": igw_id,
                        "State": "active",
                    },
                ],
            )

            # Private route table
            add(
                "route_table",
                "rtb",
                f"{label}-private-rt",
                region,
                VpcId=vpc_id,
                Associations=[
                    {"Main": True},
                    *[
                        {"SubnetId": subnet["id"]}
                        for subnet in private_subnets
                    ],
                ],
                Routes=[
                    {
                        "DestinationCidrBlock": (
                            f"10.{cidr_index}.0.0/16"
                        ),
                        "GatewayId": "local",
                        "State": "active",
                    }
                ],
            )

            # EC2 instances
            instance_ids = []
            all_subnets = public_subnets + private_subnets

            ec2_count = distribute(
                config["ec2"],
                vpc_index,
                total_vpcs,
            )

            instance_types = [
                "t3.micro",
                "t3.small",
                "t3.medium",
                "m5.large",
            ]

            for index in range(ec2_count):

                # Uneven distribution to test grouping.
                if index % 3 == 0:
                    subnet = all_subnets[
                        index % len(all_subnets)
                    ]
                else:
                    subnet = private_subnets[0]

                instance_id = add(
                    "ec2",
                    "i",
                    f"{label}-ec2-{index + 1:02d}",
                    region,
                    VpcId=vpc_id,
                    SubnetId=subnet["id"],
                    Placement={
                        "AvailabilityZone": subnet["az"]
                    },
                    InstanceType=instance_types[
                        index % len(instance_types)
                    ],
                    State={"Name": "running"},
                )

                instance_ids.append(instance_id)

            # Application Load Balancers
            alb_count = distribute(
                config["alb"],
                vpc_index,
                total_vpcs,
            )

            for index in range(alb_count):

                targets = instance_ids[index::alb_count]

                add(
                    "alb",
                    "alb",
                    f"{label}-alb-{index + 1}",
                    region,
                    VpcId=vpc_id,
                    Scheme="internet-facing",
                    Type="application",
                    State={"Code": "active"},
                    AvailabilityZones=[
                        {
                            "ZoneName": subnet["az"],
                            "SubnetId": subnet["id"],
                        }
                        for subnet in public_subnets[:2]
                    ],
                    TargetGroups=[
                        {
                            "TargetType": "instance",
                            "Protocol": "HTTP",
                            "Port": 80,
                            "TargetHealthDescriptions": [
                                {
                                    "Target": {
                                        "Id": target,
                                        "Port": 80,
                                    },
                                    "TargetHealth": {
                                        "State": "healthy"
                                    },
                                }
                                for target in targets
                            ],
                        }
                    ],
                )

            # RDS databases
            rds_count = distribute(
                config["rds"],
                vpc_index,
                total_vpcs,
            )

            for index in range(rds_count):

                add(
                    "rds",
                    "db",
                    f"{label}-database-{index + 1}",
                    region,
                    Engine=(
                        "mysql"
                        if index % 2 == 0
                        else "postgres"
                    ),
                    DBInstanceClass="db.t3.micro",
                    DBInstanceStatus="available",
                    MultiAZ=index % 2 == 0,
                    DBSubnetGroup={
                        "VpcId": vpc_id,
                        "Subnets": [
                            {
                                "SubnetIdentifier": subnet["id"],
                                "SubnetAvailabilityZone": {
                                    "Name": subnet["az"]
                                },
                            }
                            for subnet in private_subnets[:2]
                        ],
                    },
                )

            vpc_index += 1

        # Lambda functions
        lambda_count = distribute(
            config["lambda"],
            region_index,
            len(config["vpcs"]),
        )

        regional_vpcs = [
            resource
            for resource in resources
            if resource.type == "vpc"
            and resource.region == region
        ]

        for index in range(lambda_count):

            properties = {
                "Runtime": "python3.12",
                "MemorySize": 512,
                "Timeout": 30,
                "State": "Active",
            }

            # Some functions are VPC-connected.
            # Others remain regional resources.
            if index % 2 == 0:

                vpc = regional_vpcs[
                    index % len(regional_vpcs)
                ]

                subnets = [
                    resource.id
                    for resource in resources
                    if resource.type == "subnet"
                    and resource.properties.get("VpcId")
                    == vpc.id
                    and not resource.properties.get(
                        "MapPublicIpOnLaunch"
                    )
                ]

                properties["VpcConfig"] = {
                    "VpcId": vpc.id,
                    "SubnetIds": subnets[:2],
                }

            add(
                "lambda",
                "lambda",
                f"demo-lambda-{region_index + 1}-{index + 1}",
                region,
                **properties,
            )

        # S3 buckets
        bucket_count = distribute(
            config["s3"],
            region_index,
            len(config["vpcs"]),
        )

        for index in range(bucket_count):

            add(
                "s3",
                "bucket",
                f"demo-storage-{region_index + 1}-{index + 1}",
                region,
                Versioning={
                    "Status": "Enabled"
                },
            )

    return GraphBuilder(resources).build()


def main():

    results = []

    for scenario, config in SCENARIOS.items():

        print("\n" + "=" * 60)
        print(f"SCENARIO: {scenario.upper()}")
        print("=" * 60)

        graph = build_demo(config)

        output_dir = Path("output/demo") / scenario
        output_dir.mkdir(parents=True, exist_ok=True)

        with open(
            output_dir / "graph.json",
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                asdict(graph),
                file,
                indent=2,
                ensure_ascii=False,
            )

        counts = Counter(
            resource.type
            for resource in graph.resources
        )

        for resource_type, count in sorted(counts.items()):
            print(f"{resource_type:20s}: {count}")

        print(f"Total resources: {len(graph.resources)}")
        print(f"Relationships: {len(graph.relationships)}")

        start = time.perf_counter()

        result = {
            "scenario": scenario,
            "resources": len(graph.resources),
            "relationships": len(graph.relationships),
        }

        try:

            output_path = HTMLRenderer(
                graph=graph,
                output_dir=str(output_dir),
            ).generate()

            elapsed = time.perf_counter() - start

            result.update({
                "status": "GENERATED",
                "seconds": round(elapsed, 3),
                "file_size": output_path.stat().st_size,
            })

            print(f"Generation time: {elapsed:.3f}s")
            print(f"HTML size: {output_path.stat().st_size:,} bytes")
            print(f"Output: {output_path}")
            print("HTML GENERATION: SUCCESS")

        except Exception as error:

            result.update({
                "status": "FAILED",
                "error": str(error),
            })

            print(f"HTML GENERATION: FAILED")
            print(f"Error: {error}")

        results.append(result)

    summary_path = Path("output/demo/summary.json")

    with open(
        summary_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(results, file, indent=2)

    print("\n" + "=" * 60)
    print("DEMO SUMMARY")
    print("=" * 60)

    for result in results:

        print(
            f"{result['scenario']:15s} "
            f"{result['resources']:4d} resources | "
            f"{result['relationships']:4d} relationships | "
            f"{result['status']}"
        )

    print(f"\nSummary: {summary_path}")


if __name__ == "__main__":
    main()
