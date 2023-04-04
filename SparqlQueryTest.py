
import requests
from SPARQLWrapper import SPARQLWrapper, JSON
import urllib.parse

API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"

sparql = SPARQLWrapper(
    "http://vocabs.ardc.edu.au/repository/api/sparql/"
    "csiro_international-chronostratigraphic-chart_geologic-time-scale-2020"
)
sparql.setReturnFormat(JSON)

# gets the first 3 geological ages
# from a Geological Timescale database,
# via a SPARQL endpoint
sparql.setQuery("""
PREFIX schema: <https://schema.org/>
PREFIX gts: <https://proxy.opendatagermany.io/api/ts/v1/kg/sparql/test?type=Event>
SELECT ?id 
WHERE { 
  ?id a schema:Event .
} LIMIT 10
"""
)

query="""
PREFIX schema: <https://schema.org/>
PREFIX gts: <https://proxy.opendatagermany.io/api/ts/v1/kg/sparql/test?type=Event>
SELECT ?id 
WHERE { 
  ?id a schema:Event .
} LIMIT 10
"""
endpoint="http://vocabs.ardc.edu.au/repository/api/sparql/csiro_international-chronostratigraphic-chart_geologic-time-scale-2020"

def sparql_to_url(query, endpoint):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    encoded_endpoint = urllib.parse.quote(endpoint)
    
    # Build the full URL
    url = f"https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query={encoded_query}&default-graph-uri={encoded_endpoint}"
    
    return url


url = "https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query=SELECT%20%2A%20WHERE%7B%20%3Fs%20%3Fp%20%3Fo%20.%7D%20LIMIT%205"
url_2="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query=PREFIX%20schema%3A%20%3Chttps%3A%2F%2Fschema.org%2F%3E%0ASELECT%20%2A%20WHERE%20%7B%0A%20%20%20%20%3Fs%20a%20schema%3ALocalBusiness%20.%0A%20%20%20%20%3Fs%20schema%3Aaddress%20%5Bschema%3AaddressLocality%20%22Vienna%22%5D%20.%0A%7D"

headers = {
    "Accept": "application/x-binary-rdf-results-table",
    "x-api-key": API_KEY
}

response = requests.get(sparql_to_url(query, endpoint), headers=headers)

print(response.text)