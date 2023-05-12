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



#TODO:
# 1. Can we get all bus lines in a city, including stops
# 2. Divide the bus line into single points to query and match the pois
# 3. match and assign the pois to places on the route, then we use the ranking
# 4. Get full evaluation for the busline - how is the sightseeing quality?
# 5. break it down into the stops, so how valuable is the line between 2 stops
# 6. Output - Put it on a Map?? Can we do it? how?

# Outputs for Tuesday: 
# 1. Bus line/ tram line ranking
# 2. Break busline into parts between stops, assign value to the line between (based on ranking), show the sights and distance to the sights. Output format:
    # Busline 100: Ranking
    #   Stop 1: 
    #   Sights: Place A, POI-Rank, Distance; Place B, Place B, POI-Rank, Distance
    #   Stop 2:
    #   Sights: Place A, POI-Rank, Distance; Place B, Place B, POI-Rank, Distance
    #   Last stop
    # Busline 2: Ranking
    # ...