
import math
from OSMPythonTools.nominatim import Nominatim
from OSMPythonTools.overpass import overpassQueryBuilder, Overpass
# from geopy.distance import geodesic
# import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import json

def country_coordinates(country,step=0.5):
    # Retrieve the boundary data for Germany
    world = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
    country = world[world['name'] == country]
    
    # Get the boundary polygon of Germany
    country_boundary = country.geometry.values[0]
    
    # Determine the bounding box
    min_lon, min_lat, max_lon, max_lat = country_boundary.bounds
    
    # Define the step size (in degrees) for generating subdivision points
    step_lon = step  # Control step size for longitude
    step_lat = step  # Control step size for latitude
    
    # Generate the subdivision points
    points = []
    lon = min_lon
    while lon <= max_lon:
        lat = min_lat
        while lat <= max_lat:
            point = Point(lon, lat)
            if country_boundary.contains(point):
                points.append((point.y, point.x))
            lat += step_lat
        lon += step_lon
    return(points)

# # Create a DataFrame from the subdivision points
# df = pd.DataFrame(points, columns=['Longitude', 'Latitude'])

# # Print the DataFrame
# print(df)
# g=(1,2)
# l,h=g
def calculate_bounding_box(geopoint, d=1):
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
        if 'tags' in network : # and ('network:short' in network['tags'] or 'public_transport:version' in network['tags'] or network['tags']['route'] in ['subway','tram'] or network['tags']['network'] in ['local','regional'])  : #for now local transportation either has a 'network:short' tag or'public_transport:version', so we filter using that
            stop=[] # define the list of stop
            way=[] # define the list of ways
            for members in network['members']: # accessing the nodes and ways in the json result
                if members['type']=='node': #and (members['role']== 'stop' or members['role']== ''): #check if the element is a stop
                    stop.append((round(members['lat'],5),round(members['lon'],5))) #append the stop to the list of stops
                elif members['type']=='way' : # else the elment is a way
                    for coordinates in members['geometry']: # the coordinates are stored in a geometry key for way elements
                        way.append((round(coordinates['lat'],5),round(coordinates['lon'],5)))#append the way to the list of ways
            network['members']={'stop':stop, 'way':way} # transform the structure and how coordinates are stored in the network_lines 
              
    local_network_lines = {item['id']: item for item in network_lines} #create output DICT, with the network 'ID' as keys using the transformed network_lines
    
    return(local_network_lines)

overpass = Overpass()
nominatim = Nominatim()

# run through the the states dict to query all the data for a specific country
def network_by_country(country, network_type="bus", step=0.5, bbox_radius=20): # Country name ,"network_type" 'bus' or 'tram', "step" is the distance beetween coordinates, "bbox_radius" is radius of search around each point
      match network_type:
          case "bus":
            points=country_coordinates(country, step)
            all_networks={}# define our output dict
            for point in points: # loop through the points inside the country boundaries
                bbx = calculate_bounding_box(point, bbox_radius)
                json_results=[]# create a a list to store the queries in because we have 2 seperate queries 
                query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)# get bus routes
                result = overpass.query(query, timeout=600) 
                json_result_bus=result.toJSON() #convert the bus results to json
                json_results.append(json_result_bus) # save the query to the list
                query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="funicular"',includeGeometry=True)# get funicular routes
                result = overpass.query(query, timeout=600) 
                json_result_funicular=result.toJSON() #convert the funicular results to json
                json_results.append(json_result_funicular)# save the query to the list
                query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="ferry"',includeGeometry=True)# get ferry routes
                result = overpass.query(query, timeout=600) 
                json_result_ferry=result.toJSON() #convert the ferry results to json
                json_results.append(json_result_ferry)# save the query to the list
                for json_result in json_results : # loop through all transportations types
                    local_networklines_dict=local_networklines(json_result)# filter the result using the 'local_networklines' function
                    all_networks.update(local_networklines_dict) # update our output dict, and ensure there is no duplicates
          case "tram":
             points=country_coordinates(country, step)
             all_networks={}# define our output dict
             for point in points: # loop through the points inside the country boundaries
                 bbx = calculate_bounding_box(point, bbox_radius)
                 json_results=[]# create a a list to store the queries in because we have 2 seperate queries 
                 query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="subway"',includeGeometry=True)# get subway routes
                 result = overpass.query(query, timeout=600) 
                 json_result_subway=result.toJSON() #convert the subway results to json
                 json_results.append(json_result_subway) # save the query to the list
                 query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="tram"',includeGeometry=True)# get tram routes
                 result = overpass.query(query, timeout=600) 
                 json_result_tram=result.toJSON() #convert the tram results to json
                 json_results.append(json_result_tram)# save the query to the list
                 for json_result in json_results : # loop through the tram and sibway results 
                     local_networklines_dict=local_networklines(json_result)# filter the result using the 'local_networklines' function
                     all_networks.update(local_networklines_dict) # update our output dict, and ensure there is no duplicates

      return(all_networks)


def json_result_file (network_json, file_path):
    # Convert the JSON object to a string with custom formatting
    json_string = json.dumps(network_json, indent=4, separators=(',', ': '))
    
    # Specify the file path where you want to save the JSON
    file_path = file_path
    
    # Open the file in write mode
    with open(file_path, 'w') as file:
        # Write the JSON string to the file
        file.write(json_string)
        
        
file_path = "C:/STUDY/GITHUB CODES/open_data/dataset/Netherlands__bus_network_json.json"
network_json=network_by_country('Netherlands','bus',0.2,20)
json_result_file(network_json, file_path)
geopoint=(50.9042654157595, 14.805472036474725)
bbx=calculate_bounding_box(geopoint, d=1)
query = overpassQueryBuilder(bbox=bbx, elementType=['relation'], selector='"route"="tram"',includeGeometry=True)# get tram routes
result = overpass.query(query, timeout=600) 
json_result_tram=result.toJSON()

