# wgraph

Small Wikidata extraction helpers for country-aware venue graphs used in Treb/Fuseki live regression work.

## Supported entity classes (source of truth)
`entity_registry.py` defines the canonical set of supported venue classes:
- castles (`wd:Q23413`)
- theaters (`wd:Q24354`)
- museums (`wd:Q33506`)
- cinemas (`wd:Q41253`)
- themeparks (`wd:Q194195`)

`country_registry.py` defines supported country slugs:
- `france` (`wd:Q142`)
- `spain` (`wd:Q29`)
- `italy` (`wd:Q38`)
- `norway` (`wd:Q20`)

## Scripts
Focused wrappers (kept for convenience, defaults to France):
- `download-wikidata-castles.py`
- `download-wikidata-theaters.py`
- `download-wikidata-museums.py`
- `download-wikidata-cinemas.py`
- `download-wikidata-themeparks.py`

Generic + cumulative workflow:
- `download-wikidata.py <country> <entity|all>`
- `build-bundle.py <country>`
- `load-bundle.py <country>`

Shared internals live in `wikidata_venue_downloader.py`.

## Environment and dependencies
This project uses Python `3.14.3` (see `.python-version`).

Create and activate a venv, then install dependencies:
```bash
python3.14 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

## Canonical workflow

### 1) Download one entity class for one country
```bash
python3 download-wikidata.py france theaters
python3 download-wikidata.py spain museums
```

### 2) Download all classes for one country (sequential, one query per class)
```bash
python3 download-wikidata.py italy all
```

This intentionally runs one query per class instead of one giant multi-entity query to reduce timeout/rate-limit risk.

Legacy contract is still accepted and defaults to France:
```bash
python3 download-wikidata.py theaters
```

Per-entity output naming:
- `<country>_venues.<entity>.ttl`

Examples:
- `france_venues.theaters.ttl`
- `spain_venues.museums.ttl`

### 3) Build cumulative country bundle
Uses `rdflib` to parse each per-class Turtle file, union triples, and emit a canonical N-Triples bundle.

```bash
python -m pip install -r requirements.txt   # one-time setup
python3 build-bundle.py spain
```

Merged output naming:
- `<country>_venues.bundle.nt`

Example:
- `spain_venues.bundle.nt`

### 4) Load bundle into shared Fuseki dataset (country-separated by named graph)
```bash
python3 load-bundle.py france
python3 load-bundle.py spain
```

Defaults:
- dataset base: `http://192.168.1.200:3030/wikidata_venues`
- graph naming: `urn:wgraph:<country>` (for example `urn:wgraph:france`, `urn:wgraph:spain`)
- data endpoint: `.../data?graph=<encoded graph iri>`
- SPARQL endpoint: `.../sparql`

`load-bundle.py` reports:
- pre/post total triple counts across all named graphs
- per-class counts for both shapes after load in the target country graph:
  - `?item a wd:Q...`
  - `?item wdt:P31 wd:Q...`
- mismatch marker if `a` and `wdt:P31` counts diverge

This keeps one shared query target while preserving country separation at graph level.

## Generated outputs
Generated graph files are disposable artifacts and are intentionally not tracked by git:
- `<country>_venues.*.ttl`
- `<country>_venues.bundle.nt`

## Data-shape contract
Per-class generated graphs intentionally include both of these class assertions for each venue row:
- RDF typing: `?item a wd:Q...`
- Wikidata direct instance-of: `?item wdt:P31 wd:Q...`
- Country assertion: `?item wdt:P17 wd:<country-qid>`

This keeps downstream consumers compatible whether they query with `a` or `wdt:P31` and enables country-aware disambiguation in one shared dataset.

## Notes
- Durable value lives in query + workflow scripts, not generated RDF artifacts.
- If a new class is added, update `entity_registry.py` first.
- If a new country is added, update `country_registry.py`.
