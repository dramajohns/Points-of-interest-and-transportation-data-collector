# import os
# from firebase_admin import credentials
# from firebase_admin import firestore
# import firebase_admin
# import geohash_neighbours #only to be used for the neighbours
# import geohash as gg
# import pandas as pd
# from routes_geo import df_geopoints

# # query and return documents inside a geohash
# def get_documents_within_geohash(geohash):
#     docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
#     result={}
#     for doc in docs:
#         result[doc.id]=doc.to_dict()
#     return (result)   

# # query and return documents inside a geohash and its neighbors (9 geohashes total)
# def get_documents_within_neighboring_geohashes(geohash):
#     # Calculate the neighboring geohashes
#     precision=len(geohash)
#     neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
#     neighboring_geohashes['m']=geohash
#     print(neighboring_geohashes)
#     return neighboring_geohashes

# def remove_duplicate_geohashes(geohashes):
#     cleangeohashes= list(geohashes.values())
#     return cleangeohashes
#     doc={} 
#     # get central geohashe
#     doc.update(get_documents_within_geohash(geohash))
#     for geohash in neighboring_geohashes.values():
#         # get neighboring geohashes
#         doc.update(get_documents_within_geohash(geohash))
#     return(doc)



# if __name__ == "__main__":

#     # query and return documents inside a geohash
#     #39.46689297204124, -0.37148000957116817
#     #lat=39.46689297204124
#     #long=-0.37148000957116817
#     #geohash= gg.encode(lat,long,prec)

#     collection_name= "test_poi"
#     prec=7
#     poi_data={}
#     no_dub={}
#     for _,route_row in df_geopoints.iterrows():
#         route_lat= route_row['latitude']
#         route_long= route_row['longitude']
#         geohash= gg.encode(route_lat,route_long,prec)
#         print(geohash)
#         neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
#         no_dub[geohash]=None
#         for geohash in neighboring_geohashes.values():
#             no_dub[geohash]=None

#     #[geohash]=get_documents_within_neighboring_geohashes(geohash)
#     for geohash in no_dub.keys():
#         documents = get_documents_within_geohash(geohash)
#         poi_data[geohash] = documents

#     poi_list = []
#     for index, poi in poi_data.items():
#         # extract the desired information
#         geohashs = poi['point']['geohash']
#         title = poi['title']['es']
#         latitude, longitude = gg.decode(geohashs)
#         rank=poi['point']['rank']
#         poi_dict = {
#             'index': index,
#             'title': title,
#             'latitude': float(latitude),
#             'longitude': float(longitude),
#             'rank':int(rank)
#         } 
#         poi_list.append(poi_dict)
#     poi_df = pd.DataFrame(poi_list)
#     print(poi_df.head())