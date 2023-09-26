# import overpass
from OSMPythonTools.nominatim import Nominatim
from OSMPythonTools.overpass import overpassQueryBuilder, Overpass
import json
import os
def json_result_file (network_json, file_path, country, state, network_type):
    state=state.replace('/','-')
    # Convert the JSON object to a string with custom formatting
    file_name=f"{country}_{state}_{network_type}.json".replace('', '_')
    country_path= f"{file_path}/{country}" # Specify the file path where you want to save the JSON
    states_path= f"{file_path}/{country}/{network_type}"
    
    if not os.path.exists(country_path):
        os.mkdir(country_path)
    if not os.path.exists(states_path):
        os.mkdir(states_path)
    json_string = json.dumps(network_json, indent=None, separators=(',', ': '))
    # Open the file in write mode
    with open(f"{states_path}/{file_name}", 'w') as file:
        # Write the JSON string to the file
        file.write(json_string)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")  # Remove the "#" character if it exists
    # Convert the hexadecimal values to integers
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return [r,g,b]
    
def create_geojson(state_network):
    # Create a GeoJSON FeatureCollection
    geojson_data = {
        "type": "FeatureCollection",
        "features": []
    }
    # Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
    for _ ,network_line in state_network.items():
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "MultiLineString",  # Assuming your data represents lines
                "coordinates": network_line["members"]["way"]
            },
            "properties": network_line["tags"]
        }
        # # Add station stops as a MultiPoint geometry
        # stops = network_line["members"]["stop"]
        # if stops:
        #     feature["geometry"]["stop"] = {
        #         "type": "Polygon",
        #         "coordinates": stops
        #     }
        geojson_data["features"].append(feature)
    return geojson_data
       
def get_states(country_name):
    overpass = Overpass()
    nominatim = Nominatim()
    area_id = nominatim.query(country_name).areaId() # Query Nominatim to get the area ID for the specified country
    query = f'(area({area_id})->.a;rel(area.a)["admin_level"="4"];);out;' # Construct the Overpass query to retrieve data for admin_level 4
    result = overpass.query(query)     # Execute the Overpass query
    states_data = result.toJSON()    # Convert the result to JSON format
    state_names=[]
    # Extract state or region names from the JSON data
    for element in states_data["elements"]:
        if "tags" in element and "name" in element["tags"]:
                state_names.append(element["tags"]["name"])
    del(state_names[-1]) # Remove the last element from the state_names list because the last element is always the country name
    return state_names

# convert the json result into a dict while filtering the local networks
def local_networklines(json_result,state): 
    network_lines=json_result['elements'] #all the data we need is stored in the 'elements' key
    try: # some network lines don't have the 'bound' key, we make an exception for that error
        for network in network_lines:
            del network['bounds'] # the bounds key also has data we don't need, so we delete it.
            del network['type']# the type key also has data we don't need, so we delete it.
    except KeyError: # ignore error for a missing key
            pass
    for network in network_lines:
        if 'tags' in network : # and ('network:short' in network['tags'] or 'public_transport:version' in network['tags'] or network['tags']['route'] in ['subway','tram'] or network['tags']['network'] in ['local','regional'])  : #for now local transportation either has a 'network:short' tag or'public_transport:version', so we filter using that
            stop=[] # define the list of stop
            way=[] # define the list of ways
            # excluded_roles = ['platform_entry_only', 'platform_exit_only', 'point_entry_only', 'point_exit_only','platform']
            network['tags']["state"]=state #add state tag
            if 'colour' in network['tags']:
                try:
                    network['tags']['lineColor']=hex_to_rgb(network['tags']['colour'])
                    del network['tags']['colour']
                except ValueError:
                    pass
            for members in network['members']: # accessing the nodes and ways in the json result
                if members['type']=='node' : #check if the element is a stop
                    stop.append((round(members['lon'],5),round(members['lat'],5))) #append the stop to the list of stops
                elif members['type']=='way' and members['role']=='': #not in excluded_roles : # else the elment is a way
                    way_line=[]
                    for coordinates in members['geometry']: # the coordinates are stored in a geometry key for way elements
                        way_line.append((round(coordinates['lon'],5),round(coordinates['lat'],5)))#append the way to the list of ways
                    way.append(way_line)
            network['members']={'stop':stop, 'way':way} # transform the structure and how coordinates are stored in the network_lines             network['tags'].update(state_tag) # update the result with the state dict
    local_network_lines = {item['id']: item for item in network_lines} #create output DICT, with the network 'ID' as keys using the transformed network_lines
    return(local_network_lines)

