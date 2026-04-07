from wikidata_venue_downloader import build_venue_query, download_query_to_ttl


query = build_venue_query("Q33506", limit=2000)
download_query_to_ttl(query, "france_venues.museums.ttl", "museum")
