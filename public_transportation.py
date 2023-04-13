# -*- coding: utf-8 -*-
"""
Created on Tue Apr 11 09:44:29 2023

@author: fedib
"""

# -*- coding: utf-8 -*-
"""
Created on Sun Apr  9 18:17:12 2023

@author: fedib
"""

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

response = requests.get(sparql_to_url(endpoint,query), headers=headers)
print(response.text)



results = response.json()['results']['bindings']

for result in results:
    poi_id = result['PointOfInterest']['value']
    poi_name = result['name']['value']
    print(f"{poi_name} ({poi_id})")
    #EXAMPLE: url = "https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query=SELECT%20%2A%20WHERE%7B%20%3Fs%20%3Fp%20%3Fo%20.%7D%20LIMIT%201"

def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url