import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import geohash_neighbours #only to be used for the neighbours
import geohash as gh
import pandas as pd

PATH = os.path.realpath(os.path.join(
    os.getcwd(), os.path.dirname(__file__)))
CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'
# Use a service account
cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
firebase_admin.initialize_app(cred)
db = firestore.client()
collection_name= "test2_poi"

lat=39.519283648118446
long=-0.4117999961199593
prec=7
geohash= gh.encode(lat,long,prec)

# query and return documents inside a geohash
def get_documents_within_geohash(geohash):
    docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
    result={}
    for doc in docs:
        result[doc.id]=doc.to_dict()
    return (result)   

# query and return documents inside a geohash and its neighbors (9 geohashes total)
def get_documents_within_neighboring_geohashes(geohash):
    # Calculate the neighboring geohashes
    precision=len(geohash)
    neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
    print(neighboring_geohashes)
    doc={} 
    # get central geohashe
    doc.update(get_documents_within_geohash(geohash))
    for geohash in neighboring_geohashes.values():
        # get neighboring geohashes
        doc.update(get_documents_within_geohash(geohash))
    return(doc)

print(geohash)
poi_data=get_documents_within_neighboring_geohashes(geohash)
print(poi_data)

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