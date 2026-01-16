# -*- coding: utf-8 -*-
"""
OpenData Germany POI Scraper

Queries OpenData Germany SPARQL endpoint for Points of Interest data
and exports to JSON/GeoJSON formats.
"""
import os
from pathlib import Path
from io import StringIO
from html.parser import HTMLParser

from bs4 import BeautifulSoup
import time
import json
import requests
import urllib.parse
import re
import geohash
import pandas as pd

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

start_time = time.time()

class MLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.strict = False
        self.convert_charrefs= True
        self.text = StringIO()
    def handle_data(self, d):
        self.text.write(d)
    def get_data(self):
        return self.text.getvalue()

def strip_tags(html):
    s = MLStripper()
    s.feed(html)
    return s.get_data()

def json_result_files(all_poi, json_path,geojson_path):
    # create a JSON in firebase format
    json_string = json.dumps(all_poi, indent=0, separators=(',', ': '), ensure_ascii=False)
    # Open the file in write mode
    with open(geojson_path, 'w', encoding='utf-8') as file:
        # Write the cleaned JSON string to the file
        file.write(json_string)

    # Create a GeoJSON FeatureCollection
    geojson_data = {
        "type": "FeatureCollection",
        "features": []
    }
    # Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
    for _ ,network_line in all_poi.items():
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",  # Assuming your data represents lines
                "coordinates": network_line["point"]["geopoint"]
            },
            "properties": { 
                'title':network_line['title']["de"]+'\n'+ network_line['title']["en"],
                'text':strip_tags(network_line["text"]["de"]+'\n'+ network_line['text']["en"]),
                'category':network_line["category"]
            }
        }   
        geojson_data["features"].append(feature)
    json_string = json.dumps(geojson_data, indent=0, separators=(',', ': '), ensure_ascii=False)
    # Open the file in write mode
    with open(json_path, 'w', encoding='utf-8') as file:
        # Write the cleaned JSON string to the file
        file.write(json_string)

def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

# Load postal code data
_postalcode_csv_path = PROJECT_ROOT / 'dataset' / 'postalcode_germany.csv'
csv = pd.read_csv(_postalcode_csv_path) if _postalcode_csv_path.exists() else pd.DataFrame()
def get_state_by_zipcode(zipcode, df=csv) :
    try :    
        # Load the CSV data into a DataFrame        
        # Filter the DataFrame to include only the rows with the specified postal code
        filtered_df = df[df['plz']==zipcode]
        if filtered_df.empty:
            raise Exception("No matching postal codes found.")
        # Iterate through the filtered DataFrame and print the information
        for index, row in filtered_df.iterrows():
            city = row['city']
            county = row['county']
            state = row['state']          
    except Exception:
        city = '??'
        county = '??'
        state = '??'    
    return(city, county, state)

def merge_lists_of_dicts(list1, list2, key):
    merged_dicts = {d[key]['value']: d for d in list1}
    for d in list2:
        if d[key]['value'] not in merged_dicts:
            merged_dicts[d[key]['value']] = d   
    return list(merged_dicts.values())

# API configuration - use environment variable for security
API_KEY = os.environ.get("OPENDATA_GERMANY_API_KEY", "")
if not API_KEY:
    print("Warning: OPENDATA_GERMANY_API_KEY environment variable not set")
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}
endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="
LocalBusiness_Prefix= '<https://semantify.it/ds/uGBhB9lBI/>'
PointOfInterest_Prefix= '<https://semantify.it/ds/sloejGAwT/>'
def query_all_tags():
    query='''
    PREFIX schema: <https://schema.org/>
    PREFIX odta: <https://odta.io/voc/>
    SELECT DISTINCT ?poi (SAMPLE(?about) AS ?name) (SAMPLE(?Description) AS ?info) (SAMPLE(?identifier) AS ?ID) (SAMPLE(?postalCode) AS ?ZIPcode) (SAMPLE(?latitude) AS ?LAT) (SAMPLE(?longitude) AS ?LON) (SAMPLE(?imageURL) AS ?ImgLink) (SAMPLE(?imageLicense) AS ?ImgLicense) (SAMPLE(?copyrightNotice) AS ?CopyRight)
    FROM <https://semantify.it/ds/uGBhB9lBI/>
    WHERE {
                      ?poi schema:name ?about.
                      ?poi schema:description ?description.
                      ?description schema:text ?Description.
                      ?poi schema:identifier ?identifier.

                      ?poi schema:geo ?geo.
                      ?geo schema:latitude ?latitude.
                      ?geo schema:longitude ?longitude.
                      
                      ?poi schema:address ?address.
                      ?address schema:addressCountry ?addressCountry.

                      ?address schema:postalCode ?postalCode.                
                      
                      ?poi schema:image ?image.
                      ?image schema:contentUrl ?imageURL.
                      ?image schema:license ?imageLicense.
                      ?image schema:copyrightNotice ?copyrightNotice.
       }
    GROUP BY ?poi
    '''
    response = requests.get(sparql_to_url(endpoint,query), headers=headers)
    results = response.json()['results']['bindings']
    return results, response.json()
