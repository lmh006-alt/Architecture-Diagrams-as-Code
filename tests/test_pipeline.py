from unittest.mock import MagicMock, patch

import pytest

from aws_diagram.pipeline import ArchitecturePipeline


@pytest.fixture
def pipeline(tmp_path):
    config = {
        "aws": {
            "region": "us-east-1",
            "tags": {"Project": "ArchitectureDiagramsAsCode"},
            "resource_types": ["vpc"]
        },
        "output": {
            "directory": str(tmp_path),
            "diagram_format": "png"
        },
        "storage": {
            "bucket": "test-bucket",
            "prefix": "architecture"
        }
    }

    return ArchitecturePipeline(config)


@pytest.fixture
def snapshot():
    return {
        "schema_version": "1.0",
        "created_at": "2026-12-18T00:00:00+00:00",
        "summary": {
            "total_resources": 1,
            "total_relationships": 0
        },
        "resources": [
            {
                "id": "vpc-001",
                "name": "test-vpc",
                "type": "vpc",
                "region": "us-east-1",
                "tags": {},
                "properties": {}
            }
        ],
        "relationships": []
    }


@pytest.fixture
def storage():
    with patch("aws_diagram.pipeline.S3Storage") as mock:
        client = mock.return_value

        client.check_versioning.return_value = "Enabled"
        client.save_baseline.return_value = True
        client.save_results.return_value = {
            "history_prefix": "architecture/history/test-run"
        }

        yield client


@pytest.fixture
def diagram_path(tmp_path):
    path = tmp_path / "architecture.png"
    path.write_bytes(b"mock diagram")
    return path


def test_pipeline_local_mode(pipeline, snapshot, diagram_path):
    pipeline.collect_resources = MagicMock(return_value={})
    pipeline.build_graph = MagicMock()
    pipeline.generate_diagram = MagicMock(return_value=diagram_path)
    pipeline.create_current_snapshot = MagicMock(return_value=snapshot)

    with patch("aws_diagram.pipeline.S3Storage") as mock_storage:
        pipeline.run(upload=False)

        pipeline.collect_resources.assert_called_once()
        pipeline.build_graph.assert_called_once_with({})
        pipeline.generate_diagram.assert_called_once_with(
            pipeline.build_graph.return_value
        )
        pipeline.create_current_snapshot.assert_called_once_with(
            pipeline.build_graph.return_value
        )

        mock_storage.assert_not_called()


def test_pipeline_initialize_baseline(
    pipeline, storage, snapshot, diagram_path
):
    storage.get_baseline.side_effect = [None, snapshot]
    storage.get_previous.return_value = None

    pipeline.store_results(
        diagram_path, snapshot, init_baseline=True
    )

    storage.save_baseline.assert_called_once_with(snapshot)
    storage.save_results.assert_called_once()

    report = storage.save_results.call_args.args[2]

    assert report["baseline_comparison"]["summary"]["unchanged"] == 1
    assert report["previous_comparison"]["summary"]["unchanged"] == 1

    assert (pipeline.output_dir / "comparison_report.json").is_file()


def test_pipeline_existing_snapshots(
    pipeline, storage, snapshot, diagram_path
):
    storage.get_baseline.return_value = snapshot
    storage.get_previous.return_value = snapshot

    pipeline.store_results(
        diagram_path, snapshot, init_baseline=False
    )

    storage.save_baseline.assert_not_called()
    storage.save_results.assert_called_once()

    report = storage.save_results.call_args.args[2]

    for key in ("baseline_comparison", "previous_comparison"):
        summary = report[key]["summary"]

        assert summary["added"] == 0
        assert summary["removed"] == 0
        assert summary["modified"] == 0
        assert summary["unchanged"] == 1


def test_pipeline_versioning_disabled(
    pipeline, storage, snapshot, diagram_path
):
    storage.check_versioning.return_value = "Disabled"

    with pytest.raises(RuntimeError, match="versioning"):
        pipeline.store_results(
            diagram_path, snapshot, init_baseline=False
        )

    storage.get_baseline.assert_not_called()
    storage.save_baseline.assert_not_called()
    storage.save_results.assert_not_called()


def test_pipeline_missing_baseline(
    pipeline, storage, snapshot, diagram_path
):
    storage.get_baseline.return_value = None

    with pytest.raises(RuntimeError, match="Baseline not found"):
        pipeline.store_results(
            diagram_path, snapshot, init_baseline=False
        )

    storage.save_baseline.assert_not_called()
    storage.save_results.assert_not_called()