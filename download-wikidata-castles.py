from wikidata_venue_downloader import build_venue_query, download_query_to_ttl


query = build_venue_query("Q23413", limit=2000)
download_query_to_ttl(query, "france_venues.castles.ttl", "castle/château")
