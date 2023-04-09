import ssl
import requests
from SPARQLWrapper import SPARQLWrapper, JSON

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
PREFIX gts: https://proxy.opendatagermany.io/api/ts/v1/kg/sparql/test?type=Event
SELECT ?id 
WHERE{ 
  ?id a schema:$TYPE .
} LIMIT 10
"""
)                

# url = "https://proxy.opendatagermany.io/api/cam/users/me"
url = "https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query=SELECT%20%2A%20WHERE%7B%20%3Fs%20%3Fp%20%3Fo%20.%7D%20LIMIT%205"

headers = {
    "Accept": "application/x-binary-rdf-results-table",
    # "page-size": "10",
    # "page": "0",
    # "X-HOP": "1",
    # "inLang": "de",
    "x-api-key": API_KEY

}


# response = requests.get(url, data=payload, headers=headers)
response = requests.get(url, headers=headers)

print(response.text)