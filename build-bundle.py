#!/usr/bin/env python3
"""Build a canonical cumulative RDF bundle from per-entity Turtle outputs."""

from __future__ import annotations

import argparse
import pathlib
import sys

from entity_registry import all_entities


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build cumulative RDF bundle for deployment")
    parser.add_argument(
        "--output",
        default="france_venues.bundle.nt",
        help="Bundle output path (default: france_venues.bundle.nt)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        import rdflib
    except ModuleNotFoundError:
        print(
            "Missing dependency: rdflib. Install with: python3 -m pip install rdflib",
            file=sys.stderr,
        )
        return 2

    graph = rdflib.Graph()

    total_loaded = 0
    print("Loading per-entity Turtle files:")
    for entity in all_entities():
        path = pathlib.Path(entity.output_ttl)
        if not path.exists():
            print(f"- {entity.key}: missing ({path})", file=sys.stderr)
            return 1

        per_graph = rdflib.Graph()
        per_graph.parse(path, format="turtle")
        per_count = len(per_graph)
        total_loaded += per_count
        graph += per_graph
        print(f"- {entity.key}: {per_count} triples")

    unique_count = len(graph)

    nt_data = graph.serialize(format="nt")
    sorted_lines = sorted(line for line in nt_data.splitlines() if line.strip())
    output_path = pathlib.Path(args.output)
    output_path.write_text("\n".join(sorted_lines) + "\n", encoding="utf-8")

    print("\nBundle build complete")
    print(f"- output: {output_path.resolve()}")
    print(f"- source triples (sum): {total_loaded}")
    print(f"- unique triples (bundle): {unique_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
