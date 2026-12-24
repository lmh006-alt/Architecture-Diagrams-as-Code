import argparse
import json
from pathlib import Path

from aws_diagram.storage.storage import S3Storage
from aws_diagram.tracking.snapshot import create_snapshot, save_snapshot
from aws_diagram.tracking.comparator import compare_architecture
from aws_diagram.diagram.generator import DiagramGenerator
from aws_diagram.utils import save_json

if __package__:
    from .demo_comparison import baseline_graph, previous_graph, current_graph
else:
    from demo_comparison import baseline_graph, previous_graph, current_graph


BUCKET_NAME = "architecture-diagrams-471112592917"
REGION = "us-east-1"
PREFIX = "test-trung"

OUTPUT_DIR = Path("output/demo_s3")


def print_comparison(report):
    print("\nBASELINE COMPARISON:")
    print(json.dumps(
        report["baseline_comparison"]["summary"],
        indent=2
    ))

    print("\nPREVIOUS COMPARISON:")
    print(json.dumps(
        report["previous_comparison"]["summary"],
        indent=2
    ))


def main():
    parser = argparse.ArgumentParser(
        description="Architecture S3 Storage Demo"
    )

    parser.add_argument(
        "--upload",
        action="store_true",
        help="Upload demo results to AWS S3"
    )

    args = parser.parse_args()

    print("=" * 50)
    print("S3 STORAGE DEMO")
    print("=" * 50)

    # 1. Tao Snapshot tu du lieu demo
    baseline_demo = create_snapshot(baseline_graph)
    previous_demo = create_snapshot(previous_graph)
    current = create_snapshot(current_graph)

    # 2. Tao so do tu cung Current Graph
    generator = DiagramGenerator(
        graph=current_graph,
        output_dir=str(OUTPUT_DIR),
        diagram_format="png"
    )

    diagram_path = Path(generator.generate())

    if not diagram_path.is_file():
        raise FileNotFoundError(diagram_path)

    # 3. Luu Snapshot tren local
    save_snapshot(
        baseline_demo,
        OUTPUT_DIR / "baseline.json"
    )

    save_snapshot(
        previous_demo,
        OUTPUT_DIR / "previous.json"
    )

    save_snapshot(
        current,
        OUTPUT_DIR / "current.json"
    )

    # 4. So sanh Snapshot tren local
    report = compare_architecture(
        baseline_demo,
        previous_demo,
        current
    )

    save_json(
        report,
        OUTPUT_DIR / "comparison_report.json"
    )

    print("Resources:", len(current_graph.resources))
    print("Relationships:", len(current_graph.relationships))
    print("Diagram:", diagram_path)
    print("Snapshot:", OUTPUT_DIR / "current.json")

    # 5. Mac dinh chi chay local
    if not args.upload:
        print("\nLOCAL DEMO SUCCESSFUL")
        print("No AWS requests were made.")

        print_comparison(report)

        print("\nTo upload results to S3:")
        print("python -m examples.demo_s3 --upload")

        return

    # 6. Ket noi AWS khi co tham so --upload
    storage = S3Storage(
        bucket_name=BUCKET_NAME,
        region=REGION,
        prefix=PREFIX
    )

    print("\nBucket:", BUCKET_NAME)
    print("Region:", REGION)

    versioning = storage.check_versioning()

    print("Versioning:", versioning)

    if versioning != "Enabled":
        raise RuntimeError(
            "S3 bucket versioning must be enabled."
        )

    # 7. Tao Baseline neu chua ton tai
    created = storage.save_baseline(baseline_demo)

    if created:
        print("\nBaseline created successfully.")
    else:
        print("\nBaseline already exists. No overwrite.")

    # 8. Doc Baseline va Previous tu S3
    baseline = storage.get_baseline()

    if baseline is None:
        raise RuntimeError(
            "Baseline snapshot could not be loaded."
        )

    previous = storage.get_previous()

    if previous is None:
        print("First run: no previous snapshot.")
        previous = baseline
    else:
        print("Previous snapshot loaded from S3.")

    # 9. So sanh voi du lieu tren S3
    report = compare_architecture(
        baseline,
        previous,
        current
    )

    save_json(
        report,
        OUTPUT_DIR / "comparison_report.json"
    )

    # 10. Upload ket qua len S3
    result = storage.save_results(
        diagram_path,
        current,
        report
    )

    print("\nUPLOAD SUCCESSFUL")

    print(json.dumps(
        result,
        indent=2
    ))

    print_comparison(report)

    # 11. Kiem tra Snapshot da upload
    saved_snapshot = storage.get_previous()

    if saved_snapshot != current:
        raise RuntimeError(
            "Snapshot verification failed."
        )

    print("\nSnapshot verification: PASSED")
    print("S3 demo completed successfully.")


if __name__ == "__main__":
    main()