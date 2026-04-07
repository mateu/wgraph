# wgraph

Small Wikidata extraction helpers for France venue graphs used in Treb/Fuseki live regression work.

## What this repo tracks
Versioned query logic for extracting focused France venue subsets from Wikidata:
- castles / châteaux → `wd:Q23413`
- theaters → `wd:Q24354`
- museums → `wd:Q33506`
- cinemas → `wd:Q41253`
- theme parks → `wd:Q194195`

Each downloader emits Turtle with the fields that have proven useful for grounded Treb answers:
- venue labels (`rdfs:label`, EN/FR)
- location (`wdt:P131` + labels)
- inception date (`wdt:P571`)
- coordinates (`wdt:P625`)
- heritage status (`wdt:P1435`)
- architect (`wdt:P84` + labels)

## Scripts
- `download-wikidata-castles.py`
- `download-wikidata-theaters.py`
- `download-wikidata-museums.py`
- `download-wikidata-cinemas.py`
- `download-wikidata-themeparks.py`

Shared internals live in `wikidata_venue_downloader.py` (query template + request/write boilerplate) so each downloader stays focused on one venue class.

## Generated outputs
The `france_venues.*.ttl` files are generated artifacts and are intentionally not tracked by git.
Regenerate them by running the corresponding downloader script.

## Typical usage
Generate a fresh dataset:

```bash
python3 download-wikidata-theaters.py
python3 download-wikidata-castles.py
python3 download-wikidata-museums.py
python3 download-wikidata-cinemas.py
python3 download-wikidata-themeparks.py
```

Load a generated Turtle file into the active Fuseki dataset:

```bash
curl -T france_venues.theaters.ttl \
  --header 'Content-Type: text/turtle' \
  'http://192.168.1.200:3030/wikidata_france/data?default'
```

## Notes
- Generated TTL is disposable; the durable part is the query logic.
- Keep this repo lean. If a new venue class proves useful, add a focused downloader rather than mutating one script into a kitchen sink.
