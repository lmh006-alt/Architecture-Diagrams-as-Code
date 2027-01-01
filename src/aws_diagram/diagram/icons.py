"""AWS icon classes and source files shared by both renderers."""

from pathlib import Path

import diagrams

from diagrams.aws.network import (
    VPC,
    PublicSubnet,
    PrivateSubnet,
    InternetGateway,
    RouteTable,
    ALB,
)

from diagrams.aws.compute import EC2, Lambda
from diagrams.aws.database import RDS
from diagrams.aws.storage import S3
from diagrams.aws.general import General

ICON_MAPPING = {
    "vpc": VPC,
    "subnet": PrivateSubnet,
    "public_subnet": PublicSubnet,
    "private_subnet": PrivateSubnet,
    "unknown_subnet": General,
    "internet_gateway": InternetGateway,
    "route_table": RouteTable,
    "ec2": EC2,
    "alb": ALB,
    "rds": RDS,
    "lambda": Lambda,
    "s3": S3,
    "az": General,
    "region": General,
    "other": General,
}


def icon_paths():
    root = Path(diagrams.__file__).parent.parent
    for key, icon in ICON_MAPPING.items():
        yield key, root / icon._icon_dir / icon._icon
