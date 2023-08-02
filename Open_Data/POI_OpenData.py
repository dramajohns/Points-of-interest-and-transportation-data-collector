import json
import requests
import urllib.parse


def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url


API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}
endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="

def query_with_address_region(address_region_name):
    query='''
    PREFIX schema: <https://schema.org/>
    PREFIX odta: <https://odta.io/voc/>
    SELECT ?about ?text ?latitude ?longitude ?city ?postalCode ?countryName ?imageURL ?imageLicense ?authorName ?copyrightNotice ?addressRegion
    FROM <https://semantify.it/ds/sloejGAwT/>
    WHERE {
                      ?poi schema:name ?about.
                      ?poi schema:description ?description.
                      ?description schema:text ?text.
                                        
                      ?poi schema:geo ?geo.
                      ?geo schema:latitude ?latitude.
                      ?geo schema:longitude ?longitude.
                      
                      ?poi schema:address ?address.
                      ?address schema:addressLocality ?city.
                      ?address schema:postalCode ?postalCode.
                      ?address schema:addressRegion ?addressRegion.
                      ?address schema:addressCountry ?addressCountry.
                      ?addressCountry schema:name ?countryName.
                      
                      ?poi schema:image ?image.
                      ?image schema:contentUrl ?imageURL.
                      ?image schema:license ?imageLicense.
                      ?image schema:copyrightNotice ?copyrightNotice.  
                      
                      FILTER  (?addressRegion['value']), "{address_region_name}"
             }
    LIMIT 10
    '''
    response = requests.get(sparql_to_url(endpoint,query), headers=headers)
    print(response.text)
    results = response.json()['results']['bindings']
    return results

address_region_name = "Bayern"
results=query_with_address_region(address_region_name)


all_poi={}
for poi in results:
    poi_dict={'category':'', 'country':'','image':{'artist':'', 'licence':'', 'url':''},'point':{'geohash':'', 'geopoint':'', 'rank':''},'text':{'de':'', 'en':'', 'timestamp':''},'title':{'de':'', 'en':''}, 'view_count':{'de':'', 'en':''}, 'word_count':{'de':'', 'en':''}}
    
    countryName=poi['countryName']
    text_data=poi['about']
    imageURL=poi['imageURL']
    imagelicense=poi['imageLicense']
    copyrightNotice=poi['copyrightNotice']
    geopoint=[poi['latitude']['value'], poi['longitude']['value']]
    title_data=poi['name']
    # view_count_data=poi['view_count']
    # word_count_data=poi['word_count']
    
    ####### TEXT #######
    
    if text_data['xml:lang']=='de':
        poi_dict['text']['de']=text_data['value']
    elif text_data['xml:lang']=='en':
        poi_dict['text']['en']=text_data['value']
    
    ####### COUNTRY #######
    
    poi_dict['country']=countryName['value']

    ####### IMAGE #######

    poi_dict['image']['artist']=copyrightNotice['value']
    poi_dict['image']['licence']=imagelicense['value']
    poi_dict['image']['url']=imageURL['value']
    
    ####### TITLE #######
    
    if title_data['xml:lang']=='de':
        poi_dict['title']['de']=title_data['value']
    elif text_data['xml:lang']=='en':
        poi_dict['title']['en']=title_data['value']       
    
    ####### point #######
    
    poi_dict['point']['geopoint']=geopoint
        
    # Add the poi_dict to the all_poi dictionary with title as the key
    
    if text_data['xml:lang']=='en':
        all_poi[title_data['value']] = poi_dict
    elif text_data['xml:lang']=='de':
        all_poi[title_data['value']] = poi_dict
print(poi_dict)

json_string = json.dumps(all_poi, indent=4, separators=(',', ': '))


