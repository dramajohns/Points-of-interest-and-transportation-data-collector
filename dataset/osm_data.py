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

#dict for states, the idea is to make a dict for states for countries we're working on
states={'Germany':["Berlin", "Bayern","Niedersachsen","Baden-Württemberg","Rheinland-Pfalz","Sachsen","Thüringen","Hessen","Nordrhein-Westfalen",
"Sachsen-Anhalt","Brandenburg","Mecklenburg-Vorpommern","Hamburg","Schleswig-Holstein",
"Saarland","Bremen",]}

nominatim = Nominatim()
area_id = nominatim.query('Thüringen').areaId()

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

lubeck_centre=(52.50560198522887, 13.33308473752451)
bbx=calculate_bounding_box(lubeck_centre, 5)

# convert the json result into a dict while filtering the local networks
def local_networklines(json_result): 
    network_lines=json_result['elements']
    for network in network_lines:
        del network['bounds']
    for network in network_lines:
        if 'tags' in network and 'network:short' in network['tags']:
            local_network_lines = {item['id']: item for item in network_lines}
    return(local_network_lines)

#get local network in a country by looping through the states, currently only germany.
def network_by_country(country): #first letter is uppercase
    overpass = Overpass()
    nominatim = Nominatim()
    all_networks={}
    for state in states[country]:
        area_id = nominatim.query(state).areaId()#get state ID
        query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)# get bus routes
        result = overpass.query(query, timeout=600) 
        json_result=result.toJSON()#convert to json
        local_networklines(json_result)# get local network
        all_networks.update(local_networklines(json_result))
    return(all_networks)
    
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

# #dataframe for POWER BI
# lats = []
# lons = []
# role=[]
# ref=[]
# line=[]
# for relation in json_result['elements']:
#     if 'tags' in relation and 'network:short' in relation['tags']:
#         line_name=relation["tags"]['network:short']
#         for members in relation['members']:
#             if members['type']=='way':
#                 geometry=members['geometry']           
#                 for coord in geometry:
#                     ref.append(members['ref'])
#                     line.append(line_name)
#                     role.append('polyline')
#                     lats.append(coord['lat'])
#                     lons.append(coord['lon'])
#             else :
#                 ref.append(members['ref'])
#                 line.append(line_name)
#                 role.append(members['role'])
#                 lats.append(members['lat'])
#                 lons.append(members['lon'])

# lines_coord_df = pd.DataFrame({'ref': ref,'network': line, 'role': role,'lats': lats, 'lons': lons})
# print(lines_coord_df.head())
# network=0
# total_lines=0
# for relation in json_result['elements']:
#         total_lines+=1
#         for idx,_ in relation["tags"].items():
#                  if idx=='network:short':
#                      network+=1
# print(total_lines)                    
# print(network)  
