# -*- coding: utf-8 -*-
"""
Created on Sun Apr  9 18:17:12 2023

@author: fedib
"""
import os, pandas, matplotlib
import requests
import urllib.parse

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

    SELECT ?PointOfInterest ?name ?description ?city ?latitude ?longitude
    WHERE {{
      ?poi a odta:PointOfInterest ;
       schema:name ?name ;
       schema:description ?description;
       schema:geo [
       schema:latitude ?latitude ;
       schema:longitude ?longitude
       ] ;
       schema:address [
       schema:addressLocality ?city
                     ];
         schema:geo [
         schema:latitude ?latitude ;
         schema:longitude ?longitude
       ] .
      FILTER (?latitude > {min_lat} && ?latitude < {max_lat} && ?longitude > {min_long} && ?longitude < {max_long})
    """
    haversine.hs()
    query+= f"""
    }}
    ORDER BY ((2 * (SQRT(POWER(SIN((?latitude - {lat})/2), 2) + COS(?latitude) * COS({lat}) * POWER(SIN((?longitude - {long})/2), 2))) * 6371))
    LIMIT {limit}
    """
    return query

def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

query=get_poi_in_radius(1, 53.86937805, 10.68614943965544,4)
response = requests.get(sparql_to_url(endpoint,query), headers=headers)
print(response.text)