import logging
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from aws_diagram.config import load_config
from aws_diagram.pipeline import ArchitecturePipeline
from aws_diagram.storage.storage import S3Storage


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

BASE_DIR = Path(__file__).resolve().parent


def configure_graphviz():
    if not os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return

    os.environ["PATH"] = (
        f"{BASE_DIR / 'bin'}:"
        + os.environ.get("PATH", "")
    )

    os.environ["LD_LIBRARY_PATH"] = (
        f"{BASE_DIR / 'lib'}:"
        + os.environ.get("LD_LIBRARY_PATH", "")
    )

    os.environ["GV_PLUGIN_PATH"] = str(
        BASE_DIR / "lib" / "graphviz"
    )


def belongs_to_project(item, config):
    tags = item.get("tags") or {}
    expected_tags = config["aws"]["tags"]

    if all(
        tags.get(key) == value
        for key, value in expected_tags.items()
    ):
        return True

    resource_id = item.get("resourceId")

    if not resource_id:
        return False

    storage_config = config["storage"]

    storage = S3Storage(
        bucket_name=storage_config["bucket"],
        region=config["aws"]["region"],
        prefix=storage_config.get(
            "prefix", "architecture"
        )
    )

    previous = storage.get_previous()

    if previous is None:
        previous = storage.get_baseline()

    if previous is None:
        return False

    return any(
        resource.get("id") == resource_id
        for resource in previous.get("resources", [])
    )


def lambda_handler(event, context):
    logger.info(
        "Received event ID: %s",
        event.get("id")
    )

    config = load_config(
        BASE_DIR / "config" / "settings.yaml"
    )

    if event.get("source") != "aws.config":
        logger.info("Skipped: unsupported event source")
        return {"status": "skipped"}

    if event.get("detail-type") != "Config Configuration Item Change":
        logger.info("Skipped: unsupported event type")
        return {"status": "skipped"}

    detail = event.get("detail", {})

    if not isinstance(detail, dict):
        logger.warning("Skipped: invalid event detail")
        return {"status": "skipped"}

    if detail.get("messageType") != "ConfigurationItemChangeNotification":
        logger.info("Skipped: unsupported message type")
        return {"status": "skipped"}

    item = detail.get("configurationItem", {})

    if not isinstance(item, dict):
        logger.warning(
            "Skipped: invalid configuration item"
        )
        return {"status": "skipped"}

    try:
        if not belongs_to_project(item, config):
            logger.info(
                "Skipped: resource outside project scope"
            )
            return {"status": "skipped"}

        configure_graphviz()

        logger.info(
            "Processing resource: %s (%s)",
            item.get("resourceId"),
            item.get("resourceType")
        )

        with TemporaryDirectory(
            prefix="architecture-",
            dir="/tmp"
        ) as output_dir:

            config["output"]["directory"] = output_dir

            pipeline = ArchitecturePipeline(config)

            pipeline.run(
                upload=True,
                init_baseline=False
            )

        logger.info(
            "Architecture pipeline completed successfully"
        )

        return {
            "status": "success",
            "resource_id": item.get("resourceId"),
            "resource_type": item.get("resourceType")
        }

    except Exception:
        logger.exception("Architecture pipeline failed")
        raise
