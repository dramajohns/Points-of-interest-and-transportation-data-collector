from py_geohash_any import geohash as gh
import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import geohash as gg

PATH = os.path.realpath(os.path.join(
    os.getcwd(), os.path.dirname(__file__)))
CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'
# Use a service account
cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
firebase_admin.initialize_app(cred)
db = firestore.client()
collection_name= "test_poi"

geohash=gg.encode(39.45765536847036, -0.35550779817092526, 5)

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
    print(precision)
    neighboring_geohashes = gh.neighbors(geohash, precision)
    print(neighboring_geohashes)
    doc={} 
    # get central geohashe
    doc.update(get_documents_within_geohash(geohash))
    for geohash in neighboring_geohashes.values():
        # get neighboring geohashes
        doc.update(get_documents_within_geohash(geohash))

    return(doc)

print(get_documents_within_neighboring_geohashes(geohash))