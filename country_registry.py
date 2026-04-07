"""Source-of-truth for supported country slugs and Wikidata IDs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class Country:
    slug: str
    qid: str
    display_name: str


COUNTRIES: Dict[str, Country] = {
    "france": Country(slug="france", qid="Q142", display_name="France"),
    "spain": Country(slug="spain", qid="Q29", display_name="Spain"),
    "italy": Country(slug="italy", qid="Q38", display_name="Italy"),
    "norway": Country(slug="norway", qid="Q20", display_name="Norway"),
}


def all_countries() -> Iterable[Country]:
    return COUNTRIES.values()


def country_slugs() -> list[str]:
    return list(COUNTRIES.keys())


def get_country(slug: str) -> Optional[Country]:
    return COUNTRIES.get(slug)
