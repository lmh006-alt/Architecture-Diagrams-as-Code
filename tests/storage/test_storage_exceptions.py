import json
from io import BytesIO
from unittest.mock import Mock

import pytest
from botocore.exceptions import ClientError

from aws_diagram.storage.storage import S3Storage


@pytest.fixture
def storage_client():
    client = Mock()

    storage = S3Storage(
        bucket_name="test-diagram-bucket",
        client=client,
        prefix="architecture",
    )

    return storage, client


def make_client_error(code, operation):
    return ClientError(
        {
            "Error": {
                "Code": code,
                "Message": code,
            }
        },
        operation,
    )


def test_download_access_denied(storage_client):
    storage, client = storage_client

    client.get_object.side_effect = make_client_error(
        "AccessDenied", "GetObject"
    )

    with pytest.raises(ClientError, match="AccessDenied"):
        storage.get_previous()


def test_download_corrupted_json(storage_client):
    storage, client = storage_client

    client.get_object.return_value = {
        "Body": BytesIO(b'{"resources": invalid}')
    }

    with pytest.raises(json.JSONDecodeError):
        storage.get_previous()


def test_download_invalid_encoding(storage_client):
    storage, client = storage_client

    client.get_object.return_value = {
        "Body": BytesIO(b"\xff\xfe")
    }

    with pytest.raises(UnicodeDecodeError):
        storage.get_previous()


def test_baseline_access_denied(storage_client):
    storage, client = storage_client

    client.put_object.side_effect = make_client_error(
        "AccessDenied", "PutObject"
    )

    with pytest.raises(ClientError, match="AccessDenied"):
        storage.save_baseline({"resources": []})


def test_versioning_suspended(storage_client):
    storage, client = storage_client

    client.get_bucket_versioning.return_value = {
        "Status": "Suspended"
    }

    assert storage.check_versioning() == "Suspended"


def test_versioning_access_denied(storage_client):
    storage, client = storage_client

    client.get_bucket_versioning.side_effect = (
        make_client_error(
            "AccessDenied", "GetBucketVersioning"
        )
    )

    with pytest.raises(ClientError, match="AccessDenied"):
        storage.check_versioning()


def test_history_diagram_upload_failure(
    storage_client, tmp_path
):
    storage, client = storage_client

    diagram = tmp_path / "architecture.png"
    diagram.write_bytes(b"test-image")

    client.upload_file.side_effect = make_client_error(
        "AccessDenied", "PutObject"
    )

    with pytest.raises(ClientError, match="AccessDenied"):
        storage.save_results(
            diagram,
            {"resources": []},
            {"modified": 0},
        )

    client.upload_file.assert_called_once()
    client.put_object.assert_not_called()


def test_history_json_upload_failure(
    storage_client, tmp_path
):
    storage, client = storage_client

    diagram = tmp_path / "architecture.png"
    diagram.write_bytes(b"test-image")

    client.put_object.side_effect = make_client_error(
        "ServiceUnavailable", "PutObject"
    )

    with pytest.raises(
        ClientError, match="ServiceUnavailable"
    ):
        storage.save_results(
            diagram,
            {"resources": []},
            {"modified": 0},
        )

    client.upload_file.assert_called_once()
    client.put_object.assert_called_once()

    key = client.put_object.call_args.kwargs["Key"]

    assert key.startswith("architecture/history/")
    assert key.endswith("/snapshot.json")


def test_latest_report_upload_failure(
    storage_client, tmp_path
):
    storage, client = storage_client

    diagram = tmp_path / "architecture.png"
    diagram.write_bytes(b"test-image")

    client.put_object.side_effect = [
        {},
        {},
        make_client_error(
            "ServiceUnavailable", "PutObject"
        ),
    ]

    with pytest.raises(
        ClientError, match="ServiceUnavailable"
    ):
        storage.save_results(
            diagram,
            {"resources": []},
            {"modified": 0},
        )

    attempted_keys = [
        call.kwargs["Key"]
        for call in client.put_object.call_args_list
    ]

    assert "architecture/latest/snapshot.json" not in (
        attempted_keys
    )

    assert attempted_keys[-1] == (
        "architecture/latest/comparison_report.json"
    )


def test_both_diagrams_in_history_and_latest(storage_client, tmp_path):
    storage, client = storage_client
    client.get_object.side_effect = make_client_error("NoSuchKey", "GetObject")
    png = tmp_path / "architecture.png"
    html = tmp_path / "architecture.html"
    png.touch()
    html.touch()

    result = storage.save_results(png, {}, {}, html_path=html)

    prefixes = [result["history_prefix"], "architecture/latest"]
    uploads = client.upload_file.call_args_list
    assert [call.args[2] for call in uploads] == [
        f"{prefix}/{path.name}" for prefix in prefixes for path in (png, html)
    ]
    for call in uploads[1::2]:
        assert call.kwargs["ExtraArgs"]["ContentType"] == "text/html; charset=utf-8"
    assert [call.kwargs["Key"] for call in client.put_object.call_args_list] == [
        f"{prefixes[0]}/snapshot.json",
        f"{prefixes[0]}/comparison_report.json",
        "architecture/latest/comparison_report.json",
        "architecture/latest/snapshot.json",
    ]


def test_restore_previous_latest_on_snapshot_failure(storage_client, tmp_path):
    storage, client = storage_client
    png = tmp_path / "architecture.png"
    html = tmp_path / "architecture.html"
    png.touch()
    html.touch()
    previous = {
        "architecture/latest/architecture.png": b"old png",
        "architecture/latest/architecture.html": b"old html",
        "architecture/latest/comparison_report.json": b"{}",
    }
    client.get_object.side_effect = lambda Bucket, Key: {"Body": BytesIO(previous[Key])}
    client.put_object.side_effect = [
        {}, {}, {}, make_client_error("AccessDenied", "PutObject"), {}, {}, {}
    ]

    with pytest.raises(ClientError, match="AccessDenied"):
        storage.save_results(png, {}, {}, html_path=html)

    restored = client.put_object.call_args_list[4:]
    assert {call.kwargs["Key"]: call.kwargs["Body"] for call in restored} == previous
