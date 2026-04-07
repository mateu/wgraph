#!/usr/bin/env python3
"""Generic downloader for supported Wikidata France venue classes."""

from __future__ import annotations

import argparse
import sys
import time

from entity_registry import ENTITY_CLASSES, all_entities, get_entity
from wikidata_venue_downloader import download_entity


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download Wikidata venue graph for one entity class or all classes sequentially."
    )
    parser.add_argument(
        "entity",
        choices=[*ENTITY_CLASSES.keys(), "all"],
        help="Entity class key, or 'all' for sequential per-entity downloads",
    )
    parser.add_argument(
        "--sleep-seconds",
        type=float,
        default=1.0,
        help="Delay between sequential requests when using 'all' (default: 1.0)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Retry attempts per request after initial failure (default: 2)",
    )
    parser.add_argument(
        "--retry-delay-seconds",
        type=float,
        default=1.0,
        help="Delay before retrying failed requests (default: 1.0)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.entity == "all":
        print("Downloading all entity classes sequentially (one query per class)...")
        statuses: list[tuple[str, int]] = []
        entities = list(all_entities())
        for idx, entity in enumerate(entities, start=1):
            print(f"[{idx}/{len(entities)}] {entity.key}")
            status = download_entity(
                entity,
                retries=max(args.retries, 0),
                retry_delay_seconds=max(args.retry_delay_seconds, 0.0),
            )
            statuses.append((entity.key, status))
            if idx < len(entities):
                time.sleep(max(args.sleep_seconds, 0.0))

        failed = [(key, status) for key, status in statuses if status != 200]
        if failed:
            print("\nOne or more downloads failed:")
            for key, status in failed:
                print(f"- {key}: HTTP {status}")
            return 1

        print("\nAll downloads succeeded.")
        return 0

    entity = get_entity(args.entity)
    if entity is None:
        print(f"Unknown entity class: {args.entity}", file=sys.stderr)
        return 2

    status = download_entity(
        entity,
        retries=max(args.retries, 0),
        retry_delay_seconds=max(args.retry_delay_seconds, 0.0),
    )
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
