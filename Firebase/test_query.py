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


# Define the latitude and longitude of the location
#latitude = 40.7128 # Example latitude for New York City
#longitude = -74.0060 # Example longitude for New York City

# Calculate the geohash for the location
geohash = 'ezp8r'
# Calculate the neighboring geohashes
neighboring_geohashes = gh.neighbors(geohash, 5)

docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()

# Print the results

for doc in docs:
    doc_data=doc.to_dict()
    print(doc_data)

