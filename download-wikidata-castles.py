import requests

# Castle/château extraction query for France (separate from the original generic downloader)
query = """
CONSTRUCT {
  ?venue a wd:Q23413 ; rdfs:label ?vLabel ; wdt:P131 ?city ;
         wdt:P571 ?date ; wdt:P625 ?gps ; wdt:P1435 ?her ; wdt:P84 ?arc .
  ?city rdfs:label ?cLabel .
  ?arc rdfs:label ?aLabel .
} WHERE {
  ?venue wdt:P31/wdt:P279* wd:Q23413 ; wdt:P17 wd:Q142 ; wdt:P131 ?city .
  OPTIONAL { ?venue rdfs:label ?vLabel . FILTER(LANG(?vLabel) IN ("en", "fr")) }
  OPTIONAL { ?city rdfs:label ?cLabel . FILTER(LANG(?cLabel) IN ("en", "fr")) }
  OPTIONAL { ?venue wdt:P571 ?date . }
  OPTIONAL { ?venue wdt:P625 ?gps . }
  OPTIONAL { ?venue wdt:P1435 ?her . }
  OPTIONAL {
    ?venue wdt:P84 ?arc .
    OPTIONAL { ?arc rdfs:label ?aLabel . FILTER(LANG(?aLabel) IN ("en", "fr")) }
  }
} LIMIT 2000
"""

print("Fetching castle/château graph from Wikidata...")
url = "https://query.wikidata.org/sparql"
# Headers: request Turtle and provide a descriptive User-Agent per Wikidata policy
headers = {
    'Accept': 'text/turtle',
    'User-Agent': 'wgraph-wikidata-downloader/1.0 (https://github.com/mateu/wgraph; mailto:hunter@406mt.org)',
}

response = requests.get(url, params={'query': query}, headers=headers)

if response.status_code == 200:
    with open("france_venues.castles.ttl", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Success! Saved to france_venues.castles.ttl")
else:
    print(f"Error {response.status_code}: {response.text}")
