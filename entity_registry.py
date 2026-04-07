"""Manifest-backed source of truth for supported Wikidata venue classes."""

from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class EntityClass:
    key: str
    qid: str
    display_name: str
    output_ttl: str
    limit: int


MANIFEST_FILENAME = "entities.json"


def _validate_item(item: object, index: int) -> dict[str, object]:
    if not isinstance(item, dict):
        raise ValueError(f"Manifest entry #{index} must be an object")

    expected = {"key", "qid", "display_name", "output_ttl", "limit"}
    actual = set(item.keys())
    if actual != expected:
        extra = sorted(actual - expected)
        missing = sorted(expected - actual)
        details = []
        if missing:
            details.append(f"missing={missing}")
        if extra:
            details.append(f"extra={extra}")
        raise ValueError(f"Manifest entry #{index} has invalid fields ({', '.join(details)})")

    for field in ("key", "qid", "display_name", "output_ttl"):
        value = item[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Manifest entry #{index} has invalid '{field}'")

    limit = item["limit"]
    if not isinstance(limit, int) or limit <= 0:
        raise ValueError(f"Manifest entry #{index} has invalid 'limit'")

    return item


def load_entity_classes(manifest_path: pathlib.Path | None = None) -> Dict[str, EntityClass]:
    path = manifest_path or pathlib.Path(__file__).with_name(MANIFEST_FILENAME)
    if not path.exists():
        raise ValueError(f"Entity manifest not found: {path}")

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in entity manifest: {path}") from exc

    if not isinstance(raw, list) or not raw:
        raise ValueError("Entity manifest must be a non-empty JSON list")

    by_key: Dict[str, EntityClass] = {}
    qids_seen: set[str] = set()
    outputs_seen: set[str] = set()

    for index, item in enumerate(raw, start=1):
        data = _validate_item(item, index)
        entity = EntityClass(
            key=data["key"],
            qid=data["qid"],
            display_name=data["display_name"],
            output_ttl=data["output_ttl"],
            limit=data["limit"],
        )
        if entity.key in by_key:
            raise ValueError(f"Duplicate key in entity manifest: {entity.key}")
        if entity.qid in qids_seen:
            raise ValueError(f"Duplicate qid in entity manifest: {entity.qid}")
        if entity.output_ttl in outputs_seen:
            raise ValueError(f"Duplicate output_ttl in entity manifest: {entity.output_ttl}")
        by_key[entity.key] = entity
        qids_seen.add(entity.qid)
        outputs_seen.add(entity.output_ttl)

    return by_key


ENTITY_CLASSES: Dict[str, EntityClass] = load_entity_classes()


def all_entities() -> Iterable[EntityClass]:
    return ENTITY_CLASSES.values()


def get_entity(key: str) -> Optional[EntityClass]:
    return ENTITY_CLASSES.get(key)
