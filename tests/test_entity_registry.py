from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from entity_registry import load_entity_classes


class EntityRegistryTests(unittest.TestCase):
    def write_manifest(self, data: object) -> pathlib.Path:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        with tmp:
            json.dump(data, tmp)
        self.addCleanup(lambda: pathlib.Path(tmp.name).unlink(missing_ok=True))
        return pathlib.Path(tmp.name)

    def test_loads_valid_manifest(self) -> None:
        path = self.write_manifest(
            [
                {
                    "key": "castles",
                    "qid": "Q23413",
                    "display_name": "castle",
                    "output_ttl": "france_venues.castles.ttl",
                    "limit": 2000,
                },
                {
                    "key": "theaters",
                    "qid": "Q24354",
                    "display_name": "theater",
                    "output_ttl": "france_venues.theaters.ttl",
                    "limit": 2000,
                },
            ]
        )

        classes = load_entity_classes(path)

        self.assertEqual({"castles", "theaters"}, set(classes.keys()))
        self.assertEqual("Q23413", classes["castles"].qid)

    def test_rejects_duplicate_key(self) -> None:
        path = self.write_manifest(
            [
                {
                    "key": "castles",
                    "qid": "Q23413",
                    "display_name": "castle",
                    "output_ttl": "france_venues.castles.ttl",
                    "limit": 2000,
                },
                {
                    "key": "castles",
                    "qid": "Q24354",
                    "display_name": "theater",
                    "output_ttl": "france_venues.theaters.ttl",
                    "limit": 2000,
                },
            ]
        )

        with self.assertRaisesRegex(ValueError, "Duplicate key"):
            load_entity_classes(path)

    def test_rejects_invalid_fields(self) -> None:
        path = self.write_manifest(
            [
                {
                    "key": "castles",
                    "qid": "Q23413",
                    "display_name": "castle",
                    "output_ttl": "france_venues.castles.ttl",
                }
            ]
        )

        with self.assertRaisesRegex(ValueError, "invalid fields"):
            load_entity_classes(path)

    def test_rejects_non_positive_limit(self) -> None:
        path = self.write_manifest(
            [
                {
                    "key": "castles",
                    "qid": "Q23413",
                    "display_name": "castle",
                    "output_ttl": "france_venues.castles.ttl",
                    "limit": 0,
                }
            ]
        )

        with self.assertRaisesRegex(ValueError, "invalid 'limit'"):
            load_entity_classes(path)


if __name__ == "__main__":
    unittest.main()
