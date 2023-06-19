# -*- coding: utf-8 -*-
"""
Created on Wed May 31 11:41:23 2023

@author: fedib
"""
import math
import pandas as pd
import matplotlib.pyplot as plt
import overpass
from OSMPythonTools.nominatim import Nominatim
from OSMPythonTools.overpass import overpassQueryBuilder, Overpass
from geopy.distance import geodesic

def calculate_bounding_box(geopoint, d):
    lat, lon = geopoint
    radius = 6371  # Radius of the Earth in kilometers

    # Calculate the north-east point
    d_lat = d / radius
    d_lon = d / (radius * math.cos(math.radians(lat)))
    ne_lat = round(lat + math.degrees(d_lat), 3)
    ne_lon = round(lon + math.degrees(d_lon), 3)

    # Calculate the south-west point
    sw_lat = round(lat - math.degrees(d_lat), 3)
    sw_lon = round(lon - math.degrees(d_lon), 3)
    return [sw_lat, sw_lon, ne_lat, ne_lon]

location=(52.50838680749177, 13.278271581185491)
bbx=calculate_bounding_box(location, 0.5)
nominatim = Nominatim()
area_id = nominatim.query('Lübeck, Germany').areaId()
overpass = Overpass()
# # bus stops
# query = overpassQueryBuilder(area=area_id, elementType='node', selector='"highway"="bus_stop"', includeGeometry=True,out='body')
# busStops = overpass.query(query)
# stops_count=busStops.countNodes()
# stops_dict={}

# for stop in range(stops_count):
#     coordinates=(busStops.nodes()[stop].lat(),busStops.nodes()[stop].lon())
#     stops_dict[stop]=coordinates
    
# bus_stops_df=pd.DataFrame(columns=['latitude', 'longitude'])   
# for stop in range(stops_count):
#     lat = busStops.nodes()[stop].lat()
#     lon = busStops.nodes()[stop].lon()
#     row = pd.DataFrame({'latitude': [lat], 'longitude': [lon]})
#     bus_stops_df = pd.concat([bus_stops_df, row], ignore_index=True)
    
#bus lines
nominatim = Nominatim()
#area_id = nominatim.query('Lübeck, Germany').areaId()
overpass = Overpass()   
query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)
result = overpass.query(query, timeout=600) 

# bus_routes = [route for route in result.elements() if route.tag('route') == 'bus']

# vienna = Nominatim().query('Vienna, Austria')
# query = overpassQueryBuilder(area=vienna.areaId(), elementType=['way', 'relation'], selector='"natural"="water"', includeGeometry=True)
# result = Overpass().query(query)

json_result=result.toJSON()
lats = []
lons = []
role=[]
ref=[]
line=[]
for relation in json_result['elements']:
    line_name=relation["tags"]["name"]
    for members in relation['members']:
        if members['type']=='way':
            geometry=members['geometry']           
            for coord in geometry:
                ref.append(members['ref'])
                line.append(line_name)
                role.append('polyline')
                lats.append(coord['lat'])
                lons.append(coord['lon'])
        else :
            ref.append(members['ref'])
            line.append(line_name)
            role.append(members['role'])
            lats.append(members['lat'])
            lons.append(members['lon'])

lines_coord_df = pd.DataFrame({'ref': ref,'line': line, 'role': role,'lats': lats, 'lons': lons})
print(lines_coord_df.head())