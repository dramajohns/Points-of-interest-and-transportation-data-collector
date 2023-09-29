
# from geopy import distance
# import pandas as pd
# from routes_geo import route_df
# from geohash_poi import poi_df
# from line_ranking import value_of_points
# # Create an empty dataframe to store the results
# rank_df = pd.DataFrame(columns=['route_latitude', 'route_longitude', 'poi_latitude', 'poi_longitude', 'title', 'rank','distance'])

# POI=poi_df
# # Iterate over each row in route_df
# for _, route_row in route_df.iterrows():
#     route_coords = (route_row['latitude'], route_row['longitude'])
#     nearest_poi_dist = float('inf')  # Initialize with a very large value
#     nearest_poi_index = None
#     nearest_poi_coords = None
    
#     # Iterate over each row in POI
#     for idx, poi_row in POI.iterrows():
#         poi_coords = (poi_row['latitude'], poi_row['longitude'])
#         dist = distance.geodesic(route_coords, poi_coords).meters
        
#         # Check if the current POI is closer to the route than the previously nearest POI
#         if dist < nearest_poi_dist:
#             nearest_poi_dist = dist
#             nearest_poi_index = idx
#             nearest_poi_coords = poi_coords
    
#     # Add the nearest POI details to rank_df
#     if nearest_poi_index is not None:
#         poi_title = POI.loc[nearest_poi_index, 'title']
#         poi_rank = POI.loc[nearest_poi_index, 'rank']
#         poi_value = value_of_points(route_coords, nearest_poi_coords, poi_rank)
#         row = pd.DataFrame({
#             'route_latitude': [route_row['latitude']],
#             'route_longitude': [route_row['longitude']],
#             'poi_latitude': [nearest_poi_coords[0]],
#             'poi_longitude': [nearest_poi_coords[1]],
#             'title': [poi_title],
#             'rank': [poi_rank],
#             'value': [poi_value],
#             'distance':[distance.geodesic((route_row['latitude'],route_row['longitude']), (nearest_poi_coords[0],nearest_poi_coords[1])).meters]
#         })
#         rank_df = pd.concat([rank_df, row], ignore_index=True)
        
#         # Remove the assigned poi from POI
#         POI = POI.drop(nearest_poi_index)

# # Display the resulting rank_df
# print(rank_df)
