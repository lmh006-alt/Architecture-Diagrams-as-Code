import argparse

from aws_diagram.config import load_config
from aws_diagram.pipeline import ArchitecturePipeline


def main():

    parser = argparse.ArgumentParser(
        description="Architecture Diagrams as Code"
    )

    parser.add_argument(
        "--upload",
        action="store_true",
        help="Compare snapshots and upload results to S3"
    )

    parser.add_argument(
        "--init-baseline",
        action="store_true",
        help="Initialize the approved architecture baseline"
    )

    args = parser.parse_args()

    if args.init_baseline and not args.upload:
        parser.error("--init-baseline requires --upload")

    config = load_config()

    pipeline = ArchitecturePipeline(config)

    pipeline.run(
        upload=args.upload,
        init_baseline=args.init_baseline
    )


if __name__ == "__main__":
    main()