import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import geohash_neighbours #only to be used for the neighbours
import geohash as gg
import pandas as pd
from routes_geo import df_geopoints
PATH = os.path.realpath(os.path.join(
    os.getcwd(), os.path.dirname(__file__)))
CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'
# Use a service account
cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
firebase_admin.initialize_app(cred)
db = firestore.client()

collection_name= "test_poi"
prec=7
# query and return documents inside a geohash
#39.46689297204124, -0.37148000957116817
#lat=39.46689297204124
#long=-0.37148000957116817
#geohash= gg.encode(lat,long,prec)

# query and return documents inside a geohash
def get_documents_within_geohash(geohash):
    docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
    result={}
    for doc in docs:
        result[doc.id]=doc.to_dict()
    return (result)   

## query and return documents inside a geohash and its neighbors (9 geohashes total)
#def get_documents_within_neighboring_geohashes(geohash):
    # Calculate the neighboring geohashes
    #precision=len(geohash)
    #neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
    #print(neighboring_geohashes)
    #doc={} 
    ## get central geohashe
    #doc.update(get_documents_within_geohash(geohash))
    #for geohash in neighboring_geohashes.values():
        ## get neighboring geohashes
        #doc.update(get_documents_within_geohash(geohash))
    #return(doc)

poi_data={}
no_dub={}
for _,route_row in df_geopoints.iterrows():
    route_lat= route_row['latitude']
    route_long= route_row['longitude']
    geohash= gg.encode(route_lat,route_long,prec)
    precision=len(geohash)
    
    neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision) 
    no_dub[geohash]=None
    for geohash in neighboring_geohashes.values():
        no_dub[geohash]=None

for geohash in no_dub.keys():
    documents = get_documents_within_geohash(geohash)
    poi_data.update(documents)

poi_list = []
for index, poi in poi_data.items():
    # extract the desired information
    geohashs = poi['point']['geohash']
    title = poi['title']['es']
    latitude, longitude = gg.decode(geohashs)
    rank=poi['point']['rank']
    poi_dict = {
        'index': index,
        'title': title,
        'latitude': float(latitude),
        'longitude': float(longitude),
        'rank':int(rank)
    } 
    poi_list.append(poi_dict)
poi_df = pd.DataFrame(poi_list)
print(poi_df.head())