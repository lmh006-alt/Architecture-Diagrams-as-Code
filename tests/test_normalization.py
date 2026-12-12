from aws_diagram.normalizer import ResourceNormalizer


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