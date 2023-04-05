
import requests
from SPARQLWrapper import SPARQLWrapper, JSON
import urllib.parse

API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="
query='''
SELECT * 
WHERE{ 
    ?s 
    ?p 
    ?o .
} LIMIT 1
'''
    #EXAMPLE: url = "https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query=SELECT%20%2A%20WHERE%7B%20%3Fs%20%3Fp%20%3Fo%20.%7D%20LIMIT%201"

def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}

response = requests.get(sparql_to_url(endpoint,query), headers=headers)

print(response.text)