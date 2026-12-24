from unittest.mock import MagicMock, patch

from aws_diagram.inventory.network import NetworkCollector
from aws_diagram.inventory.storage import StorageCollector
from aws_diagram.inventory.collector import InventoryCollector
from aws_diagram.inventory.compute import ComputeCollector
from aws_diagram.inventory.load_balancer import LoadBalancerCollector
from aws_diagram.inventory.database import DatabaseCollector


TAGS = {
    "Project": "ArchitectureDiagramsAsCode"
}


# ==================== WEEK 1 ====================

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

    collector = NetworkCollector(ec2, TAGS)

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
                {
                    "Key": "Project",
                    "Value": "ArchitectureDiagramsAsCode"
                }
            ]
        },
        {
            "TagSet": [
                {
                    "Key": "Project",
                    "Value": "OtherProject"
                }
            ]
        }
    ]

    s3.get_bucket_versioning.return_value = {
        "Status": "Enabled"
    }

    collector = StorageCollector(
        s3,
        "us-east-1",
        TAGS
    )

    result = collector.collect_buckets()

    assert len(result) == 1
    assert result[0]["Name"] == "bucket-001"
    assert result[0]["Region"] == "us-east-1"
    assert result[0]["Versioning"] == "Enabled"
    assert result[0]["Tags"]["Project"] == TAGS["Project"]


# ==================== WEEK 2 ====================

def test_collect_ec2_instances():

    ec2 = MagicMock()
    lambda_client = MagicMock()

    ec2.get_paginator.return_value.paginate.return_value = [
        {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": "i-001",
                            "InstanceType": "t3.micro",
                            "VpcId": "vpc-001",
                            "SubnetId": "subnet-001"
                        }
                    ]
                }
            ]
        },
        {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": "i-002",
                            "InstanceType": "t3.micro",
                            "VpcId": "vpc-001",
                            "SubnetId": "subnet-002"
                        }
                    ]
                }
            ]
        }
    ]

    collector = ComputeCollector(
        ec2,
        lambda_client,
        TAGS,
        MagicMock()
    )

    result = collector.collect_instances()

    assert len(result) == 2
    assert result[0]["InstanceId"] == "i-001"
    assert result[1]["InstanceId"] == "i-002"

    ec2.get_paginator.assert_called_once_with(
        "describe_instances"
    )

    ec2.get_paginator.return_value.paginate.assert_called_once_with(
        Filters=[
            {
                "Name": "tag:Project",
                "Values": ["ArchitectureDiagramsAsCode"]
            }
        ]
    )


def test_collect_lambda_functions():
    ec2 = MagicMock()
    lambda_client = MagicMock()
    tagging = MagicMock()
    arn = "arn:lambda:function-001"
    tagging.get_paginator.return_value.paginate.return_value = [
        {"ResourceTagMappingList": [{
            "ResourceARN": arn,
            "Tags": [{"Key": k, "Value": v} for k, v in TAGS.items()]
        }]},
        {"ResourceTagMappingList": [{
            "ResourceARN": "arn:lambda:function-002",
            "Tags": [{"Key": "Project", "Value": "OtherProject"}]
        }]}
    ]
    lambda_client.get_function_configuration.return_value = {
        "FunctionArn": arn,
        "FunctionName": "function-001",
        "Runtime": "python3.12"
    }
    result = ComputeCollector(ec2, lambda_client, TAGS, tagging).collect_functions()
    assert len(result) == 1
    assert result[0]["FunctionName"] == "function-001"
    assert result[0]["Runtime"] == "python3.12"
    assert result[0]["Tags"] == TAGS
    tagging.get_paginator.assert_called_once_with("get_resources")
    tagging.get_paginator.return_value.paginate.assert_called_once_with(
        ResourceTypeFilters=["lambda:function"],
        TagFilters=[{"Key": k, "Values": [v]} for k, v in TAGS.items()]
    )
    lambda_client.get_function_configuration.assert_called_once_with(FunctionName=arn)
    lambda_client.list_tags.assert_not_called()


def test_lambda_does_not_access_system_functions():
    client = MagicMock()
    tagging = MagicMock()
    tags = {**TAGS, "Owner": "LeMinhHoang"}
    arn = "arn:lambda:diagram-test-lambda"
    tagging.get_paginator.return_value.paginate.return_value = [
        {"ResourceTagMappingList": [{
            "ResourceARN": arn,
            "Tags": [{"Key": k, "Value": v} for k, v in tags.items()]
        }]}
    ]
    client.get_function_configuration.return_value = {"FunctionArn": arn}
    client.list_tags.side_effect = AssertionError("Unexpected ListTags call")
    client.get_paginator.side_effect = AssertionError("Unexpected Lambda enumeration")
    result = ComputeCollector(MagicMock(), client, tags, tagging).collect_functions()
    assert result == [{"FunctionArn": arn, "Tags": tags}]
    tagging.get_paginator.return_value.paginate.assert_called_once_with(
        ResourceTypeFilters=["lambda:function"],
        TagFilters=[{"Key": k, "Values": [v]} for k, v in tags.items()]
    )
    client.get_function_configuration.assert_called_once_with(FunctionName=arn)
    client.list_tags.assert_not_called()
    client.get_paginator.assert_not_called()


