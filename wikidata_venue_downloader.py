"""Tiny shared helpers for focused Wikidata venue downloaders."""

from __future__ import annotations

import requests

from country_registry import Country, get_country
from entity_registry import ENTITY_CLASSES, EntityClass, entity_output_ttl

WIKIDATA_SPARQL_URL = "https://query.wikidata.org/sparql"
REQUEST_HEADERS = {
    "Accept": "text/turtle",
    "User-Agent": "wgraph-wikidata-downloader/1.0 (https://github.com/mateu/wgraph; mailto:hunter@406mt.org)",
}


def build_venue_query(venue_qid: str, country_qid: str, limit: int = 2000) -> str:
    """Build a CONSTRUCT query for one venue class in a target country."""
    return f"""
CONSTRUCT {{
  ?venue a wd:{venue_qid} ; wdt:P31 wd:{venue_qid} ; wdt:P17 wd:{country_qid} ; rdfs:label ?vLabel ; wdt:P131 ?city ;
         wdt:P571 ?date ; wdt:P625 ?gps ; wdt:P1435 ?her ; wdt:P84 ?arc .
  ?city rdfs:label ?cLabel .
  ?arc rdfs:label ?aLabel .
}} WHERE {{
  ?venue wdt:P31/wdt:P279* wd:{venue_qid} ; wdt:P17 wd:{country_qid} ; wdt:P131 ?city .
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


def download_query_to_ttl(query: str, output_path: str, display_name: str) -> int:
    """Run a SPARQL query and persist Turtle output. Returns HTTP status code."""
    print(f"Fetching {display_name} graph from Wikidata...")

    response = requests.get(
        WIKIDATA_SPARQL_URL,
        params={"query": query},
        headers=REQUEST_HEADERS,
        timeout=120,
    )

    if response.status_code == 200:
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(response.text)
        print(f"Success! Saved to {output_path}")
    else:
        print(f"Error {response.status_code}: {response.text}")

    return response.status_code


def download_entity(entity: EntityClass, country: Country) -> int:
    """Download one configured entity class to the country-specific output file."""
    query = build_venue_query(entity.qid, country_qid=country.qid, limit=entity.limit)
    output_path = entity_output_ttl(country.slug, entity.key)
    label = f"{country.display_name} {entity.display_name}"
    return download_query_to_ttl(query, output_path, label)


def download_entity_by_key(entity_key: str, country_slug: str = "france") -> int:
    """Download one configured entity class by key for a target country."""
    entity = ENTITY_CLASSES.get(entity_key)
    if entity is None:
        raise ValueError(f"Unknown entity class: {entity_key}")

    country = get_country(country_slug)
    if country is None:
        raise ValueError(f"Unknown country slug: {country_slug}")

    return download_entity(entity, country)
