from unittest.mock import MagicMock
from aws_diagram.inventory.network import NetworkCollector
from aws_diagram.inventory.storage import StorageCollector
from unittest.mock import MagicMock, patch
from aws_diagram.inventory.collector import InventoryCollector

def test_collect_vpcs():
    ec2 = MagicMock()

    ec2.get_paginator.return_value.paginate.return_value = [
        {
            "Vpcs": [
                {"VpcId": "vpc-001"}
            ]
        },
        {
            "Vpcs": [
                {"VpcId": "vpc-002"}
            ]
        }
    ]

    collector = NetworkCollector(ec2, {
        "Project": "ArchitectureDiagramsAsCode"
    })

    result = collector.collect_vpcs()

    assert len(result) == 2
    assert result[0]["VpcId"] == "vpc-001"
    assert result[1]["VpcId"] == "vpc-002"


def test_collect_buckets():
    s3 = MagicMock()

    s3.get_paginator.return_value.paginate.return_value = [
        {
            "Buckets": [
                {"Name": "bucket-001"},
                {"Name": "bucket-002"},
                {"Name": "bucket-003"}
            ]
        }
    ]

    s3.get_bucket_location.side_effect = [
        {"LocationConstraint": None},
        {"LocationConstraint": "us-west-2"},
        {"LocationConstraint": None}
    ]

    s3.get_bucket_tagging.side_effect = [
        {
            "TagSet": [
                {"Key": "Project", "Value": "ArchitectureDiagramsAsCode"}
            ]
        },
        {
            "TagSet": [
                {"Key": "Project", "Value": "OtherProject"}
            ]
        }
    ]

    s3.get_bucket_versioning.return_value = {
        "Status": "Enabled"
    }

    collector = StorageCollector(
        s3,
        "us-east-1",
        {"Project": "ArchitectureDiagramsAsCode"}
    )

    result = collector.collect_buckets()

    assert len(result) == 1
    assert result[0]["Name"] == "bucket-001"
    assert result[0]["Region"] == "us-east-1"
    assert result[0]["Versioning"] == "Enabled"
    assert result[0]["Tags"]["Project"] == "ArchitectureDiagramsAsCode"
@patch("aws_diagram.inventory.collector.boto3.client")
def test_inventory_collector(mock_client):
    collector = InventoryCollector(
        "us-east-1",
        {"Project": "ArchitectureDiagramsAsCode"}
    )

    collector.network = MagicMock()
    collector.storage = MagicMock()

    collector.network.collect_vpcs.return_value = [
        {"VpcId": "vpc-001"}
    ]

    collector.network.collect_subnets.return_value = [
        {"SubnetId": "subnet-001"}
    ]

    collector.network.collect_internet_gateways.return_value = [
        {"InternetGatewayId": "igw-001"}
    ]

    collector.network.collect_route_tables.return_value = [
        {"RouteTableId": "rtb-001"}
    ]

    collector.storage.collect_buckets.return_value = [
        {"Name": "bucket-001"}
    ]

    result = collector.collect()

    assert result["region"] == "us-east-1"
    assert result["vpcs"][0]["VpcId"] == "vpc-001"
    assert result["subnets"][0]["SubnetId"] == "subnet-001"
    assert result["internet_gateways"][0]["InternetGatewayId"] == "igw-001"
    assert result["route_tables"][0]["RouteTableId"] == "rtb-001"
    assert result["buckets"][0]["Name"] == "bucket-001"