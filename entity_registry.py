"""Source-of-truth for supported Wikidata venue entity classes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class EntityClass:
    key: str
    qid: str
    display_name: str
    output_ttl: str
    limit: int


ENTITY_CLASSES: Dict[str, EntityClass] = {
    "castles": EntityClass(
        key="castles",
        qid="Q23413",
        display_name="castle/château",
        output_ttl="france_venues.castles.ttl",
        limit=2000,
    ),
    "theaters": EntityClass(
        key="theaters",
        qid="Q24354",
        display_name="theater",
        output_ttl="france_venues.theaters.ttl",
        limit=2000,
    ),
    "museums": EntityClass(
        key="museums",
        qid="Q33506",
        display_name="museum",
        output_ttl="france_venues.museums.ttl",
        limit=2000,
    ),
    "cinemas": EntityClass(
        key="cinemas",
        qid="Q41253",
        display_name="cinema",
        output_ttl="france_venues.cinemas.ttl",
        limit=3000,
    ),
    "themeparks": EntityClass(
        key="themeparks",
        qid="Q194195",
        display_name="theme park",
        output_ttl="france_venues.themeparks.ttl",
        limit=3000,
    ),
}


def all_entities() -> Iterable[EntityClass]:
    return ENTITY_CLASSES.values()


def get_entity(key: str) -> Optional[EntityClass]:
    return ENTITY_CLASSES.get(key)
