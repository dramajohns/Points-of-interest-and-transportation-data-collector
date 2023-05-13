import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import geohash_neighbours #only to be used for the neighbours
import geohash as gh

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
print(get_documents_within_neighboring_geohashes(geohash))