from unittest.mock import patch

import pytest
from botocore.exceptions import ClientError

from aws_diagram.pipeline import ArchitecturePipeline


@pytest.fixture
def pipeline(tmp_path):
    config = {
        "aws": {
            "region": "us-east-1",
            "tags": {
                "Project": "ArchitectureDiagramsAsCode"
            },
            "resource_types": ["vpc"],
        },
        "output": {
            "directory": str(tmp_path),
            "diagram_format": "png",
        },
        "storage": {
            "bucket": "test-bucket",
            "prefix": "architecture",
        },
    }

    return ArchitecturePipeline(config)


STAGES = [
    "collect_resources",
    "build_graph",
    "generate_diagram",
    "create_current_snapshot",
    "store_results",
]


@pytest.mark.parametrize("failed_stage", STAGES)
def test_pipeline_stops_after_failure(
    pipeline, failed_stage
):
    with (
        patch.object(pipeline, "collect_resources") as collect,
        patch.object(pipeline, "build_graph") as build,
        patch.object(pipeline, "generate_diagram") as generate,
        patch.object(pipeline, "create_current_snapshot") as snapshot,
        patch.object(pipeline, "store_results") as store,
    ):
        mocks = {
            "collect_resources": collect,
            "build_graph": build,
            "generate_diagram": generate,
            "create_current_snapshot": snapshot,
            "store_results": store,
        }

        mocks[failed_stage].side_effect = RuntimeError(
            f"Failure in {failed_stage}"
        )

        with pytest.raises(
            RuntimeError,
            match=f"Failure in {failed_stage}",
        ):
            pipeline.run(upload=True)

        failed_index = STAGES.index(failed_stage)

        for stage in STAGES[:failed_index + 1]:
            mocks[stage].assert_called_once()

        for stage in STAGES[failed_index + 1:]:
            mocks[stage].assert_not_called()


def test_suspended_versioning_blocks_upload(pipeline):
    with patch("aws_diagram.pipeline.S3Storage") as storage:
        client = storage.return_value
        client.check_versioning.return_value = "Suspended"

        with pytest.raises(
            RuntimeError,
            match="S3 versioning must be enabled",
        ):
            pipeline.store_results(
                pipeline.output_dir / "architecture.png",
                {"resources": []},
                init_baseline=False,
            )

        client.get_baseline.assert_not_called()
        client.save_baseline.assert_not_called()
        client.save_results.assert_not_called()


def test_baseline_access_denied_blocks_upload(pipeline):
    with patch("aws_diagram.pipeline.S3Storage") as storage:
        client = storage.return_value
        client.check_versioning.return_value = "Enabled"

        client.get_baseline.side_effect = ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access Denied",
                }
            },
            "GetObject",
        )

        with pytest.raises(
            ClientError, match="AccessDenied"
        ):
            pipeline.store_results(
                pipeline.output_dir / "architecture.png",
                {"resources": []},
                init_baseline=False,
            )

        client.get_previous.assert_not_called()
        client.save_baseline.assert_not_called()
        client.save_results.assert_not_called()


def test_missing_baseline_does_not_create_automatically(
    pipeline,
):
    with patch("aws_diagram.pipeline.S3Storage") as storage:
        client = storage.return_value
        client.check_versioning.return_value = "Enabled"
        client.get_baseline.return_value = None

        with pytest.raises(
            RuntimeError,
            match="Baseline not found",
        ):
            pipeline.store_results(
                pipeline.output_dir / "architecture.png",
                {"resources": []},
                init_baseline=False,
            )

        client.save_baseline.assert_not_called()
        client.get_previous.assert_not_called()
        client.save_results.assert_not_called()
