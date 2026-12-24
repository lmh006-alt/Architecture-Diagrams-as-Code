from aws_diagram.core.normalizer import ResourceNormalizer


# ==================== WEEK 1 ====================

def test_normalize_resources():

    inventory = {
        "vpcs": [
            {
                "VpcId": "vpc-001",
                "CidrBlock": "10.0.0.0/16",
                "Tags": [
                    {"Key": "Name", "Value": "test-vpc"}
                ]
            }
        ],
        "subnets": [
            {
                "SubnetId": "subnet-001",
                "VpcId": "vpc-001",
                "AvailabilityZone": "us-east-1a"
            }
        ],
        "internet_gateways": [
            {
                "InternetGatewayId": "igw-001",
                "Attachments": [
                    {"VpcId": "vpc-001"}
                ]
            }
        ],
        "route_tables": [
            {
                "RouteTableId": "rtb-001",
                "VpcId": "vpc-001"
            }
        ],
        "buckets": [
            {
                "Name": "bucket-001",
                "Region": "us-east-1",
                "Versioning": "Enabled",
                "Tags": {
                    "Project": "ArchitectureDiagramsAsCode"
                }
            }
        ]
    }

    normalizer = ResourceNormalizer("us-east-1")
    resources = normalizer.normalize(inventory)

    assert len(resources) == 5

    vpc, subnet, igw, route_table, bucket = resources

    assert vpc.id == "vpc-001"
    assert vpc.name == "test-vpc"
    assert vpc.type == "vpc"
    assert vpc.region == "us-east-1"
    assert vpc.tags["Name"] == "test-vpc"
    assert vpc.properties["CidrBlock"] == "10.0.0.0/16"

    assert subnet.type == "subnet"
    assert subnet.name == "subnet-001"
    assert subnet.tags == {}
    assert subnet.properties["VpcId"] == "vpc-001"

    assert igw.type == "internet_gateway"
    assert igw.properties["Attachments"][0]["VpcId"] == "vpc-001"

    assert route_table.type == "route_table"
    assert route_table.properties["VpcId"] == "vpc-001"

    assert bucket.type == "s3"
    assert bucket.id == "bucket-001"
    assert bucket.properties["Versioning"] == "Enabled"
    assert bucket.tags["Project"] == "ArchitectureDiagramsAsCode"


def test_normalize_empty_inventory():

    normalizer = ResourceNormalizer("us-east-1")

    resources = normalizer.normalize({})

    assert resources == []


# ==================== WEEK 2 ====================

def test_normalize_ec2():

    inventory = {
        "instances": [
            {
                "InstanceId": "i-001",
                "InstanceType": "t3.micro",
                "VpcId": "vpc-001",
                "SubnetId": "subnet-001",
                "Placement": {
                    "AvailabilityZone": "us-east-1a"
                },
                "State": {
                    "Name": "running"
                },
                "Tags": [
                    {
                        "Key": "Name",
                        "Value": "diagram-test-ec2"
                    },
                    {
                        "Key": "Project",
                        "Value": "ArchitectureDiagramsAsCode"
                    }
                ]
            }
        ]
    }

    normalizer = ResourceNormalizer("us-east-1")
    resources = normalizer.normalize(inventory)

    assert len(resources) == 1

    ec2 = resources[0]

    assert ec2.id == "i-001"
    assert ec2.name == "diagram-test-ec2"
    assert ec2.type == "ec2"
    assert ec2.region == "us-east-1"

    assert ec2.tags["Project"] == "ArchitectureDiagramsAsCode"
    assert ec2.properties["InstanceType"] == "t3.micro"
    assert ec2.properties["VpcId"] == "vpc-001"
    assert ec2.properties["SubnetId"] == "subnet-001"
    assert ec2.properties["State"]["Name"] == "running"

    assert ec2.properties["Placement"]["AvailabilityZone"] == "us-east-1a"

    assert "InstanceId" not in ec2.properties
    assert "Tags" not in ec2.properties


