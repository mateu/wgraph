#!/usr/bin/env python3
import sys

from wikidata_venue_downloader import download_entity_by_key


status = download_entity_by_key("themeparks")
raise SystemExit(0 if status == 200 else 1)
