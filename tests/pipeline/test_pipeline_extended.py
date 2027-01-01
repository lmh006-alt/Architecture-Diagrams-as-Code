from types import SimpleNamespace
from unittest.mock import patch

import pytest

from aws_diagram.pipeline import ArchitecturePipeline


@pytest.fixture
def pipeline(tmp_path):
    config = {
        "aws": {
            "region": "us-east-1",
            "tags": {"Project": "ArchitectureDiagramsAsCode"},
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


def test_collect_resources(pipeline):
    inventory = {"vpcs": []}

    with patch(
        "aws_diagram.pipeline.InventoryCollector"
    ) as collector:
        collector.return_value.collect.return_value = inventory

        result = pipeline.collect_resources()

        collector.assert_called_once_with(
            region=pipeline.region,
            tags=pipeline.tags,
        )

        assert result == inventory
        assert (pipeline.output_dir / "inventory.json").is_file()


def test_build_graph(pipeline):
    resource = SimpleNamespace(type="vpc")
    graph = SimpleNamespace(relationships=[])

    with (
        patch("aws_diagram.pipeline.ResourceNormalizer") as normalizer,
        patch("aws_diagram.pipeline.GraphBuilder") as builder,
        patch("aws_diagram.pipeline.save_json") as save_json,
    ):
        normalizer.return_value.normalize.return_value = [resource]
        builder.return_value.build.return_value = graph

        result = pipeline.build_graph({})

        assert result is graph
        builder.assert_called_once_with([resource])
        assert save_json.call_count == 2


def test_build_graph_no_matching_resources(pipeline):
    resource = SimpleNamespace(type="ec2")

    with patch(
        "aws_diagram.pipeline.ResourceNormalizer"
    ) as normalizer:
        normalizer.return_value.normalize.return_value = [resource]

        with pytest.raises(
            RuntimeError, match="No matching resources"
        ):
            pipeline.build_graph({})


def test_generate_diagram(pipeline):
    path = pipeline.output_dir / "architecture.png"
    path.write_bytes(b"mock diagram")

    with patch(
        "aws_diagram.pipeline.DiagramGenerator"
    ) as generator:
        generator.return_value.generate.return_value = str(path)

        result = pipeline.generate_diagram(object())

        assert result == path
        assert result.is_file()


def test_generate_diagram_missing_file(pipeline):
    path = pipeline.output_dir / "missing.png"

    with patch(
        "aws_diagram.pipeline.DiagramGenerator"
    ) as generator:
        generator.return_value.generate.return_value = str(path)

        with pytest.raises(FileNotFoundError):
            pipeline.generate_diagram(object())


def test_create_current_snapshot(pipeline):
    graph = object()
    snapshot = {"resources": [], "relationships": []}

    with (
        patch(
            "aws_diagram.pipeline.create_snapshot",
            return_value=snapshot,
        ) as create,
        patch("aws_diagram.pipeline.save_snapshot") as save,
    ):
        result = pipeline.create_current_snapshot(graph)

        assert result == snapshot
        create.assert_called_once_with(graph)
        save.assert_called_once_with(
            snapshot,
            pipeline.output_dir / "snapshot.json",
        )


def test_baseline_initialization_requires_upload(pipeline):
    with pytest.raises(
        ValueError, match="Baseline initialization requires upload"
    ):
        pipeline.run(upload=False, init_baseline=True)


def test_upload_requires_bucket(pipeline):
    pipeline.storage_config = {}

    with pytest.raises(
        ValueError, match="Missing S3 bucket configuration"
    ):
        pipeline.run(upload=True)


def test_upload_requires_png(pipeline):
    pipeline.diagram_format = "svg"

    with pytest.raises(
        ValueError, match="S3 storage requires PNG format"
    ):
        pipeline.run(upload=True)


def test_baseline_initialization_failure(pipeline):
    snapshot = {"resources": [], "relationships": []}
    path = pipeline.output_dir / "architecture.png"

    with patch("aws_diagram.pipeline.S3Storage") as storage:
        client = storage.return_value
        client.check_versioning.return_value = "Enabled"
        client.get_baseline.return_value = None

        with pytest.raises(
            RuntimeError, match="Unable to load baseline"
        ):
            pipeline.store_results(
                path, snapshot, init_baseline=True
            )

        client.save_baseline.assert_called_once_with(snapshot)
        client.save_results.assert_not_called()


def test_pipeline_upload_mode(pipeline):
    path = pipeline.output_dir / "architecture.png"
    snapshot = {"resources": [], "relationships": []}

    with (
        patch.object(
            pipeline, "collect_resources", return_value={}
        ),
        patch.object(pipeline, "build_graph"),
        patch.object(
            pipeline, "generate_diagram", return_value=path
        ),
        patch.object(
            pipeline,
            "create_current_snapshot",
            return_value=snapshot,
        ),
        patch.object(pipeline, "store_results") as store,
    ):
        pipeline.run(upload=True, init_baseline=False)

        store.assert_called_once_with(path, snapshot, False)


def test_same_graph_for_both_renderers_and_snapshot(pipeline):
    with (
        patch("aws_diagram.pipeline.InventoryCollector") as collector,
        patch("aws_diagram.pipeline.DiagramGenerator") as png,
        patch("aws_diagram.pipeline.HTMLRenderer") as html,
        patch.object(pipeline, "create_current_snapshot") as snapshot,
        patch.object(pipeline, "store_results") as store,
    ):
        collector.return_value.collect.return_value = {"vpcs": [{"VpcId": "vpc-1"}]}
        for renderer, name in [(png, "architecture.png"), (html, "architecture.html")]:
            path = pipeline.output_dir / name
            path.touch()
            renderer.return_value.generate.return_value = path

        pipeline.run(upload=True)

        collector.return_value.collect.assert_called_once()
        png.return_value.generate.assert_called_once()
        html.return_value.generate.assert_called_once()
        graph = png.call_args.kwargs["graph"]
        assert html.call_args.args[0] is graph
        assert snapshot.call_args.args[0] is graph
        store.assert_called_once()