def test_collect_load_balancers():

    elbv2 = MagicMock()

    alb_paginator = MagicMock()
    target_paginator = MagicMock()

    alb_paginator.paginate.return_value = [
        {
            "LoadBalancers": [
                {
                    "LoadBalancerArn": "arn:alb:001",
                    "LoadBalancerName": "alb-001",
                    "Type": "application",
                    "VpcId": "vpc-001"
                },
                {
                    "LoadBalancerArn": "arn:alb:002",
                    "LoadBalancerName": "alb-002",
                    "Type": "application"
                },
                {
                    "LoadBalancerArn": "arn:nlb:001",
                    "LoadBalancerName": "nlb-001",
                    "Type": "network"
                }
            ]
        }
    ]

    target_paginator.paginate.return_value = [
        {
            "TargetGroups": [
                {
                    "TargetGroupArn": "arn:target-group:001",
                    "TargetType": "instance"
                }
            ]
        }
    ]

    paginators = {
        "describe_load_balancers": alb_paginator,
        "describe_target_groups": target_paginator
    }

    elbv2.get_paginator.side_effect = (
        lambda operation: paginators[operation]
    )

    elbv2.describe_tags.side_effect = [
        {
            "TagDescriptions": [
                {
                    "ResourceArn": "arn:alb:001",
                    "Tags": [
                        {
                            "Key": "Project",
                            "Value": "ArchitectureDiagramsAsCode"
                        }
                    ]
                }
            ]
        },
        {
            "TagDescriptions": [
                {
                    "ResourceArn": "arn:alb:002",
                    "Tags": [
                        {
                            "Key": "Project",
                            "Value": "OtherProject"
                        }
                    ]
                }
            ]
        }
    ]

    elbv2.describe_target_health.return_value = {
        "TargetHealthDescriptions": [
            {
                "Target": {
                    "Id": "i-001",
                    "Port": 80
                },
                "TargetHealth": {
                    "State": "healthy"
                }
            }
        ]
    }

    collector = LoadBalancerCollector(
        elbv2,
        TAGS
    )

    result = collector.collect_load_balancers()

    assert len(result) == 1
    assert result[0]["LoadBalancerName"] == "alb-001"
    assert result[0]["Tags"] == TAGS

    target_groups = result[0]["TargetGroups"]

    assert len(target_groups) == 1
    assert target_groups[0]["TargetType"] == "instance"

    targets = target_groups[0]["TargetHealthDescriptions"]

    assert targets[0]["Target"]["Id"] == "i-001"
    assert targets[0]["TargetHealth"]["State"] == "healthy"

    assert elbv2.describe_tags.call_count == 2

    target_paginator.paginate.assert_called_once_with(
        LoadBalancerArn="arn:alb:001"
    )

    elbv2.describe_target_health.assert_called_once_with(
        TargetGroupArn="arn:target-group:001"
    )


def test_collect_rds_instances():

    rds = MagicMock()

    rds.get_paginator.return_value.paginate.return_value = [
        {
            "DBInstances": [
                {
                    "DBInstanceArn": "arn:rds:001",
                    "DBInstanceIdentifier": "db-001",
                    "Engine": "mysql",
                    "DBInstanceClass": "db.t3.micro",
                    "DBSubnetGroup": {
                        "VpcId": "vpc-001"
                    }
                },
                {
                    "DBInstanceArn": "arn:rds:002",
                    "DBInstanceIdentifier": "db-002",
                    "Engine": "mysql"
                }
            ]
        }
    ]

    rds.list_tags_for_resource.side_effect = [
        {
            "TagList": [
                {
                    "Key": "Project",
                    "Value": "ArchitectureDiagramsAsCode"
                }
            ]
        },
        {
            "TagList": [
                {
                    "Key": "Project",
                    "Value": "OtherProject"
                }
            ]
        }
    ]

    collector = DatabaseCollector(
        rds,
        TAGS
    )

    result = collector.collect_db_instances()

    assert len(result) == 1
    assert result[0]["DBInstanceIdentifier"] == "db-001"
    assert result[0]["Engine"] == "mysql"
    assert result[0]["Tags"] == TAGS

    assert result[0]["DBSubnetGroup"]["VpcId"] == "vpc-001"
    assert rds.list_tags_for_resource.call_count == 2


# ==================== INTEGRATION ====================

