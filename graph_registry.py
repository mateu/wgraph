"""Helpers for graph naming conventions."""

from __future__ import annotations


def country_graph_iri(country_slug: str) -> str:
    return f"urn:wgraph:{country_slug}"