def test_normalize_lambda():

    inventory = {
        "functions": [
            {
                "FunctionArn": "arn:lambda:function-001",
                "FunctionName": "diagram-test-lambda",
                "Runtime": "python3.12",
                "MemorySize": 128,
                "VpcConfig": {
                    "VpcId": "vpc-001",
                    "SubnetIds": [
                        "subnet-003",
                        "subnet-004"
                    ]
                },
                "Tags": {
                    "Project": "ArchitectureDiagramsAsCode"
                }
            }
        ]
    }

    normalizer = ResourceNormalizer("us-east-1")
    resources = normalizer.normalize(inventory)

    assert len(resources) == 1

    function = resources[0]

    assert function.id == "arn:lambda:function-001"
    assert function.name == "diagram-test-lambda"
    assert function.type == "lambda"
    assert function.region == "us-east-1"

    assert function.properties["Runtime"] == "python3.12"
    assert function.properties["MemorySize"] == 128

    assert function.properties["VpcConfig"]["VpcId"] == "vpc-001"

    assert function.properties["VpcConfig"]["SubnetIds"] == [
        "subnet-003",
        "subnet-004"
    ]

    assert function.tags["Project"] == "ArchitectureDiagramsAsCode"


def test_normalize_alb():

    inventory = {
        "load_balancers": [
            {
                "LoadBalancerArn": "arn:alb:001",
                "LoadBalancerName": "diagram-test-alb",
                "Type": "application",
                "Scheme": "internet-facing",
                "VpcId": "vpc-001",
                "AvailabilityZones": [
                    {
                        "ZoneName": "us-east-1a",
                        "SubnetId": "subnet-001"
                    },
                    {
                        "ZoneName": "us-east-1b",
                        "SubnetId": "subnet-002"
                    }
                ],
                "TargetGroups": [
                    {
                        "TargetGroupArn": "arn:target-group:001",
                        "TargetType": "instance",
                        "TargetHealthDescriptions": [
                            {
                                "Target": {
                                    "Id": "i-001"
                                }
                            }
                        ]
                    }
                ],
                "Tags": {
                    "Project": "ArchitectureDiagramsAsCode"
                }
            }
        ]
    }

    normalizer = ResourceNormalizer("us-east-1")
    resources = normalizer.normalize(inventory)

    assert len(resources) == 1

    alb = resources[0]

    assert alb.id == "arn:alb:001"
    assert alb.name == "diagram-test-alb"
    assert alb.type == "alb"
    assert alb.region == "us-east-1"

    assert alb.properties["VpcId"] == "vpc-001"
    assert alb.properties["Scheme"] == "internet-facing"

    assert len(alb.properties["AvailabilityZones"]) == 2

    target_groups = alb.properties["TargetGroups"]

    assert len(target_groups) == 1
    assert target_groups[0]["TargetType"] == "instance"

    targets = target_groups[0]["TargetHealthDescriptions"]

    assert targets[0]["Target"]["Id"] == "i-001"


def test_normalize_rds():

    inventory = {
        "db_instances": [
            {
                "DBInstanceArn": "arn:rds:001",
                "DBInstanceIdentifier": "diagram-test-db",
                "DBInstanceClass": "db.t3.micro",
                "Engine": "mysql",
                "MultiAZ": False,
                "AvailabilityZone": "us-east-1a",
                "DBSubnetGroup": {
                    "VpcId": "vpc-001",
                    "Subnets": [
                        {
                            "SubnetIdentifier": "subnet-003"
                        },
                        {
                            "SubnetIdentifier": "subnet-004"
                        }
                    ]
                },
                "Tags": {
                    "Project": "ArchitectureDiagramsAsCode"
                }
            }
        ]
    }

    normalizer = ResourceNormalizer("us-east-1")
    resources = normalizer.normalize(inventory)

    assert len(resources) == 1

    rds = resources[0]

    assert rds.id == "arn:rds:001"
    assert rds.name == "diagram-test-db"
    assert rds.type == "rds"
    assert rds.region == "us-east-1"

    assert rds.properties["Engine"] == "mysql"
    assert rds.properties["DBInstanceClass"] == "db.t3.micro"
    assert rds.properties["MultiAZ"] is False

    subnet_group = rds.properties["DBSubnetGroup"]

    assert subnet_group["VpcId"] == "vpc-001"
    assert len(subnet_group["Subnets"]) == 2


def test_resource_name_priority():

    normalizer = ResourceNormalizer("us-east-1")

    # Priority 1: Name tag
    assert normalizer.get_resource_name(
        "resource-001",
        {"Name": "custom-name"},
        "service-name"
    ) == "custom-name"

    # Priority 2: Native service name
    assert normalizer.get_resource_name(
        "resource-001",
        {},
        "service-name"
    ) == "service-name"

    # Priority 3: Resource ID
    assert normalizer.get_resource_name(
        "resource-001",
        {}
    ) == "resource-001"