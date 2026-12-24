import json
from pathlib import Path

from aws_diagram.core.models import (
    Resource,
    Relationship,
    ArchitectureGraph
)

from aws_diagram.tracking.snapshot import (
    create_snapshot,
    save_snapshot,
    load_snapshot
)

from aws_diagram.tracking.comparator import compare_architecture


OUTPUT_DIR = Path("output/demo_comparison")


def make_resource(resource_id, name, resource_type, **properties):
    return Resource(
        id=resource_id,
        name=name,
        type=resource_type,
        region="us-east-1",
        tags={
            "Project": "ArchitectureDiagramsAsCode"
        },
        properties=properties
    )


# 1. Baseline Snapshot
baseline_graph = ArchitectureGraph(
    resources=[
        make_resource(
            "vpc-001", "diagram-vpc", "vpc",
            CidrBlock="10.0.0.0/16"
        ),
        make_resource(
            "i-001", "diagram-ec2", "ec2",
            InstanceType="t3.micro"
        ),
        make_resource(
            "rds-001", "diagram-rds", "rds",
            Engine="mysql"
        )
    ],
    relationships=[
        Relationship(
            "i-001", "rds-001", "connects_to"
        )
    ]
)


# 2. Previous Snapshot
previous_graph = ArchitectureGraph(
    resources=[
        *baseline_graph.resources,
        make_resource(
            "alb-001", "diagram-alb", "alb",
            Scheme="internet-facing"
        )
    ],
    relationships=[
        *baseline_graph.relationships,
        Relationship(
            "alb-001", "i-001", "targets"
        )
    ]
)


# 3. Current Snapshot
current_graph = ArchitectureGraph(
    resources=[
        make_resource(
            "vpc-001", "diagram-vpc", "vpc",
            CidrBlock="10.0.0.0/16"
        ),
        make_resource(
            "i-001", "diagram-ec2", "ec2",
            InstanceType="t3.small"
        ),
        make_resource(
            "alb-001", "diagram-alb", "alb",
            Scheme="internet-facing"
        ),
        make_resource(
            "lambda-001", "diagram-lambda", "lambda",
            Runtime="python3.12"
        )
    ],
    relationships=[
        Relationship(
            "alb-001", "i-001", "targets"
        )
    ]
)


def main():
    # 4. Tao va luu Snapshot
    baseline_path = save_snapshot(
        create_snapshot(baseline_graph),
        OUTPUT_DIR / "baseline.json"
    )

    previous_path = save_snapshot(
        create_snapshot(previous_graph),
        OUTPUT_DIR / "previous.json"
    )

    current_path = save_snapshot(
        create_snapshot(current_graph),
        OUTPUT_DIR / "current.json"
    )

    # 5. Doc lai Snapshot
    baseline = load_snapshot(baseline_path)
    previous = load_snapshot(previous_path)
    current = load_snapshot(current_path)

    # 6. So sanh Snapshot
    report = compare_architecture(
        baseline,
        previous,
        current
    )

    # 7. Luu bao cao
    report_path = OUTPUT_DIR / "comparison_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=2
        )

    # 8. Hien thi ket qua
    for title, key in [
        ("BASELINE COMPARISON", "baseline_comparison"),
        ("PREVIOUS COMPARISON", "previous_comparison")
    ]:
        result = report[key]

        print("\n" + "=" * 45)
        print(title)
        print("=" * 45)

        for name, count in result["summary"].items():
            print(f"{name}: {count}")

        print("\nADDED RESOURCES:")
        for resource in result["resources"]["added"]:
            print(f"  + {resource['name']}")

        print("\nREMOVED RESOURCES:")
        for resource in result["resources"]["removed"]:
            print(f"  - {resource['name']}")

        print("\nMODIFIED RESOURCES:")
        for resource in result["resources"]["modified"]:
            print(f"  ~ {resource['name']}")

            for field, change in resource["changes"].items():
                print(f"    {field}:")
                print(f"      Before: {change['before']}")
                print(f"      After:  {change['after']}")

    print("\nReport saved to:", report_path)


if __name__ == "__main__":
    main()