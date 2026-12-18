from pathlib import Path
from typing import Any

import yaml


SUPPORTED_REGIONS = {
    "us-east-1",
    "us-west-2"
}

SUPPORTED_RESOURCE_TYPES = {
    "vpc",
    "subnet",
    "internet_gateway",
    "route_table",
    "s3",
    "ec2",
    "alb",
    "rds",
    "lambda"
}

SUPPORTED_FORMATS = {
    "png",
    "svg",
    "pdf"
}


def validate_config(config: dict[str, Any]) -> None:

    aws = config.get("aws")
    output = config.get("output")

    if not isinstance(aws, dict):
        raise ValueError("Missing or invalid aws configuration")

    if not isinstance(output, dict):
        raise ValueError("Missing or invalid output configuration")

    region = aws.get("region")

    if region not in SUPPORTED_REGIONS:
        raise ValueError(f"Unsupported AWS region: {region}")

    tags = aws.get("tags")

    if not isinstance(tags, dict) or not tags:
        raise ValueError("AWS tags must be a non-empty dictionary")

    for key, value in tags.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError("Tag keys and values must be strings")

    resource_types = aws.get("resource_types")

    if not isinstance(resource_types, list) or not resource_types:
        raise ValueError("resource_types must be a non-empty list")

    for resource_type in resource_types:
        if resource_type not in SUPPORTED_RESOURCE_TYPES:
            raise ValueError(
                f"Unsupported resource type: {resource_type}"
            )

    directory = output.get("directory")

    if not isinstance(directory, str) or not directory.strip():
        raise ValueError("Invalid output directory")

    diagram_format = output.get("diagram_format")

    if diagram_format not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported diagram format: {diagram_format}"
        )


def load_config(
    path: str | Path = "config/settings.yaml"
) -> dict[str, Any]:

    config_path = Path(path)

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid configuration file")

    validate_config(config)

    return config