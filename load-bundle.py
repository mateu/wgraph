#!/usr/bin/env python3
"""Load a country bundle into shared Fuseki dataset named graph and report counts."""

from __future__ import annotations

import argparse
import pathlib
import sys
from urllib.parse import quote

import requests

from country_registry import country_slugs, get_country
from entity_registry import all_entities, bundle_output_nt
from graph_registry import country_graph_iri


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload a country bundle file to a shared Fuseki dataset named graph"
    )
    parser.add_argument(
        "country",
        nargs="?",
        default="france",
        help="Country slug (default: france)",
    )
    parser.add_argument(
        "--bundle",
        default=None,
        help="Bundle path to upload (default: <country>_venues.bundle.nt)",
    )
    parser.add_argument(
        "--dataset-base",
        default="http://192.168.1.200:3030/wikidata_venues",
        help="Fuseki shared dataset base URL (default: http://192.168.1.200:3030/wikidata_venues)",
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
    query = "SELECT (COUNT(*) AS ?count) WHERE { GRAPH ?g { ?s ?p ?o } }"
    try:
        result = run_select(sparql_url, query)
        value = result["results"]["bindings"][0]["count"]["value"]
        return int(value)
    except Exception:
        return None


def get_class_counts(sparql_url: str, graph_iri: str) -> dict[str, dict[str, int]]:
    values = " ".join(f"(wd:{entity.qid} \"{entity.key}\")" for entity in all_entities())
    query = f"""
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?classKey
       (COALESCE(?countARaw, 0) AS ?countA)
       (COALESCE(?countP31Raw, 0) AS ?countP31)
WHERE {{
  VALUES (?class ?classKey) {{ {values} }}
  OPTIONAL {{
    SELECT ?class (COUNT(DISTINCT ?itemA) AS ?countARaw)
    WHERE {{ GRAPH <{graph_iri}> {{ ?itemA a ?class . }} }}
    GROUP BY ?class
  }}
  OPTIONAL {{
    SELECT ?class (COUNT(DISTINCT ?itemP31) AS ?countP31Raw)
    WHERE {{ GRAPH <{graph_iri}> {{ ?itemP31 wdt:P31 ?class . }} }}
    GROUP BY ?class
  }}
}}
ORDER BY ?classKey
"""
    result = run_select(sparql_url, query)
    counts: dict[str, dict[str, int]] = {
        entity.key: {"a": 0, "p31": 0} for entity in all_entities()
    }
    for row in result.get("results", {}).get("bindings", []):
        key = row["classKey"]["value"]
        counts[key] = {
            "a": int(row["countA"]["value"]),
            "p31": int(row["countP31"]["value"]),
        }
    return counts


def main() -> int:
    args = parse_args()

    country = get_country(args.country)
    if country is None:
        print(
            f"Unknown country slug: {args.country}. Supported: {', '.join(country_slugs())}",
            file=sys.stderr,
        )
        return 2

    bundle_path = pathlib.Path(args.bundle or bundle_output_nt(country.slug))
    if not bundle_path.exists():
        print(f"Bundle file not found: {bundle_path}", file=sys.stderr)
        return 1

    dataset_base = args.dataset_base.rstrip("/")
    graph_iri = country_graph_iri(country.slug)
    graph_param = quote(graph_iri, safe="")
    data_url = f"{dataset_base}/data?graph={graph_param}"
    sparql_url = f"{dataset_base}/sparql"

    before = get_total_triples(sparql_url)
    if before is not None:
        print(f"Pre-load total triples across all named graphs: {before}")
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
    print(f"Shared dataset: {dataset_base}")
    print(f"Country graph: {graph_iri}")

    after = get_total_triples(sparql_url)
    if after is not None:
        print(f"Post-load total triples across all named graphs: {after}")
    else:
        print("Post-load total triples: unavailable")

    had_mismatch = False
    try:
        class_counts = get_class_counts(sparql_url, graph_iri)
        print(f"Post-load class counts ({country.display_name}, graph {graph_iri}):")
        for entity in all_entities():
            counts = class_counts.get(entity.key, {"a": 0, "p31": 0})
            marker = ""
            if counts["a"] != counts["p31"]:
                had_mismatch = True
                marker = "  <-- mismatch"
            print(f"- {entity.key}: a={counts['a']} p31={counts['p31']}{marker}")
    except Exception as exc:
        print(f"Post-load class counts unavailable: {exc}")

    if had_mismatch:
        print(
            "WARNING: Class count mismatch between rdf:type and wdt:P31 detected.",
            file=sys.stderr,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
