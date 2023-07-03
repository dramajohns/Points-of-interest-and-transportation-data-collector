# -*- coding: utf-8 -*-
"""
Created on Wed May 31 11:41:23 2023

@author: fedib
"""
import math
import pandas as pd
import matplotlib.pyplot as plt
# import overpass
from OSMPythonTools.nominatim import Nominatim
from OSMPythonTools.overpass import overpassQueryBuilder, Overpass
from geopy.distance import geodesic

#dict for states, the idea is to make a dict for states for countries we're working on
states={'Germany':["Berlin", "Bayern","Niedersachsen","Baden-Württemberg","Rheinland-Pfalz","Sachsen","Thüringen","Hessen","Nordrhein-Westfalen",
"Sachsen-Anhalt","Brandenburg","Mecklenburg-Vorpommern","Hamburg","Schleswig-Holstein",
"Saarland","Bremen",]}

# (123123,34545)

overpass = Overpass()
nominatim = Nominatim()
def calculate_bounding_box(geopoint, d):
    lat, lon = geopoint
    radius = 6371  # Radius of the Earth in kilometers

    # Calculate the north-east point
    d_lat = d / radius
    d_lon = d / (radius * math.cos(math.radians(lat)))
    ne_lat = round(lat + math.degrees(d_lat), 5)
    ne_lon = round(lon + math.degrees(d_lon), 5)

    # Calculate the south-west point
    sw_lat = round(lat - math.degrees(d_lat), 5)
    sw_lon = round(lon - math.degrees(d_lon), 5)
    return [sw_lat, sw_lon, ne_lat, ne_lon]

# convert the json result into a dict while filtering the local networks
def local_networklines(json_result): 
    network_lines=json_result['elements'] #all the data we need is stored in the 'elements' key
    try: # some network lines don't have the 'bound' key, we make an exception for that error
        for network in network_lines:
            del network['bounds'] # the bounds key also has data we don't need, so we delete it.
            del network['type']# the type key also has data we don't need, so we delete it.
    except KeyError: # this is the error ffor a missing key
            pass
    for network in network_lines:
        if 'tags' in network and ('network:short' in network['tags'] or 'public_transport:version' in network['tags'])  : #for now local transportation either has a 'network:short' tag or'public_transport:version', so we filter using that
            stop=[] # define the list of stop
            way=[] # define the list of ways
            for members in network['members']: # accessing the nodes and ways in the json result
                if members['type']=='node' and members['role']== 'stop': #check if the element is a stop
                    stop.append((round(members['lat'],5),round(members['lon'],5))) #append the stop to the list of stops
                elif members['type']=='way' : # else the elment is a way
                    for coordinates in members['geometry']: # the coordinates are stored in a geometry key for way elements
                        way.append((round(coordinates['lat'],5),round(coordinates['lon'],5)))#append the way to the list of ways
            network['members']={'stop':stop, 'way':way} # transform the structure and how coordinates are stored in the network_lines 
              
    local_network_lines = {item['id']: item for item in network_lines} #create output DICT, with the network 'ID' as keys using the transformed network_lines
    
    return(local_network_lines)

# run through the the states dict to query all the data for a specific country
def network_by_country(country): #first letter is uppercase
    all_networks={}# define our output dict
    s=0# counter to limite the query run time / optional
    for state in states[country]: # loop through the states inside the states dict
        print(state)
        area_id = nominatim.query(state).areaId()#get state ID
        query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)# get bus routes
        result = overpass.query(query, timeout=600) 
        json_result=result.toJSON() #convert to json
        local_networklines_dict=local_networklines(json_result)# filter the result using the 'local_networklines' function
        all_networks.update(local_networklines_dict) # update our output dict, and ensure there is no duplicates
        s+=1 # the counter to limite the run time / optional
        if s ==1 :
            break
    return(all_networks)

network_json=network_by_country('Germany')
import json

# Convert the JSON object to a string
json_string = json.dumps(network_json)

# Specify the file path where you want to save the JSON
file_path = "C:/STUDY/GITHUB CODES/open_data/dataset/network_json.json"

# Open the file in write mode
with open(file_path, 'w') as file:
    # Write the JSON string to the file
    file.write(json_string)