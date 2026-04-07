# wgraph

Small Wikidata extraction helpers for France venue graphs used in Treb/Fuseki live regression work.

## Supported entity classes (source of truth)
`entities.json` defines the canonical set of supported venue classes.
`entity_registry.py` loads and validates the manifest (field schema + uniqueness for `key`, `qid`, and `output_ttl`) at import time.

Validate the manifest explicitly:
```bash
python3 validate-entities.py
```

Current classes:
- castles (`wd:Q23413`) → `france_venues.castles.ttl`
- theaters (`wd:Q24354`) → `france_venues.theaters.ttl`
- museums (`wd:Q33506`) → `france_venues.museums.ttl`
- cinemas (`wd:Q41253`) → `france_venues.cinemas.ttl`
- themeparks (`wd:Q194195`) → `france_venues.themeparks.ttl`

## Scripts
Focused wrappers (kept for convenience):
- `download-wikidata-castles.py`
- `download-wikidata-theaters.py`
- `download-wikidata-museums.py`
- `download-wikidata-cinemas.py`
- `download-wikidata-themeparks.py`

Generic + cumulative workflow:
- `download-wikidata.py <entity|all>`
- `build-bundle.py`
- `load-bundle.py`

Shared internals live in `wikidata_venue_downloader.py`.

## Canonical workflow

### 1) Download one entity class
```bash
python3 download-wikidata.py theaters
```

### 2) Download all classes (sequential, one query per class)
```bash
python3 download-wikidata.py all
```

This intentionally runs one query per class instead of one giant multi-entity query to reduce timeout/rate-limit risk.

### 3) Build cumulative deploy bundle
Uses `rdflib` to parse each per-class Turtle file, union triples, and emit a canonical N-Triples bundle.

```bash
python3 -m pip install rdflib   # one-time if missing
python3 build-bundle.py
```

Default output bundle:
- `france_venues.bundle.nt`

### 4) Load bundle into active Fuseki dataset
```bash
python3 load-bundle.py
```

Defaults:
- dataset base: `http://192.168.1.200:3030/wikidata_france`
- data endpoint: `.../data?default`
- SPARQL endpoint: `.../sparql`

`load-bundle.py` reports:
- pre/post total triple counts (when queryable)
- per-class counts for both shapes after load:
  - `?item a wd:Q...`
  - `?item wdt:P31 wd:Q...`
- mismatch marker if `a` and `wdt:P31` counts diverge

## Generated outputs
Generated graph files are disposable artifacts and are intentionally not tracked by git:
- `france_venues.*.ttl`
- `france_venues.bundle.nt`

## Data-shape contract
Per-class generated graphs intentionally include both of these class assertions for each venue row:
- RDF typing: `?item a wd:Q...`
- Wikidata direct instance-of: `?item wdt:P31 wd:Q...`

This keeps downstream consumers compatible whether they query with `a` or `wdt:P31`.

## Notes
- Durable value lives in query + workflow scripts, not generated RDF artifacts.
- If a new class is added, update `entities.json` first and run `python3 validate-entities.py`.
