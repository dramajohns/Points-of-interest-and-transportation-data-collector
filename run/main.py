import geohash as gg
import pandas as pd
import flexpolyline as fp
import requests
import json
#ROUTE
import geohash_neighbours
from geopy import distance
from firebase_admin import credentials
from firebase_admin import firestore
import firebase_admin
import os
from line_ranking import value_of_points

def interpolate_coordinates(df,distance_threshold=100, distance_step=50,station_coords=None):
    new_rows = []
    prev_lat, prev_lon, prev_idx = None, None, None
    for idx, row in df.iterrows():
        lat, lon, i = row['latitude'], row['longitude'], row['index']
        if prev_lat is not None and prev_lon is not None and prev_idx == i:
            dist = distance.geodesic((prev_lat, prev_lon), (lat, lon)).meters
            #dist = geopy.distance.distance((prev_lat, prev_lon), (lat, lon)).meters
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

# def get_polyline_data(url,params):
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
    
    # route_df = interpolate_coordinates(df_geopoints,70,50,locations)
    # print(route_df)
    # return route_df


# def get_documents_within_geohash(geohash):
#     docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
#     result={}
#     for doc in docs:
#         result[doc.id]=doc.to_dict()
#     return result
def get_route_points(url,params):
    response = requests.get(url, params=params)
    #valencia station : 39.4595, -0.38161
    # Ciudad de las Artes y las Ciencias : 39.459896, -0.35399
    # Extract coordinates from the location field
    ################
    data = json.loads(response.text)

    locations = [(section['departure']['place']['location']['lat'], section['departure']['place']['location']['lng']) for section in data['routes'][0]['sections']]
    polylines = [section['polyline'] for section in data['routes'][0]['sections']]

    # create a pandas DataFrame with the locations and polylines
    df = pd.DataFrame(list(zip(locations, polylines)), columns=['location', 'polyline'])
    df['polyline'] = df['polyline'].apply(fp.decode)
    df[['latitudes', 'longitudes']] = df['polyline'].apply(lambda x: pd.Series(zip(*x)))

    df_geopoints = pd.DataFrame({
        'latitude': df['latitudes'].explode(),
        'longitude': df['longitudes'].explode()
    })
    df_geopoints = df_geopoints.reset_index()
    route_df = interpolate_coordinates(df_geopoints,70,50,locations)
    return route_df
    
    #change for interploation
    #route_df=df_geopoints
def get_pois_on_route(route_df):

    no_dub={}
    prec=7
    for _,route_row in route_df.iterrows():
        route_lat= route_row['latitude']
        route_long= route_row['longitude']
        geohash= gg.encode(route_lat,route_long,prec)
        precision=len(geohash)
        neighboring_geohashes = geohash_neighbours.neighbors(geohash, precision)
        no_dub[geohash]=None
        for geohash in neighboring_geohashes.values():
            no_dub[geohash]=None

    poi_data={}
    for geohash in no_dub:
        docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
        for doc in docs:
            poi_data[doc.id]=doc.to_dict()

    poi_list = []
    for index, poi in poi_data.items():
        # extract the desired information
        geohashs = poi['point']['geohash']
        title = poi['title']['es']
        latitude, longitude = gg.decode(geohashs)
        rank=poi['point']['rank']
        poi_dict = {
            'index': index,
            'title': title,
            'latitude': float(latitude),
            'longitude': float(longitude),
            'rank':int(rank)
        } 
        poi_list.append(poi_dict)
    poi_df = pd.DataFrame(poi_list)
    return poi_df

def get_distances_and_ranks(poi_df):
    POI=poi_df
    rank_df = pd.DataFrame(columns=['route_latitude', 'route_longitude', 'poi_latitude', 'poi_longitude', 'title', 'rank','distance'])

    # Iterate over each row in route_df
    for _, route_row in route_df.iterrows():
        route_coords = (route_row['latitude'], route_row['longitude'])
        nearest_poi_dist = float('inf')  # Initialize with a very large value
        nearest_poi_index = None
        nearest_poi_coords = None
    
        # Iterate over each row in POI
        for idx, poi_row in POI.iterrows():
            poi_coords = (poi_row['latitude'], poi_row['longitude'])
            dist = distance.distance(route_coords, poi_coords).meters
            
            # Check if the current POI is closer to the route than the previously nearest POI
            if dist < nearest_poi_dist:
                nearest_poi_dist = dist
                nearest_poi_index = idx
                nearest_poi_coords = poi_coords
        
        # Add the nearest POI details to rank_df
        if nearest_poi_index is not None:
            poi_title = POI.loc[nearest_poi_index, 'title']
            poi_rank = POI.loc[nearest_poi_index, 'rank']
            poi_value = value_of_points(route_coords, nearest_poi_coords, poi_rank)
            row = pd.DataFrame({
                'route_latitude': [route_row['latitude']],
                'route_longitude': [route_row['longitude']],
                'poi_latitude': [nearest_poi_coords[0]],
                'poi_longitude': [nearest_poi_coords[1]],
                'title': [poi_title],
                'rank': [poi_rank],
                'value': [poi_value],
                'distance':[distance.geodesic((route_row['latitude'],route_row['longitude']), (nearest_poi_coords[0],nearest_poi_coords[1])).meters]
            })
            rank_df = pd.concat([rank_df, row], ignore_index=True)
            # Remove the assigned poi from POI
            POI = POI.drop(nearest_poi_index)
    return rank_df

if __name__ == "__main__":
    PATH = os.path.realpath(os.path.join(
        os.getcwd(), os.path.dirname(__file__)))
    CREDENTIAL = 'urbanmonkeys-9ac18-0fac0d4b77a8.json'
    # Use a service account
    cred = credentials.Certificate(os.path.join(PATH, CREDENTIAL))
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    collection_name= "test_poi"
    
    url = 'https://transit.router.hereapi.com/v8/routes'
    params = {
        'origin': '39.46610926778967,-0.38127311797081337',
        'destination': '39.45804071065014,-0.3559325209970507',
        'apiKey': '98MD9pgfHOAGpuIWXdGS75dSl2R5OZwUEkJhgiE3ngk',
        'return': 'polyline'
    }

    route_df= get_route_points(url,params)
    poi_df=get_pois_on_route(route_df)
    rank_df=get_distances_and_ranks(poi_df)

    # Display the resulting rank_df
    print(rank_df)
    route_score=0
    for _, rank_row in rank_df.iterrows():
        route_score+= rank_row['value']
    print(route_score)