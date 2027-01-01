from pathlib import Path

from aws_diagram.inventory.collector import InventoryCollector
from aws_diagram.core.normalizer import ResourceNormalizer
from aws_diagram.diagram.graph_builder import GraphBuilder
from aws_diagram.diagram.generator import DiagramGenerator
from aws_diagram.diagram.html_renderer import HTMLRenderer
from aws_diagram.tracking.snapshot import create_snapshot, save_snapshot
from aws_diagram.tracking.comparator import compare_architecture
from aws_diagram.storage.storage import S3Storage
from aws_diagram.utils import save_json


class ArchitecturePipeline:

    def __init__(self, config):

        self.region = config["aws"]["region"]
        self.tags = config["aws"]["tags"]
        self.resource_types = config["aws"]["resource_types"]

        self.output_dir = Path(config["output"]["directory"])
        self.diagram_format = config["output"]["diagram_format"]
        self.storage_config = config.get("storage", {})

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def collect_resources(self):

        print("[1/5] Collecting AWS resources...")

        collector = InventoryCollector(
            region=self.region,
            tags=self.tags
        )

        inventory = collector.collect()

        save_json(
            inventory,
            self.output_dir / "inventory.json"
        )

        return inventory

    def build_graph(self, inventory):

        print("[2/5] Normalizing resources and building graph...")

        normalizer = ResourceNormalizer(self.region)

        resources = [
            resource
            for resource in normalizer.normalize(inventory)
            if resource.type in self.resource_types
        ]

        if not resources:
            raise RuntimeError("No matching resources found")

        save_json(
            resources,
            self.output_dir / "normalized.json"
        )

        graph = GraphBuilder(resources).build()

        save_json(
            graph,
            self.output_dir / "graph.json"
        )

        print(f"Total resources: {len(resources)}")
        print(f"Total relationships: {len(graph.relationships)}")

        return graph

    def generate_diagram(self, graph):

        print("[3/5] Generating architecture diagram...")

        generator = DiagramGenerator(
            graph=graph,
            output_dir=str(self.output_dir),
            diagram_format=self.diagram_format
        )

        diagram_path = Path(generator.generate())

        if not diagram_path.is_file():
            raise FileNotFoundError(diagram_path)

        return diagram_path

    def create_current_snapshot(self, graph):

        print("[4/5] Creating current snapshot...")

        snapshot = create_snapshot(graph)

        save_snapshot(
            snapshot,
            self.output_dir / "snapshot.json"
        )

        return snapshot

    def store_results(self, diagram_path, current, init_baseline):

        print("[5/5] Comparing snapshots and saving to S3...")

        storage = S3Storage(
            bucket_name=self.storage_config["bucket"],
            region=self.region,
            prefix=self.storage_config.get(
                "prefix", "architecture"
            )
        )

        if storage.check_versioning() != "Enabled":
            raise RuntimeError("S3 versioning must be enabled")

        baseline = storage.get_baseline()

        if baseline is None:

            if not init_baseline:
                raise RuntimeError(
                    "Baseline not found. "
                    "Review architecture before initialization."
                )

            storage.save_baseline(current)
            baseline = storage.get_baseline()

            if baseline is None:
                raise RuntimeError("Unable to load baseline")

        previous = storage.get_previous()

        if previous is None:
            previous = baseline

        report = compare_architecture(
            baseline,
            previous,
            current
        )

        save_json(
            report,
            self.output_dir / "comparison_report.json"
        )

        result = storage.save_results(
            diagram_path,
            current,
            report,
            html_path=self.output_dir / "architecture.html"
        )

        print("Baseline:", report["baseline_comparison"]["summary"])
        print("Previous:", report["previous_comparison"]["summary"])
        print("S3 history:", result["history_prefix"])

        return result

    def run(self, upload=False, init_baseline=False):

        if init_baseline and not upload:
            raise ValueError("Baseline initialization requires upload")

        if upload:

            if not self.storage_config.get("bucket"):
                raise ValueError("Missing S3 bucket configuration")

            if self.diagram_format != "png":
                raise ValueError("S3 storage requires PNG format")

        inventory = self.collect_resources()

        graph = self.build_graph(inventory)

        diagram_path = self.generate_diagram(graph)

        if self.diagram_format != "png":
            DiagramGenerator(graph, self.output_dir, "png").generate()

        html_path = HTMLRenderer(graph, self.output_dir).generate()
        if not html_path.is_file():
            raise FileNotFoundError(html_path)

        current = self.create_current_snapshot(graph)

        if upload:
            self.store_results(
                diagram_path,
                current,
                init_baseline
            )
        else:
            print("[5/5] S3 upload skipped.")

        print("\nArchitecture generation completed!")
        print(f"Diagram: {diagram_path.resolve()}")