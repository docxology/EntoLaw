#!/usr/bin/env python3
"""Check the project metadata and archived publication identities."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.release_metadata import (  # noqa: E402
    check_metadata_consistency,
    collect_metadata as collect_metadata,
)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser for the metadata-consistency check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=PROJECT_ROOT, help="project root directory")
    return parser


def main() -> int:
    """Report metadata disagreements; return non-zero while any remain."""
    args = build_parser().parse_args()
    root = args.project_root.resolve()

    try:
        violations = check_metadata_consistency(root)
    except FileNotFoundError as error:
        print(f"metadata consistency error: {error}", file=sys.stderr)
        return 2

    for message in violations:
        print(f"metadata consistency: {message}", file=sys.stderr)
    print(f"metadata consistency: {len(violations)} violations")
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
