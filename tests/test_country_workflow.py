from __future__ import annotations

import unittest

from country_registry import COUNTRIES, get_country
from entity_registry import ENTITY_CLASSES, bundle_output_nt, entity_output_ttl
from graph_registry import country_graph_iri
from wikidata_venue_downloader import build_venue_query


class CountryWorkflowTests(unittest.TestCase):
    def test_country_registry_contains_required_slugs(self) -> None:
        for slug, qid in {
            "france": "Q142",
            "spain": "Q29",
            "italy": "Q38",
            "norway": "Q20",
        }.items():
            country = get_country(slug)
            self.assertIsNotNone(country, f"Country slug {slug!r} not found in registry")
            if country is None:
                continue
            self.assertEqual(country.qid, qid)

        self.assertGreaterEqual(len(COUNTRIES), 4)

    def test_country_specific_output_names(self) -> None:
        self.assertEqual(entity_output_ttl("spain", "museums"), "spain_venues.museums.ttl")
        self.assertEqual(bundle_output_nt("italy"), "italy_venues.bundle.nt")

    def test_country_named_graph_iri(self) -> None:
        self.assertEqual(country_graph_iri("france"), "urn:wgraph:france")
        self.assertEqual(country_graph_iri("spain"), "urn:wgraph:spain")

    def test_query_includes_country_constraint_and_output_shape(self) -> None:
        entity = ENTITY_CLASSES["theaters"]
        query = build_venue_query(entity.qid, country_qid="Q29", limit=123)

        self.assertIn("wdt:P17 wd:Q29", query)
        self.assertIn("CONSTRUCT", query)
        self.assertIn("wdt:P31 wd:Q24354", query)
        self.assertIn("LIMIT 123", query)


if __name__ == "__main__":
    unittest.main()