def query_basic_tags():
    query='''
    PREFIX schema: <https://schema.org/>
    PREFIX odta: <https://odta.io/voc/>
    SELECT DISTINCT ?poi (SAMPLE(?about) AS ?name) (SAMPLE(?Description) AS ?info) (SAMPLE(?identifier) AS ?ID) (SAMPLE(?latitude) AS ?LAT) (SAMPLE(?longitude) AS ?LON) 
    FROM <https://semantify.it/ds/uGBhB9lBI/>
    WHERE {
                      ?poi schema:name ?about.
                      ?poi schema:description ?description.
                      ?description schema:text ?Description.
                      ?poi schema:identifier ?identifier.
 
                      ?poi schema:geo ?geo.
                      ?geo schema:latitude ?latitude.
                      ?geo schema:longitude ?longitude.
       }
    GROUP BY ?poi
    '''
    response = requests.get(sparql_to_url(endpoint,query), headers=headers)
    results = response.json()['results']['bindings']
    return results, response.json()

def main():
    results, response_all_tags =query_all_tags()
    results_basic_tags, response_basic_tags =query_basic_tags()
    merged_results = merge_lists_of_dicts(results, results_basic_tags, "ID") 
    all_poi={}
    for poi in merged_results:
        poi_dict={'category':'','address':{'city':'','county':'','state':'', 'country':''},'image':{'artist':'', 'licence':'', 'url':''},'point':{'geohash':'', 'geopoint':'', 'rank':''},'text':{'de':'', 'en':'', 'timestamp':''},'title':{'de':'', 'en':''}, 'view_count':{'de':'', 'en':''}, 'word_count':{'de':'', 'en':''}}
        Id=poi['ID']["value"][8:]
        try:
            zipcode_numeric = re.sub(r'\D', '', poi['ZIPcode']['value'])
            city, county, state = get_state_by_zipcode(int(zipcode_numeric))
        except (KeyError, ValueError, TypeError):
            city, county, state = 'N/A', 'N/A', 'N/A'       
        text_data=poi['info']
        try:
            imageURL=poi['ImgLink']['value']
            imagelicense=poi['ImgLicense']['value']
            copyrightNotice=poi['CopyRight']['value']
        except KeyError:
            copyrightNotice= 'N/A'
            imageURL= 'N/A'
            imagelicense= 'N/A'
        geopoint=[round(float(poi['LON']['value']),5), round(float(poi['LAT']['value']),5)]
        title_data=poi['name']
        try:
            geohash_val = geohash.encode(float(poi['LAT']['value']), float(poi['LON']['value']), precision=9)
        except (KeyError, ValueError, TypeError):
            geohash_val = 'N/A'
        # view_count_data=poi['view_count']
        # word_count_data=poi['word_count']       
        ####### TEXT #######
        try:
            if text_data['xml:lang']=='de':
                poi_dict['text']['de']=text_data['value'].replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')
            elif text_data['xml:lang']=='en':
                poi_dict['text']['en']=text_data['value'].replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')
        except KeyError: 
            poi_dict['text']['de']=text_data.replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')
        ####### ADDRESS #######      
        poi_dict['address']['country']="DE"
        poi_dict['address']['county']=county
        poi_dict['address']['state']=state
        poi_dict['address']['city']=city        
        ####### IMAGE #######
        poi_dict['image']['artist']=copyrightNotice
        poi_dict['image']['licence']=imagelicense
        poi_dict['image']['url']=imageURL    
        ####### TITLE #######
        try :
            if title_data['xml:lang']=='de':
                poi_dict['title']['de']=title_data['value'].replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')
            elif title_data['xml:lang']=='en':
                poi_dict['title']['en']=title_data['value'].replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')
        except KeyError:        
            poi_dict['title']['de']=title_data.replace('\n', ' ').replace('\t', ' ').replace('\"', ' ')     
        ####### point #######
        poi_dict['point']['geopoint']=geopoint
        poi_dict['point']['geohash']=geohash_val    
    ##########################################
        # Add the poi_dict to the all_poi dictionary with title as the key
        all_poi[Id] = poi_dict
    print(poi_dict)   
    end_time = time.time()
    runtime = end_time - start_time
    print(f"Code runtime: {runtime:.6f} seconds")
    # Create output files using relative paths
    output_dir = PROJECT_ROOT / 'dataset'
    output_dir.mkdir(exist_ok=True)
    file_path = output_dir / 'poi_opendata_all.json'
    geojson_path = output_dir / 'poi_opendata_all_geojson.json'
    json_result_files(all_poi, str(file_path), str(geojson_path))
        
if __name__ == "__main__":
    main()