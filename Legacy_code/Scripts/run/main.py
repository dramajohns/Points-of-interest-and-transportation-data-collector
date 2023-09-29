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
from navitia_client import Client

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

def get_route_points(url,params):
    response = requests.get(url, params=params)
    #valencia station : 39.4595, -0.38161
    # Ciudad de las Artes y las Ciencias : 39.459896, -0.35399
    # Extract coordinates from the location field
    ################
    data = json.loads(response.text)
    print(data)

    locations = [(section['departure']['place']['location']['lat'], section['departure']['place']['location']['lng']) for section in data['routes'][0]['sections']]
    polylines = [section['polyline'] for section in data['routes'][0]['sections']]

    stations_dict = {}
    for section in data['routes'][0]['sections']:
                idx = section['id']
                lat = section['departure']['place']['location']['lat']
                lng = section['departure']['place']['location']['lng']
                stations_dict[idx] = (lat, lng)            
    # create a pandas DataFrame with the locations and polylines
    df = pd.DataFrame(list(zip(locations, polylines)), columns=['location', 'polyline'])
    df['polyline'] = df['polyline'].apply(fp.decode)
    df[['latitudes', 'longitudes']] = df['polyline'].apply(lambda x: pd.Series(zip(*x)))

    df_geopoints = pd.DataFrame({
        'latitude': df['latitudes'].explode(),
        'longitude': df['longitudes'].explode()
    })
    df_geopoints = df_geopoints.reset_index()
    geopoints_list = df_geopoints.to_dict(orient='records')

    route_df = interpolate_coordinates(geopoints_list,70,50,locations)
    return route_df
    
    #change for interploation
    #route_df=df_geopoints
def get_documents_within_geohash(geohash):
    docs = db.collection(collection_name).where('point.geohash', ">=", geohash).where('point.geohash', "<", geohash + u"\uf8ff").stream()
    result={}
    for doc in docs:
        result[doc.id]=doc.to_dict()
    return (result)   
    
def get_pois_on_route(poly):
    latitude = [coord[1] for coord in poly[0]]
    longitude = [coord[0] for coord in poly[0]]
    # Create DataFrame
    route_df = pd.DataFrame({'latitude': latitude, 'longitude': longitude})
    #POI=poi_df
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
    for geohash in no_dub.keys():
        documents = get_documents_within_geohash(geohash)
        poi_data.update(documents)

    poi_list = []
    for index, poi in poi_data.items():
        # extract the desired information
        geohashs = poi['point']['geohash']
        title = poi['title']['it']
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

def get_distances_and_ranks(poi_df,poly):

    latitude = [coord[1] for coord in poly[0]]
    longitude = [coord[0] for coord in poly[0]]
    # Create DataFrame
    route_df = pd.DataFrame({'latitude': latitude, 'longitude': longitude})
    #POI=poi_df
    rank_df = pd.DataFrame(columns=['route_latitude', 'route_longitude', 'poi_latitude', 'poi_longitude', 'title', 'rank','value','distance'])
    # Iterate over each row in POI
    for poi_index, poi_row in poi_df.iterrows():
            poi_coords = (poi_row['latitude'], poi_row['longitude'])
            nearest_route_dist = float('inf')  # Initialize with a very large value
            nearest_route_index = None
            nearest_route_coords = None
            # Iterate over each row in route_df
            for route_index, route_row in route_df.iterrows():
                route_coords = (route_row['latitude'], route_row['longitude'])
                dist = distance.distance(route_coords, poi_coords).meters
            
                
                        # Check if the current POI is closer to the route than the previously nearest POI
                if dist < nearest_route_dist:
                            nearest_route_dist = dist
                            nearest_route_index = route_index
                            nearest_route_coords = route_coords
        
            # Add the nearest POI details to rank_df
            if nearest_route_index is not None:
                poi_title = poi_row['title']
                poi_rank = poi_row['rank']
                poi_value = value_of_points(poi_coords, nearest_route_coords, poi_rank)
                row = pd.DataFrame({
                    'route_latitude': [nearest_route_coords[0]],
                    'route_longitude': [nearest_route_coords[1]],
                    'poi_latitude': [poi_coords[0]],
                    'poi_longitude': [poi_coords[1]],
                    'title': [poi_title],
                    'rank': [poi_rank],
                    'value': [poi_value],
                    'distance':[nearest_route_dist]
                })
                rank_df = pd.concat([rank_df, row], ignore_index=True)
                # Remove the assigned poi from POI
                poi_df = poi_df.drop(poi_index)
    return rank_df


def get_data_from_naitia(url):
    client = Client(user='8c2711c4-4173-496b-9101-6a9fecd2170e')

    # Compute a custom request (raw_url, and extra_params):
    raw_url = url
    response={}
    response = client.raw(url=raw_url, verbose=True)
    
    print(response.text)
    return response

def get_lines_from_city(naturl='coverage/it/networks/network%3AOMI%3AAMAT_Milan_feed/lines?count=100&'):

    response=get_data_from_naitia(naturl)
    data=response.text
    dictionary = json.loads(data)
    
    lines = {item['name']:item for item in dictionary['lines']}
    routes_dict = {}
    for line_index, line_data in lines.items():
        # Extract the desired information
        polyline = line_data['geojson']['coordinates']
        name = line_data['name']
        line_id = line_data['id']
        route_dict = {
            'id': line_id,
            'title': name,
            'polyline': polyline
        }
        routes_dict[line_index] = route_dict
    return(routes_dict)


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
    params2={
        'origin': '45.51355104185466,9.125797192158137',
        'destination': '45.50787241650389,9.137093705100256',
        'apiKey': '98MD9pgfHOAGpuIWXdGS75dSl2R5OZwUEkJhgiE3ngk',
        'return': 'polyline'

    }
    naturl='coverage/it/networks/network%3AOMI%3AAMAT_Milan_feed/lines?'
    naturl2='coverage/fr-idf/lines?'
    #get_data_from_naitia(naturl2)

    routes_dict=get_lines_from_city(naturl='coverage/it/networks/network%3AOMI%3AAMAT_Milan_feed/lines?count=10&')
    #route_df= get_route_points(url,params2)
    #poi_df=get_pois_on_route(route_dict)
    
    for _, data in routes_dict.items():
        poly=data['polyline']
        print('running line :',data['title'])
        poi_df=get_pois_on_route(poly)
        rank_df=get_distances_and_ranks(poi_df,poly)
        print('finished running line :',data['title'])

    # Display the resulting rank_df
    print(rank_df)
    route_score=0
    for _, rank_row in rank_df.iterrows():
        route_score+= rank_row['value']
    print(route_score)