# run through the the states dict to query all the data for a specific country
def network_by_country(country, file_path, network_type="bus" ): # Country name ,"network_type" 'bus' or 'tram'
        overpass = Overpass()
        nominatim = Nominatim()
        all_networks={}# define our output dict
        match network_type:
          case "bus":
            state_names=get_states(country)
            # UNFILTERED_DATA={}
            for state in state_names: # loop through the states
                area_id = nominatim.query(state).areaId()#get state ID
                print(state)
                print(area_id)
                state_network={}
                json_results=[]# create a a list to store the queries in because we have 2 seperate queries 
                if area_id != None :
                    query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)# get bus routes
                    result = overpass.query(query, timeout=600) 
                    json_result_bus=result.toJSON() #convert the bus results to json
                    json_results.append(json_result_bus) # save the query to the list
                    query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="funicular"',includeGeometry=True)# get funicular routes
                    result = overpass.query(query, timeout=600) 
                    json_result_funicular=result.toJSON() #convert the funicular results to json
                    json_results.append(json_result_funicular)# save the query to the list
                    query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="ferry"',includeGeometry=True)# get ferry routes
                    result = overpass.query(query, timeout=600) 
                    json_result_ferry=result.toJSON() #convert the ferry results to json
                    json_results.append(json_result_ferry)# save the query to the list
                    for json_result in json_results : # loop through all transportations types
                        local_networklines_dict=local_networklines(json_result, state)# filter the result using the 'local_networklines' function
                        all_networks.update(local_networklines_dict) # update our output dict, and ensure there is no duplicates
                        state_network.update(local_networklines_dict)
                state_network=create_geojson(state_network)
                json_result_file (state_network, file_path, country, state, network_type) #create json file for that specific state, file_path should be provided to the countries folder
          case "tram":
             state_names=get_states(country)
             # UNFILTERED_DATA={}
             for state in state_names: # loop through the states
                 area_id = nominatim.query(state).areaId() # get state ID 
                 print(state) # print state name while running the query
                 print(area_id) # print area_id while running the query
                 state_network={}
                 if area_id != None :
                     json_results=[]# create a a list to store the queries in because we have 2 seperate queries 
                     query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="subway"',includeGeometry=True)# get subway routes
                     result = overpass.query(query, timeout=600) 
                     json_result_subway=result.toJSON() #convert the subway results to json
                     json_results.append(json_result_subway) # save the query to the list
                     query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="tram"',includeGeometry=True)# get tram routes
                     result = overpass.query(query, timeout=600) 
                     json_result_tram=result.toJSON() #convert the tram results to json
                     json_results.append(json_result_tram)# save the query to the list
                     # UNFILTERED_DATA[state]=json_results
                     for json_result in json_results : # loop through the tram and sibway result
                         local_networklines_dict=local_networklines(json_result, state)# filter the result using the 'local_networklines' function
                         all_networks.update(local_networklines_dict) # update our output dict, and ensure there is no duplicates
                         state_network.update(local_networklines_dict)
                 state_network=create_geojson(state_network)
                 json_result_file (state_network, file_path, country, state, network_type)#create json file for that specific state, file_path should be provided to the countries folder
        return(all_networks)


def main() :
    file_path = "C:/STUDY/GITHUB CODES/open_data/dataset/data by state" # add where to save the networks JSON
    network_json=network_by_country('Germany', file_path, 'tram') #Country name and either 'bus' or 'tram'
    # all_networks=json_result_file(network_json, file_path) # make a json file with the results
    return(network_json)

if __name__ == "__main__":
    main()
    
# country='Austria'
# network_type="bus"
# # # 5!=4
# # # 2.07 MB (2,172,129 bytes)
# # # 'haha' != 'asdasd'
# # [13.80766,47.9168],[13.8194,47.92207],[13.81933,47.92238]
# # 8636191
# # 1991686
# # Straßenbahn Gmunden 161: Hauptbahnhof => Engelhof

# # json_result_file(UNFILTERED_DATA,"C:/STUDY/GITHUB CODES/open_data/dataset/test/Austia_tram_states_inversed_UNFILTERED.json" )

# # Specify the input and output file paths
# input_file_path = 'C:/STUDY/GITHUB CODES/open_data/dataset/test/Austia_bus_states_inversed.json'
# file_path ='C:/STUDY/GITHUB CODES/open_data/dataset/test/Austria_bus_states_polyline_LINESTRING.json'
# # Call the function to recreate the compact JSON file

