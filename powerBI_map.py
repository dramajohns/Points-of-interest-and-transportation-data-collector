import os
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import geohash as gg
import math
import pandas as pd
CREDENTIAL = r'C:\STUDY\GITHUB CODES\open_data\run\urbanmonkeys-9ac18-0fac0d4b77a8.json'
# Use a service account
cred = credentials.Certificate(CREDENTIAL)
firebase_admin.initialize_app(cred)
db = firestore.client()
collection_name= "test2_poi"

def get_documents():
    play_go_df= pd.read_csv('C:/STUDY/GITHUB CODES/open_data/dataset/PlayAndGo - Copy.csv')
    docs = db.collection(collection_name).stream()
    result={}
    for doc in docs:
        result[doc.id]=doc.to_dict()
    return play_go_df,result

play_go,firebase_poi=get_documents()
  
def get_dataframe():
    rows = []
    for _, value in firebase_poi.items():
        row = {
            'source': "firebase",
            'poi_longitude': gg.decode(value['point']['geohash'])[1],
            'poi_latitude': gg.decode(value['point']['geohash'])[0],
            'title': value['title'],
            'time': None
        }
        rows.append(row)

    for _, value in play_go.iterrows():
        row = {
            'source': "play&go",
            'poi_longitude': value['longitude'],
            'poi_latitude': value['latitude'],
            'title': value['pointOfInterest'],
            'time' : value ['date']
        }
        rows.append(row)

    poi_df = pd.DataFrame(rows).drop_duplicates('title')
    return poi_df   
        
poi_df=get_dataframe()