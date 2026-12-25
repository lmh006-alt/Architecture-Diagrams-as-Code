from copy import deepcopy
from unittest.mock import patch

import pytest

from lambda_function import lambda_handler


VALID_EVENT = {
    "source": "aws.config",
    "detail-type": "Config Configuration Item Change",
    "detail": {
        "messageType": "ConfigurationItemChangeNotification",
        "configurationItem": {
            "resourceType": "AWS::EC2::Instance",
            "resourceId": "i-test123",
            "tags": {
                "Project": "ArchitectureDiagramsAsCode",
                "Owner": "LeMinhHoang"
            }
        }
    }
}


def test_skip_unsupported_source():
    event = deepcopy(VALID_EVENT)
    event["source"] = "aws.ec2"

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }


def test_skip_unsupported_event_type():
    event = deepcopy(VALID_EVENT)
    event["detail-type"] = "Invalid Event"

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }


def test_skip_unsupported_message_type():
    event = deepcopy(VALID_EVENT)
    event["detail"]["messageType"] = "InvalidMessage"

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }


@patch("lambda_function.S3Storage")
def test_skip_unrelated_resource(mock_storage):
    event = deepcopy(VALID_EVENT)

    event["detail"]["configurationItem"]["tags"] = {
        "Project": "OtherProject"
    }

    mock_storage.return_value.get_previous.return_value = {
        "resources": []
    }

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }


@patch("lambda_function.S3Storage")
def test_skip_missing_tags(mock_storage):
    event = deepcopy(VALID_EVENT)

    del event["detail"]["configurationItem"]["tags"]

    mock_storage.return_value.get_previous.return_value = {
        "resources": []
    }

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }


@patch("lambda_function.TemporaryDirectory")
@patch("lambda_function.ArchitecturePipeline")
def test_valid_event_runs_pipeline(mock_pipeline, mock_temp):
    mock_temp.return_value.__enter__.return_value = (
        "/tmp/architecture-test"
    )

    result = lambda_handler(deepcopy(VALID_EVENT), None)

    mock_pipeline.assert_called_once()

    mock_pipeline.return_value.run.assert_called_once_with(
        upload=True,
        init_baseline=False
    )

    config = mock_pipeline.call_args.args[0]

    assert config["output"]["directory"] == (
        "/tmp/architecture-test"
    )

    assert result["status"] == "success"
    assert result["resource_id"] == "i-test123"


@patch("lambda_function.TemporaryDirectory")
@patch("lambda_function.ArchitecturePipeline")
def test_pipeline_failure(mock_pipeline, mock_temp):
    mock_temp.return_value.__enter__.return_value = (
        "/tmp/architecture-test"
    )

    mock_pipeline.return_value.run.side_effect = (
        RuntimeError("Pipeline failed")
    )

    with pytest.raises(RuntimeError, match="Pipeline failed"):
        lambda_handler(deepcopy(VALID_EVENT), None)


@patch("lambda_function.TemporaryDirectory")
@patch("lambda_function.ArchitecturePipeline")
@patch("lambda_function.S3Storage")
def test_deleted_resource_in_previous_snapshot(
    mock_storage,
    mock_pipeline,
    mock_temp
):
    event = deepcopy(VALID_EVENT)

    item = event["detail"]["configurationItem"]
    item["configurationItemStatus"] = "ResourceDeleted"
    item.pop("tags")

    mock_storage.return_value.get_previous.return_value = {
        "resources": [
            {"id": "i-test123"}
        ]
    }

    mock_temp.return_value.__enter__.return_value = (
        "/tmp/architecture-test"
    )

    result = lambda_handler(event, None)

    assert result["status"] == "success"

    mock_pipeline.return_value.run.assert_called_once_with(
        upload=True,
        init_baseline=False
    )


@patch("lambda_function.TemporaryDirectory")
@patch("lambda_function.ArchitecturePipeline")
@patch("lambda_function.S3Storage")
def test_fallback_to_baseline(
    mock_storage,
    mock_pipeline,
    mock_temp
):
    event = deepcopy(VALID_EVENT)

    del event["detail"]["configurationItem"]["tags"]

    mock_storage.return_value.get_previous.return_value = None

    mock_storage.return_value.get_baseline.return_value = {
        "resources": [
            {"id": "i-test123"}
        ]
    }

    mock_temp.return_value.__enter__.return_value = (
        "/tmp/architecture-test"
    )

    result = lambda_handler(event, None)

    assert result["status"] == "success"

    mock_storage.return_value.get_baseline.assert_called_once()


@patch("lambda_function.S3Storage")
def test_skip_when_no_snapshots(mock_storage):
    event = deepcopy(VALID_EVENT)

    del event["detail"]["configurationItem"]["tags"]

    mock_storage.return_value.get_previous.return_value = None
    mock_storage.return_value.get_baseline.return_value = None

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }