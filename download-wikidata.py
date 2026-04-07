#!/usr/bin/env python3
"""Generic downloader for supported Wikidata venue classes by country."""

from __future__ import annotations

import argparse
import sys
import time

from country_registry import country_slugs, get_country
from entity_registry import ENTITY_CLASSES, all_entities, get_entity
from wikidata_venue_downloader import download_entity


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download Wikidata venue graph for one entity class or all classes sequentially."
    )
    parser.add_argument(
        "country_or_entity",
        help="Country slug (france/spain/italy/norway) or legacy entity key",
    )
    parser.add_argument(
        "entity",
        nargs="?",
        help="Entity class key, or 'all' for sequential per-entity downloads",
    )
    parser.add_argument(
        "--sleep-seconds",
        type=float,
        default=1.0,
        help="Delay between sequential requests when using 'all' (default: 1.0)",
    )
    return parser.parse_args()


def resolve_contract(args: argparse.Namespace) -> tuple[str, str] | None:
    """Resolve CLI inputs, supporting legacy `<entity|all>` usage for France."""
    if args.entity is None:
        if args.country_or_entity in ENTITY_CLASSES or args.country_or_entity == "all":
            return "france", args.country_or_entity
        return None

    return args.country_or_entity, args.entity


def print_contract_error() -> None:
    countries = ", ".join(country_slugs())
    entities = ", ".join(sorted(ENTITY_CLASSES.keys())) + ", all"
    print(
        "Invalid arguments. Use either:\n"
        "  download-wikidata.py <country> <entity|all>\n"
        "or legacy:\n"
        "  download-wikidata.py <entity|all> (defaults to france).\n"
        f"Countries: {countries}\n"
        f"Entities: {entities}",
        file=sys.stderr,
    )


def main() -> int:
    args = parse_args()
    resolved = resolve_contract(args)
    if resolved is None:
        print_contract_error()
        return 2

    country_slug, entity_key = resolved

    country = get_country(country_slug)
    if country is None:
        print(f"Unknown country slug: {country_slug}", file=sys.stderr)
        return 2

    if entity_key == "all":
        print(
            f"Downloading all entity classes for {country.display_name} "
            "sequentially (one query per class)..."
        )
        statuses: list[tuple[str, int]] = []
        entities = list(all_entities())
        for idx, entity in enumerate(entities, start=1):
            print(f"[{idx}/{len(entities)}] {entity.key}")
            status = download_entity(entity, country)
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

    entity = get_entity(entity_key)
    if entity is None:
        print(f"Unknown entity class: {entity_key}", file=sys.stderr)
        return 2

    status = download_entity(entity, country)
    return 0 if status == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
