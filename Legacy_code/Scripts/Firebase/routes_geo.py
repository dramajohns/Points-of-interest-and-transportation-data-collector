import flexpolyline as fp
import os, matplotlib
import pandas as pd
import requests
import json
#ROUTE
import numpy as np
from geopy import distance
import geopy
# import math
# url = 'https://transit.router.hereapi.com/v8/routes'
# params = {
#     'origin': '39.46610926778967,-0.38127311797081337',
#     'destination': '39.45804071065014,-0.3559325209970507',
#     'apiKey': '98MD9pgfHOAGpuIWXdGS75dSl2R5OZwUEkJhgiE3ngk',
#     'return': 'polyline'
# }
# response = requests.get(url, params=params)
# #valencia station : 39.4595, -0.38161
# # Ciudad de las Artes y las Ciencias : 39.459896, -0.35399
# # Extract coordinates from the location field
# ################
# data = json.loads(response.text)

# locations = [(section['departure']['place']['location']['lat'], section['departure']['place']['location']['lng']) for section in data['routes'][0]['sections']]
# polylines = [section['polyline'] for section in data['routes'][0]['sections']]

# # create a pandas DataFrame with the locations and polylines
# df = pd.DataFrame(list(zip(locations, polylines)), columns=['location', 'polyline'])
# df['polyline'] = df['polyline'].apply(fp.decode)
# df[['latitudes', 'longitudes']] = df['polyline'].apply(lambda x: pd.Series(zip(*x)))

# df_geopoints = pd.DataFrame({
#     'latitude': df['latitudes'].explode(),
#     'longitude': df['longitudes'].explode()
# })
# df_geopoints = df_geopoints.reset_index()

def interpolate_coordinates(df,distance_threshold=100, distance_step=50,station_coords=None):
    new_rows = []
    prev_lat, prev_lon, prev_idx = None, None, None
    for idx, row in df.iterrows():
        lat, lon, i = row['latitude'], row['longitude'], row['index']
        if prev_lat is not None and prev_lon is not None and prev_idx == i:
            dist = geopy.distance.distance((prev_lat, prev_lon), (lat, lon)).meters
            if dist > distance_threshold:
                num_points = int(dist / distance_step)
                for j in range(1, num_points):
                    fraction = j / num_points
                    new_lat = prev_lat + fraction * (lat - prev_lat)
                    new_lon = prev_lon + fraction * (lon - prev_lon)
                    new_rows.append({'index': i, 'latitude': new_lat, 'longitude': new_lon})
        prev_lat, prev_lon, prev_idx = lat, lon, i

    new_df = pd.DataFrame(new_rows)
    new_df = pd.concat([df, new_df], ignore_index=True)
    
    if station_coords is not None:
        station_df = pd.DataFrame(station_coords, columns=['latitude', 'longitude'])
        station_df['index'] = -1
        
        new_df = pd.concat([new_df, station_df], ignore_index=True)

    new_df = new_df.drop_duplicates(subset=['latitude', 'longitude'])
    new_df = new_df.reset_index(drop=True)
    new_df = new_df.sort_values(by=['index', 'latitude', 'longitude'])
    return new_df
# route_df = interpolate_coordinates(df_geopoints,70,50,locations)
# print(df_geopoints)
