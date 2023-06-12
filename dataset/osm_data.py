# -*- coding: utf-8 -*-
"""
Created on Wed May 31 11:41:23 2023

@author: fedib
"""
import pandas as pd
import matplotlib.pyplot as plt
import overpass
from OSMPythonTools.nominatim import Nominatim
from OSMPythonTools.overpass import overpassQueryBuilder, Overpass

nominatim = Nominatim()
area_id = nominatim.query('Lübeck, Germany').areaId()
overpass = Overpass()
# bus stops
query = overpassQueryBuilder(area=area_id, elementType='node', selector='"highway"="bus_stop"', includeGeometry=True,out='body')
busStops = overpass.query(query)
stops_count=busStops.countNodes()
stops_dict={}

for stop in range(stops_count):
    coordinates=(busStops.nodes()[stop].lat(),busStops.nodes()[stop].lon())
    stops_dict[stop]=coordinates
    
bus_stops_df=pd.DataFrame(columns=['latitude', 'longitude'])   
for stop in range(stops_count):
    lat = busStops.nodes()[stop].lat()
    lon = busStops.nodes()[stop].lon()
    row = pd.DataFrame({'latitude': [lat], 'longitude': [lon]})
    bus_stops_df = pd.concat([bus_stops_df, row], ignore_index=True)
    
#bus lines
nominatim = Nominatim()
area_id = nominatim.query('Lübeck, Germany').areaId()
overpass = Overpass()   
query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)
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
for relation in json_result['elements']:
    for members in relation['members']:
        if members['type']=='way':
            geometry=members['geometry']           
            for coord in geometry:
                ref.append(members['ref'])
                role.append('polyline')
                lats.append(coord['lat'])
                lons.append(coord['lon'])
        else :
            ref.append(members['ref'])
            role.append(members['role'])
            lats.append(members['lat'])
            lons.append(members['lon'])

lines_coord_df = pd.DataFrame({'ref': ref, 'role': role,'lats': lats, 'lons': lons})