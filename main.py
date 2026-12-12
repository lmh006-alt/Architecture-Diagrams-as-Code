from pathlib import Path

from aws_diagram.config import load_config
from aws_diagram.inventory.collector import InventoryCollector
from aws_diagram.normalizer import ResourceNormalizer
from aws_diagram.graph_builder import GraphBuilder
from aws_diagram.generator import DiagramGenerator
from aws_diagram.utils import save_json


def main() -> None:

    # 1. Load configuration
    print("[1/5] Loading configuration...")

    config = load_config()

    region = config["aws"]["region"]
    tags = config["aws"]["tags"]
    output_dir = Path(config["output"]["directory"])
    diagram_format = config["output"]["diagram_format"]

    print(f"Region: {region}")
    print(f"Tags: {tags}")

    # 2. Collect AWS resources
    print("\n[2/5] Collecting AWS resources...")

    collector = InventoryCollector(
        region=region,
        tags=tags
    )

    inventory = collector.collect()

    save_json(
        inventory,
        output_dir / "inventory.json"
    )

    # 3. Normalize resources
    print("\n[3/5] Normalizing resources...")

    normalizer = ResourceNormalizer(region)

    resources = normalizer.normalize(inventory)

    save_json(
        resources,
        output_dir / "normalized.json"
    )

    print(f"Total resources: {len(resources)}")

    # 4. Build architecture graph
    print("\n[4/5] Building architecture graph...")

    builder = GraphBuilder(resources)

    graph = builder.build()

    save_json(
        graph,
        output_dir / "graph.json"
    )

    print(f"Total relationships: {len(graph.relationships)}")

    # 5. Generate architecture diagram
    print("\n[5/5] Generating architecture diagram...")

    generator = DiagramGenerator(
        graph=graph,
        output_dir=str(output_dir),
        diagram_format=diagram_format
    )

    diagram_path = generator.generate()

    print("\nArchitecture generation completed!")
    print(f"Output directory: {output_dir.resolve()}")
    print(f"Diagram: {diagram_path.resolve()}")


if __name__ == "__main__":
    main()