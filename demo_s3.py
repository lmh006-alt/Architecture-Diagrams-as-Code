import json
from pathlib import Path

from aws_diagram.storage import S3Storage
from aws_diagram.snapshot import load_snapshot
from aws_diagram.comparator import compare_architecture


BUCKET_NAME = "architecture-diagrams-471112592917"
REGION = "us-east-1"

storage = S3Storage(
    bucket_name=BUCKET_NAME,
    region=REGION,
    prefix="test-trung"
)

# 1. Kiem tra Versioning
print("=" * 50)
print("S3 STORAGE DEMO")
print("=" * 50)

print("Bucket:", BUCKET_NAME)
print("Region:", REGION)
print("Versioning:", storage.check_versioning())

# 2. Doc du lieu demo
baseline_demo = load_snapshot(
    "output/demo_comparison/baseline.json"
)

current = load_snapshot(
    "output/demo_comparison/current.json"
)

diagram_path = Path(
    "output/demo_week2/architecture.png"
)

if not diagram_path.exists():
    raise FileNotFoundError(diagram_path)

# 3. Tao Baseline neu chua ton tai
created = storage.save_baseline(baseline_demo)

if created:
    print("\nBaseline created successfully.")
else:
    print("\nBaseline already exists. No overwrite.")

# 4. Doc Baseline va Previous tu S3
baseline = storage.get_baseline()
previous = storage.get_previous()

if previous is None:
    print("First run: no previous snapshot.")
    previous = baseline
else:
    print("Previous snapshot loaded from S3.")

# 5. So sanh Snapshot
report = compare_architecture(
    baseline,
    previous,
    current
)

# 6. Upload ket qua len S3
result = storage.save_results(
    diagram_path,
    current,
    report
)

# 7. Hien thi ket qua
print("\nUPLOAD SUCCESSFUL")

print(json.dumps(
    result,
    indent=2
))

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

# 8. Kiem tra doc lai Snapshot
saved_snapshot = storage.get_previous()

assert saved_snapshot == current

print("\nSnapshot verification: PASSED")
print("S3 demo completed successfully.")