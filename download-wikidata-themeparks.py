from wikidata_venue_downloader import build_venue_query, download_query_to_ttl


query = build_venue_query("Q194195", limit=3000)
download_query_to_ttl(query, "france_venues.themeparks.ttl", "theme park")
