from py_geohash_any import geohash as gh
import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin

PATH = os.path.realpath(os.path.join(
    os.getcwd(), os.path.dirname(__file__)))
CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'
# Use a service account
cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
firebase_admin.initialize_app(cred)
db = firestore.client()
collection_name= "test2_poi"
geohash = 'ezp8r'

# query and return documents inside a geohash
def get_documents_within_geohash(geohash,precision=5):
    docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
    result=[]
    for doc in docs:
        result.append(doc.to_dict())
    return (result)   

# query and return documents inside a geohash and its neighbors (9 geohashes total)
def get_documents_within_neighboring_geohashes(geohash,precision=5):
    # Calculate the neighboring geohashes
    neighboring_geohashes = gh.neighbors(geohash, precision)  
    doc=[] 
    # get central geohashe
    doc.extend(get_documents_within_geohash(geohash,precision))
    for geohash in neighboring_geohashes.values():
        # get neighboring geohashes
        doc.extend(get_documents_within_geohash(geohash,precision))

    return(doc)


get_documents_within_neighboring_geohashes(geohash,precision=5)