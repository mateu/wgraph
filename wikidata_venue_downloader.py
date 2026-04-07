"""Tiny shared helpers for focused Wikidata venue downloaders."""

from __future__ import annotations

import requests
from requests import RequestException
import time

from entity_registry import ENTITY_CLASSES, EntityClass

WIKIDATA_SPARQL_URL = "https://query.wikidata.org/sparql"
REQUEST_HEADERS = {
    "Accept": "text/turtle",
    "User-Agent": "wgraph-wikidata-downloader/1.0 (https://github.com/mateu/wgraph; mailto:hunter@406mt.org)",
}


def build_venue_query(venue_qid: str, limit: int = 2000) -> str:
    """Build a CONSTRUCT query for one France venue class."""
    return f"""
CONSTRUCT {{
  ?venue a wd:{venue_qid} ; wdt:P31 wd:{venue_qid} ; rdfs:label ?vLabel ; wdt:P131 ?city ;
         wdt:P571 ?date ; wdt:P625 ?gps ; wdt:P1435 ?her ; wdt:P84 ?arc .
  ?city rdfs:label ?cLabel .
  ?arc rdfs:label ?aLabel .
}} WHERE {{
  ?venue wdt:P31/wdt:P279* wd:{venue_qid} ; wdt:P17 wd:Q142 ; wdt:P131 ?city .
  OPTIONAL {{ ?venue rdfs:label ?vLabel . FILTER(LANG(?vLabel) IN ("en", "fr")) }}
  OPTIONAL {{ ?city rdfs:label ?cLabel . FILTER(LANG(?cLabel) IN ("en", "fr")) }}
  OPTIONAL {{ ?venue wdt:P571 ?date . }}
  OPTIONAL {{ ?venue wdt:P625 ?gps . }}
  OPTIONAL {{ ?venue wdt:P1435 ?her . }}
  OPTIONAL {{
    ?venue wdt:P84 ?arc .
    OPTIONAL {{ ?arc rdfs:label ?aLabel . FILTER(LANG(?aLabel) IN ("en", "fr")) }}
  }}
}} LIMIT {limit}
"""


def download_query_to_ttl(
    query: str,
    output_path: str,
    display_name: str,
    retries: int = 2,
    retry_delay_seconds: float = 1.0,
) -> int:
    """Run a SPARQL query and persist Turtle output. Returns HTTP status code."""
    print(f"Fetching {display_name} graph from Wikidata...")

    attempts = max(retries, 0) + 1
    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(
                WIKIDATA_SPARQL_URL,
                params={"query": query},
                headers=REQUEST_HEADERS,
                timeout=120,
            )
        except RequestException as exc:
            if attempt >= attempts:
                print(f"Request failed after {attempts} attempt(s): {exc}")
                return 0
            print(
                f"Request attempt {attempt}/{attempts} failed: {exc}. "
                f"Retrying in {max(retry_delay_seconds, 0.0):.1f}s..."
            )
            if retry_delay_seconds > 0:
                time.sleep(retry_delay_seconds)
            continue

        if response.status_code == 200:
            with open(output_path, "w", encoding="utf-8") as file:
                file.write(response.text)
            print(f"Success! Saved to {output_path}")
            return response.status_code

        if attempt >= attempts:
            print(f"Error {response.status_code}: {response.text}")
            return response.status_code

        print(
            f"Attempt {attempt}/{attempts} returned HTTP {response.status_code}. "
            f"Retrying in {max(retry_delay_seconds, 0.0):.1f}s..."
        )
        if retry_delay_seconds > 0:
            time.sleep(retry_delay_seconds)

    return 0


def download_entity(
    entity: EntityClass,
    retries: int = 2,
    retry_delay_seconds: float = 1.0,
) -> int:
    """Download one configured entity class to its canonical output file."""
    query = build_venue_query(entity.qid, limit=entity.limit)
    return download_query_to_ttl(
        query,
        entity.output_ttl,
        entity.display_name,
        retries=retries,
        retry_delay_seconds=retry_delay_seconds,
    )


def download_entity_by_key(
    entity_key: str,
    retries: int = 2,
    retry_delay_seconds: float = 1.0,
) -> int:
    """Download one configured entity class by key."""
    entity = ENTITY_CLASSES.get(entity_key)
    if entity is None:
        raise ValueError(f"Unknown entity class: {entity_key}")
    return download_entity(entity, retries=retries, retry_delay_seconds=retry_delay_seconds)
