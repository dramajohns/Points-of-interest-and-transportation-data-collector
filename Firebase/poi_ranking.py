import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import time
import geohash as gh
import os
import concurrent.futures
import math

if __name__ == "__main__":
  
    PATH = os.path.realpath(os.path.join(
        os.getcwd(), os.path.dirname(__file__)))
    CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'

    # Use a service account
    cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
    firebase_admin.initialize_app(cred)

    db = firestore.client()

    collection_name= "test2_poi"
  



#A example data query test2 is only leading to a small dataset. We will use test_poi for the real deal. Please do not use the "read all", below for that.

    # print(f"Update run started")
    # # get reference to document

    # docs = db.collection(collection_name).stream()

    # #Create a thread pool with 10 worker threads - on first test run this produced up to 10k files per minute. As the limit is 500 ops per second we should be able to increase by a factor of 3. updated to 20 to account for reads ongoing
    # with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
    #     # Submit each document to the thread pool
    #     counter=0
    #     futures=[executor.submit(update_document, doc_id = doc.id, doc_data = doc.to_dict())for doc in docs]
    #     # Wait for all threads to complete
    #     concurrent.futures.wait(futures)


    # print(f"Update run complete")
