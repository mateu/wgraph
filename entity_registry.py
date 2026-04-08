"""Source-of-truth for supported Wikidata venue entity classes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class EntityClass:
    key: str
    qid: str
    display_name: str
    limit: int


ENTITY_CLASSES: Dict[str, EntityClass] = {
    "castles": EntityClass(
        key="castles",
        qid="Q23413",
        display_name="castle/chateau",
        limit=2000,
    ),
    "theaters": EntityClass(
        key="theaters",
        qid="Q24354",
        display_name="theater",
        limit=2000,
    ),
    "museums": EntityClass(
        key="museums",
        qid="Q33506",
        display_name="museum",
        limit=2000,
    ),
    "cinemas": EntityClass(
        key="cinemas",
        qid="Q41253",
        display_name="cinema",
        limit=3000,
    ),
    "themeparks": EntityClass(
        key="themeparks",
        qid="Q194195",
        display_name="theme park",
        limit=3000,
    ),
}


def all_entities() -> Iterable[EntityClass]:
    return ENTITY_CLASSES.values()


def get_entity(key: str) -> Optional[EntityClass]:
    return ENTITY_CLASSES.get(key)


def entity_output_ttl(country_slug: str, entity_key: str) -> str:
    return f"{country_slug}_venues.{entity_key}.ttl"


def bundle_output_nt(country_slug: str) -> str:
    return f"{country_slug}_venues.bundle.nt"