@patch("aws_diagram.inventory.collector.boto3.client")
def test_inventory_collector(mock_client):

    collector = InventoryCollector(
        "us-east-1",
        TAGS
    )

    collector.network = MagicMock()
    collector.storage = MagicMock()
    collector.compute = MagicMock()
    collector.load_balancer = MagicMock()
    collector.database = MagicMock()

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

    collector.compute.collect_instances.return_value = [
        {"InstanceId": "i-001"}
    ]

    collector.compute.collect_functions.return_value = [
        {"FunctionArn": "arn:lambda:001"}
    ]

    collector.load_balancer.collect_load_balancers.return_value = [
        {"LoadBalancerArn": "arn:alb:001"}
    ]

    collector.database.collect_db_instances.return_value = [
        {"DBInstanceArn": "arn:rds:001"}
    ]

    result = collector.collect()

    assert result["region"] == "us-east-1"

    assert result["vpcs"][0]["VpcId"] == "vpc-001"

    assert result["subnets"][0]["SubnetId"] == "subnet-001"

    assert result["internet_gateways"][0]["InternetGatewayId"] == "igw-001"

    assert result["route_tables"][0]["RouteTableId"] == "rtb-001"

    assert result["buckets"][0]["Name"] == "bucket-001"

    assert result["instances"][0]["InstanceId"] == "i-001"

    assert result["functions"][0]["FunctionArn"] == "arn:lambda:001"

    assert result["load_balancers"][0]["LoadBalancerArn"] == "arn:alb:001"

    assert result["db_instances"][0]["DBInstanceArn"] == "arn:rds:001"

    assert mock_client.call_count == 6

# ==================== DATA MINIMIZATION ====================

def test_ec2_sensitive_fields():
    ec2 = MagicMock()
    ec2.get_paginator.return_value.paginate.return_value = [
        {"Reservations": [{"Instances": [{
            "InstanceId": "i-001",
            "InstanceType": "t3.micro",
            "VpcId": "vpc-001",
            "SubnetId": "subnet-001",
            "PrivateIpAddress": "10.0.1.10",
            "PublicIpAddress": "192.0.2.10",
            "PrivateDnsName": "internal.example",
            "PublicDnsName": "public.example",
            "KeyName": "test-key"
        }]}]}
    ]
    result = ComputeCollector(ec2, MagicMock(), TAGS, MagicMock()).collect_instances()
    assert result == [{
        "InstanceId": "i-001",
        "InstanceType": "t3.micro",
        "VpcId": "vpc-001",
        "SubnetId": "subnet-001"
    }]


def test_lambda_sensitive_fields():
    client = MagicMock()
    tagging = MagicMock()
    tagging.get_paginator.return_value.paginate.return_value = [
        {"ResourceTagMappingList": [{
            "ResourceARN": "arn:lambda:001",
            "Tags": [{"Key": k, "Value": v} for k, v in TAGS.items()]
        }]}
    ]
    client.get_function_configuration.return_value = {
        "FunctionArn": "arn:lambda:001",
        "FunctionName": "test-function",
        "Runtime": "python3.12",
        "VpcConfig": {"VpcId": "vpc-001", "SubnetIds": ["subnet-001"]},
        "Environment": {"Variables": {"API_KEY": "dummy-secret"}},
        "Role": "arn:iam:example-role"
    }
    result = ComputeCollector(MagicMock(), client, TAGS, tagging).collect_functions()
    assert result == [{
        "FunctionArn": "arn:lambda:001",
        "FunctionName": "test-function",
        "Runtime": "python3.12",
        "VpcConfig": {"VpcId": "vpc-001", "SubnetIds": ["subnet-001"]},
        "Tags": TAGS
    }]


def test_rds_sensitive_fields():
    rds = MagicMock()
    rds.get_paginator.return_value.paginate.return_value = [
        {"DBInstances": [{
            "DBInstanceArn": "arn:rds:001",
            "DBInstanceIdentifier": "db-001",
            "Engine": "mysql",
            "DBSubnetGroup": {"VpcId": "vpc-001"},
            "MasterUsername": "dummy-user",
            "MasterUserSecret": {"SecretArn": "arn:secret:dummy"},
            "Endpoint": {"Address": "db.example", "Port": 3306},
            "DBName": "dummy-db"
        }]}
    ]
    rds.list_tags_for_resource.return_value = {
        "TagList": [{"Key": key, "Value": value} for key, value in TAGS.items()]
    }
    result = DatabaseCollector(rds, TAGS).collect_db_instances()
    assert result == [{
        "DBInstanceArn": "arn:rds:001",
        "DBInstanceIdentifier": "db-001",
        "Engine": "mysql",
        "DBSubnetGroup": {"VpcId": "vpc-001"},
        "Tags": TAGS
    }]

