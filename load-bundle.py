#!/usr/bin/env python3
"""Load the cumulative RDF bundle into Fuseki and report useful counts."""

from __future__ import annotations

import argparse
import pathlib
import sys

import requests

from entity_registry import all_entities


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upload a bundle file to Fuseki dataset")
    parser.add_argument(
        "--bundle",
        default="france_venues.bundle.nt",
        help="Bundle path to upload (default: france_venues.bundle.nt)",
    )
    parser.add_argument(
        "--dataset-base",
        default="http://192.168.1.200:3030/wikidata_france",
        help="Fuseki dataset base URL (default: http://192.168.1.200:3030/wikidata_france)",
    )
    return parser.parse_args()


def run_select(sparql_url: str, query: str) -> dict:
    resp = requests.post(
        sparql_url,
        data={"query": query},
        headers={"Accept": "application/sparql-results+json"},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()


def get_total_triples(sparql_url: str) -> int | None:
    query = "SELECT (COUNT(*) AS ?count) WHERE { ?s ?p ?o }"
    try:
        result = run_select(sparql_url, query)
        value = result["results"]["bindings"][0]["count"]["value"]
        return int(value)
    except Exception:
        return None


def get_class_counts(sparql_url: str) -> dict[str, int]:
    values = " ".join(f"(wd:{entity.qid} \"{entity.key}\")" for entity in all_entities())
    query = f"""
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?classKey (COUNT(DISTINCT ?item) AS ?count)
WHERE {{
  VALUES (?class ?classKey) {{ {values} }}
  ?item a ?class .
}}
GROUP BY ?classKey
ORDER BY ?classKey
"""
    result = run_select(sparql_url, query)
    counts: dict[str, int] = {entity.key: 0 for entity in all_entities()}
    for row in result.get("results", {}).get("bindings", []):
        key = row["classKey"]["value"]
        counts[key] = int(row["count"]["value"])
    return counts


def main() -> int:
    args = parse_args()
    bundle_path = pathlib.Path(args.bundle)
    if not bundle_path.exists():
        print(f"Bundle file not found: {bundle_path}", file=sys.stderr)
        return 1

    dataset_base = args.dataset_base.rstrip("/")
    data_url = f"{dataset_base}/data?default"
    sparql_url = f"{dataset_base}/sparql"

    before = get_total_triples(sparql_url)
    if before is not None:
        print(f"Pre-load total triples: {before}")
    else:
        print("Pre-load total triples: unavailable")

    payload = bundle_path.read_bytes()
    response = requests.put(
        data_url,
        data=payload,
        headers={"Content-Type": "application/n-triples"},
        timeout=180,
    )

    if response.status_code not in (200, 201, 204):
        print(f"Load failed: HTTP {response.status_code}", file=sys.stderr)
        print(response.text, file=sys.stderr)
        return 1

    print(f"Load succeeded: HTTP {response.status_code}")

    after = get_total_triples(sparql_url)
    if after is not None:
        print(f"Post-load total triples: {after}")
    else:
        print("Post-load total triples: unavailable")

    try:
        class_counts = get_class_counts(sparql_url)
        print("Post-load class coexistence counts (France):")
        for entity in all_entities():
            print(f"- {entity.key}: {class_counts.get(entity.key, 0)}")
    except Exception as exc:
        print(f"Post-load class counts unavailable: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
