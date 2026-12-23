from copy import deepcopy
from unittest.mock import patch

import pytest
from botocore.exceptions import ClientError

from lambda_function import (
    lambda_handler,
    configure_graphviz,
    BASE_DIR,
)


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
                "Owner": "LeMinhHoang",
            },
        },
    },
}


@patch("lambda_function.ArchitecturePipeline")
def test_empty_event(mock_pipeline):
    result = lambda_handler({}, None)

    assert result == {"status": "skipped"}
    mock_pipeline.assert_not_called()


@patch("lambda_function.ArchitecturePipeline")
def test_missing_detail(mock_pipeline):
    event = deepcopy(VALID_EVENT)
    del event["detail"]

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }

    mock_pipeline.assert_not_called()


@patch("lambda_function.S3Storage")
@patch("lambda_function.ArchitecturePipeline")
def test_missing_resource_id(mock_pipeline, mock_storage):
    event = deepcopy(VALID_EVENT)

    item = event["detail"]["configurationItem"]
    item.pop("resourceId")
    item.pop("tags")

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }

    mock_storage.assert_not_called()
    mock_pipeline.assert_not_called()


@patch("lambda_function.S3Storage")
@patch("lambda_function.ArchitecturePipeline")
def test_missing_configuration_item(
    mock_pipeline, mock_storage
):
    event = deepcopy(VALID_EVENT)
    del event["detail"]["configurationItem"]

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }

    mock_storage.assert_not_called()
    mock_pipeline.assert_not_called()


@patch("lambda_function.S3Storage")
@patch("lambda_function.ArchitecturePipeline")
def test_s3_access_denied(mock_pipeline, mock_storage):
    event = deepcopy(VALID_EVENT)
    event["detail"]["configurationItem"].pop("tags")

    mock_storage.return_value.get_previous.side_effect = (
        ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access Denied",
                }
            },
            "GetObject",
        )
    )

    with pytest.raises(ClientError, match="AccessDenied"):
        lambda_handler(event, None)

    mock_pipeline.assert_not_called()


@patch("lambda_function.load_config")
@patch("lambda_function.ArchitecturePipeline")
def test_missing_config_file(mock_pipeline, mock_config):
    mock_config.side_effect = FileNotFoundError(
        "Configuration file not found"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Configuration file not found",
    ):
        lambda_handler(deepcopy(VALID_EVENT), None)

    mock_pipeline.assert_not_called()


def test_graphviz_local_environment(monkeypatch):
    monkeypatch.delenv(
        "AWS_LAMBDA_FUNCTION_NAME", raising=False
    )
    monkeypatch.setenv("PATH", "original-path")

    configure_graphviz()

    import os

    assert os.environ["PATH"] == "original-path"


def test_graphviz_lambda_environment(monkeypatch):
    monkeypatch.setenv(
        "AWS_LAMBDA_FUNCTION_NAME", "test-lambda"
    )
    monkeypatch.setenv("PATH", "original-path")
    monkeypatch.setenv("LD_LIBRARY_PATH", "original-lib")

    configure_graphviz()

    import os

    assert os.environ["PATH"] == (
        f"{BASE_DIR / 'bin'}:original-path"
    )

    assert os.environ["LD_LIBRARY_PATH"] == (
        f"{BASE_DIR / 'lib'}:original-lib"
    )

    assert os.environ["GV_PLUGIN_PATH"] == str(
        BASE_DIR / "lib" / "graphviz"
    )


@patch("lambda_function.ArchitecturePipeline")
def test_null_detail(mock_pipeline):
    event = deepcopy(VALID_EVENT)
    event["detail"] = None

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }

    mock_pipeline.assert_not_called()


@patch("lambda_function.ArchitecturePipeline")
def test_null_configuration_item(mock_pipeline):
    event = deepcopy(VALID_EVENT)
    event["detail"]["configurationItem"] = None

    assert lambda_handler(event, None) == {
        "status": "skipped"
    }

    mock_pipeline.assert_not_called()
