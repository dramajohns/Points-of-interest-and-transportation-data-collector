# -*- coding: utf-8 -*-
import requests
import urllib.parse

API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}

endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="
query='''
PREFIX schema: <https://schema.org/>
PREFIX odta: <https://odta.io/voc/>

SELECT ?PointOfInterest ?name ?text ?latitude ?longitude ?city ?country
WHERE {
  ?poi a odta:PointOfInterest ;
       schema:name ?name ;
       schema:address [
                     schema:addressLocality ?city ;
                     schema:addressCountry ?country ;
                     schema:postalCode ?postalCode
                   ] ;
       schema:description [
                     schema:text ?text; 

                   ];
       schema:geo [
         schema:latitude ?latitude ;
         schema:longitude ?longitude
       ]
   FILTER (CONTAINS(LCASE(?name), "bahnhof") && CONTAINS(LCASE(?city),"roigheim"))
}
LIMIT 1
'''
def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

response = requests.get(sparql_to_url(endpoint,query), headers=headers)
print(response.text)