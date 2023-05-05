# -*- coding: utf-8 -*-
import os, matplotlib
import pandas as pd
import requests
import urllib.parse
import json
API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}

endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="

def get_poi_in_radius(radius: float, lat: float, long: float,limit: int) -> str:
    from math import cos, radians
    import haversine as hs
    lat_offset = radius / 111
    long_offset = radius / (111 * cos(radians(lat)))
    min_lat = lat - lat_offset
    max_lat = lat + lat_offset
    min_long = long - long_offset
    max_long = long + long_offset
    
    query = f"""
    PREFIX schema: <https://schema.org/>
    PREFIX odta: <https://odta.io/voc/>

    SELECT ?name ?identifier?latitude ?longitude
    WHERE {{
      ?poi a odta:PointOfInterest ;
       schema:name ?name ;
       schema:identifier ?identifier ;
       schema:geo [
       schema:latitude ?latitude ;
       schema:longitude ?longitude
       ] ;
         schema:geo [
         schema:latitude ?latitude ;
         schema:longitude ?longitude
       ] .
      FILTER (?latitude > {min_lat} && ?latitude < {max_lat} && ?longitude > {min_long} && ?longitude < {max_long})
      }}
      LIMIT {limit}
    """
    return query

def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

query=get_poi_in_radius(2, 53.86937805, 10.68614943965544,150)
response = requests.get(sparql_to_url(endpoint,query), headers=headers)
json_data = json.dumps(response.json())
df = pd.json_normalize(json.loads(json_data), record_path=['results', 'bindings'], meta=['head',])
keep_columns = ['identifier.value','latitude.value','longitude.value']
df = df.loc[:, keep_columns]
print(df)
