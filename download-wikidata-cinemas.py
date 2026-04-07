from wikidata_venue_downloader import build_venue_query, download_query_to_ttl


query = build_venue_query("Q41253", limit=3000)
download_query_to_ttl(query, "france_venues.cinemas.ttl", "cinema")
