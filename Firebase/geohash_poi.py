# import os
# from firebase_admin import credentials
# from firebase_admin import firestore
# import firebase_admin
# import geohash_neighbours #only to be used for the neighbours

# # query and return documents inside a geohash

# ## query and return documents inside a geohash and its neighbors (9 geohashes total)
# #def get_documents_within_neighboring_geohashes(geohash):
#     # Calculate the neighboring geohashes
#     #precision=len(geohash)
#     #neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
#     #print(neighboring_geohashes)
#     #doc={} 
#     ## get central geohashe
#     #doc.update(get_documents_within_geohash(geohash))
#     #for geohash in neighboring_geohashes.values():
#         ## get neighboring geohashes
#         #doc.update(get_documents_within_geohash(geohash))
#     #return(doc)

# poi_data={}
# no_dub={}
# for _,route_row in df_geopoints.iterrows():
#     route_lat= route_row['latitude']
#     route_long= route_row['longitude']
#     geohash= gg.encode(route_lat,route_long,prec)
#     precision=len(geohash)
    
#     neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision) 
#     no_dub[geohash]=None
#     for geohash in neighboring_geohashes.values():
#         no_dub[geohash]=None

# for geohash in no_dub.keys():
#     documents = get_documents_within_geohash(geohash)
#     poi_data.update(documents)

# poi_list = []
# for index, poi in poi_data.items():
#     # extract the desired information
#     geohashs = poi['point']['geohash']
#     title = poi['title']['es']
#     latitude, longitude = gg.decode(geohashs)
#     rank=poi['point']['rank']
#     poi_dict = {
#         'index': index,
#         'title': title,
#         'latitude': float(latitude),
#         'longitude': float(longitude),
#         'rank':int(rank)
#     } 
#     poi_list.append(poi_dict)
# poi_df = pd.DataFrame(poi_list)
# print(poi_df.head())