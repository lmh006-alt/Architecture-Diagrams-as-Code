import json
from io import BytesIO
from unittest.mock import Mock

from botocore.exceptions import ClientError

from aws_diagram.storage import S3Storage


def make_storage():
    client = Mock()

    storage = S3Storage(
        bucket_name="test-diagram-bucket",
        client=client
    )

    return storage, client


def test_upload_file(tmp_path):
    storage, client = make_storage()

    file_path = tmp_path / "architecture.png"
    file_path.write_bytes(b"test-image")

    result = storage.upload_file(
        file_path,
        "latest/architecture.png"
    )

    client.upload_file.assert_called_once_with(
        str(file_path),
        "test-diagram-bucket",
        "latest/architecture.png",
        ExtraArgs={"ContentType": "image/png"}
    )

    assert result == (
        "s3://test-diagram-bucket/latest/architecture.png"
    )


def test_upload_json():
    storage, client = make_storage()

    data = {"total_resources": 10}

    storage.upload_json(
        data,
        "latest/snapshot.json"
    )

    arguments = client.put_object.call_args.kwargs

    assert arguments["Bucket"] == "test-diagram-bucket"
    assert arguments["Key"] == "latest/snapshot.json"
    assert arguments["ContentType"] == "application/json"

    assert json.loads(arguments["Body"]) == data


def test_download_json():
    storage, client = make_storage()

    data = {"total_resources": 10}

    client.get_object.return_value = {
        "Body": BytesIO(
            json.dumps(data).encode("utf-8")
        )
    }

    result = storage.download_json(
        "latest/snapshot.json"
    )

    assert result == data


def test_download_missing_json():
    storage, client = make_storage()

    client.get_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "NoSuchKey",
                "Message": "Object does not exist"
            }
        },
        "GetObject"
    )

    assert storage.download_json(
        "latest/snapshot.json"
    ) is None


def test_get_baseline():
    storage, client = make_storage()

    client.get_object.return_value = {
        "Body": BytesIO(b'{"baseline": true}')
    }

    assert storage.get_baseline() == {
        "baseline": True
    }

    client.get_object.assert_called_once_with(
        Bucket="test-diagram-bucket",
        Key="baseline/snapshot.json"
    )


def test_get_previous():
    storage, client = make_storage()

    client.get_object.return_value = {
        "Body": BytesIO(b'{"previous": true}')
    }

    assert storage.get_previous() == {
        "previous": True
    }

    client.get_object.assert_called_once_with(
        Bucket="test-diagram-bucket",
        Key="latest/snapshot.json"
    )


def test_save_baseline():
    storage, client = make_storage()

    snapshot = {"resources": []}

    assert storage.save_baseline(snapshot) is True

    arguments = client.put_object.call_args.kwargs

    assert arguments["Key"] == "baseline/snapshot.json"
    assert arguments["IfNoneMatch"] == "*"

    assert json.loads(arguments["Body"]) == snapshot


def test_baseline_not_overwritten():
    storage, client = make_storage()

    client.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "PreconditionFailed",
                "Message": "Baseline already exists"
            }
        },
        "PutObject"
    )

    assert storage.save_baseline(
        {"resources": []}
    ) is False


def test_versioning_enabled():
    storage, client = make_storage()

    client.get_bucket_versioning.return_value = {
        "Status": "Enabled"
    }

    assert storage.check_versioning() == "Enabled"


def test_versioning_disabled():
    storage, client = make_storage()

    client.get_bucket_versioning.return_value = {}

    assert storage.check_versioning() == "Disabled"


def test_save_results(tmp_path):
    storage, client = make_storage()

    diagram_path = tmp_path / "architecture.png"
    diagram_path.write_bytes(b"test-image")

    snapshot = {
        "resources": [],
        "relationships": []
    }

    report = {
        "summary": {
            "added": 0,
            "removed": 0,
            "modified": 0
        }
    }

    result = storage.save_results(
        diagram_path,
        snapshot,
        report
    )

    history_prefix = result["history_prefix"]

    assert result["bucket"] == "test-diagram-bucket"
    assert result["latest_prefix"] == "latest"
    assert history_prefix.startswith("history/")

    assert client.upload_file.call_count == 2
    assert client.put_object.call_count == 4

    uploaded_files = {
        call.args[2]
        for call in client.upload_file.call_args_list
    }

    assert uploaded_files == {
        f"{history_prefix}/architecture.png",
        "latest/architecture.png"
    }

    uploaded_json = {
        call.kwargs["Key"]
        for call in client.put_object.call_args_list
    }

    assert uploaded_json == {
        f"{history_prefix}/snapshot.json",
        f"{history_prefix}/comparison_report.json",
        "latest/snapshot.json",
        "latest/comparison_report.json"
    }

    assert client.put_object.call_args.kwargs["Key"] == (
        "latest/snapshot.json"
    )
def test_storage_prefix():
    client = Mock()

    storage = S3Storage(
        bucket_name="test-diagram-bucket",
        client=client,
        prefix="test-trung"
    )

    assert storage.make_key(
        "latest/snapshot.json"
    ) == "test-trung/latest/snapshot.json"


def test_upload_json_with_prefix():
    client = Mock()

    storage = S3Storage(
        bucket_name="test-diagram-bucket",
        client=client,
        prefix="test-trung"
    )

    storage.upload_json(
        {"resources": []},
        "latest/snapshot.json"
    )

    assert client.put_object.call_args.kwargs["Key"] == (
        "test-trung/latest/snapshot.json"
    )


def test_download_json_with_prefix():
    client = Mock()

    storage = S3Storage(
        bucket_name="test-diagram-bucket",
        client=client,
        prefix="test-trung"
    )

    client.get_object.return_value = {
        "Body": BytesIO(b'{"resources": []}')
    }

    result = storage.get_previous()

    assert result == {"resources": []}

    client.get_object.assert_called_once_with(
        Bucket="test-diagram-bucket",
        Key="test-trung/latest/snapshot.json"
    )