from aws_diagram.core.models import (
    Resource,
    Relationship,
    ArchitectureGraph
)

from aws_diagram.diagram.generator import DiagramGenerator


def resource(id, name, type, **properties):
    return Resource(
        id=id,
        name=name,
        type=type,
        region="us-east-1",
        properties=properties
    )


resources = [
    resource(
        "vpc-001", "diagram-vpc", "vpc",
        CidrBlock="10.0.0.0/16"
    ),
    resource(
        "subnet-001", "public-subnet", "subnet",
        VpcId="vpc-001",
        AvailabilityZone="us-east-1a",
        CidrBlock="10.0.1.0/24"
    ),
    resource(
        "subnet-002", "private-subnet", "subnet",
        VpcId="vpc-001",
        AvailabilityZone="us-east-1a",
        CidrBlock="10.0.2.0/24"
    ),
    resource(
        "igw-001", "diagram-igw", "internet_gateway"
    ),
    resource(
        "rtb-001", "public-rt", "route_table",
        VpcId="vpc-001"
    ),
    resource(
        "rtb-002", "private-rt", "route_table",
        VpcId="vpc-001"
    ),
    resource(
        "i-001", "diagram-ec2", "ec2",
        VpcId="vpc-001",
        SubnetId="subnet-002",
        InstanceType="t3.micro",
        State="running"
    ),
    resource(
        "alb-001", "diagram-alb", "alb",
        VpcId="vpc-001",
        Scheme="internet-facing"
    ),
    resource(
        "rds-001", "diagram-rds", "rds",
        VpcId="vpc-001",
        Engine="mysql",
        DBInstanceClass="db.t3.micro"
    ),
    resource(
        "lambda-001", "diagram-lambda", "lambda",
        Runtime="python3.12",
        MemorySize=128
    ),
    resource(
        "s3-001", "diagram-bucket", "s3",
        Versioning="Enabled"
    )
]


relationships = [
    Relationship("vpc-001", "subnet-001", "contains"),
    Relationship("vpc-001", "subnet-002", "contains"),
    Relationship("vpc-001", "igw-001", "attached_to"),
    Relationship("subnet-001", "rtb-001", "associated_with"),
    Relationship("subnet-002", "rtb-002", "associated_with"),
    Relationship("rtb-001", "igw-001", "routes_to"),
    Relationship("alb-001", "i-001", "targets"),
    Relationship("i-001", "rds-001", "connects_to"),
    Relationship("lambda-001", "s3-001", "depends_on")
]


graph = ArchitectureGraph(
    resources=resources,
    relationships=relationships
)


def main():
    generator = DiagramGenerator(
        graph=graph,
        output_dir="output/demo_week2",
        diagram_format="png"
    )

    result = generator.generate()

    print(f"Resources: {len(resources)}")
    print(f"Relationships: {len(relationships)}")
    print(f"Diagram generated: {result}")


if __name__ == "__main__":
    main()