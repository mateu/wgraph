#!/usr/bin/env python3
"""Validate entity manifest schema and uniqueness constraints."""

from __future__ import annotations

import argparse
import pathlib
import sys

from entity_registry import load_entity_classes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate entities.json manifest")
    parser.add_argument(
        "--manifest",
        default="entities.json",
        help="Path to JSON manifest file (default: entities.json)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    manifest_path = pathlib.Path(args.manifest)
    try:
        entities = load_entity_classes(manifest_path)
    except ValueError as exc:
        print(f"Invalid entity manifest: {exc}", file=sys.stderr)
        return 1

    print(f"Manifest OK: {manifest_path} ({len(entities)} entity classes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
