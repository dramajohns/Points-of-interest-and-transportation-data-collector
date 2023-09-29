# -*- coding: utf-8 -*-
"""
Created on Thu Aug 31 16:28:19 2023

@author: fedib
"""

import json

def json_result_file (network_json, file_path):
    # Convert the JSON object to a string with custom formatting
    json_string = json.dumps(network_json, indent=None, separators=(',', ': '))
    # Specify the file path where you want to save the JSON
    file_path = file_path
    # Open the file in write mode
    with open(file_path, 'w') as file:
        # Write the JSON string to the file
        file.write(json_string)
        
def compact_json_file(input_path):
    with open(input_path, 'r', encoding='utf-8') as input_file:
        data = json.load(input_file)
    return data
 
        
# Specify the input and output file paths
input_file_path = 'C:/STUDY/GITHUB CODES/open_data/dataset/content_de147k.json'
file_path ='C:/STUDY/GITHUB CODES/open_data/dataset/test/content_de147k.json'
# Call the function to recreate the compact JSON file
json_data=compact_json_file(input_file_path)


# # Create a GeoJSON FeatureCollection
# geojson_data = {
#     "type": "FeatureCollection",
#     "features": []
# }

# # Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
# for idx_ ,network_line in json_data.items():
#     feature = {
#         "type": "Feature",
#         "geometry": {
#             "type": "MultiLineString",  # Assuming your data represents lines
#             "coordinates": network_line["members"]["way"]
#         },
#         "properties": network_line["tags"]
#     }
#     # # Add station stops as a MultiPoint geometry
#     # stops = network_line["members"]["stop"]
#     # if stops:
#     #     feature["geometry"]["stop"] = {
#     #         "type": "Polygon",
#     #         "coordinates": stops
#     #     }
        
#     geojson_data["features"].append(feature)

# json_result_file(geojson_data,file_path)



# Create a GeoJSON FeatureCollection
geojson_data = {
    "type": "FeatureCollection",
    "features": []
}

# Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
for _ ,network_line in json_data.items():
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",  # Assuming your data represents lines
            "coordinates": network_line["point"]["geopoint"]
        },
        "properties": { 
            'title':network_line['title']["de"]+'\n'+ network_line['title']["en"],
            'rank':network_line["point"]['rank'],
            'category':network_line["category"]
        }
    }
    # # Add station stops as a MultiPoint geometry
    # stops = network_line["members"]["stop"]
    # if stops:
    #     feature["geometry"]["stop"] = {
    #         "type": "Polygon",
    #         "coordinates": stops
    #     }
        
    geojson_data["features"].append(feature)

json_result_file(geojson_data,file_path)




# Create a GeoJSON FeatureCollection
geojson_data = {
    "type": "FeatureCollection",
    "features": []
}

# Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
for _ ,network_line in json_data.items():
    coordinates=[network_line["gps"]["longitude"]]+[network_line["gps"]["latitude"]]
    try : country= network_line["country"]
    except : country='N/A'
    try : category= network_line["category"]
    except : category='N/A'
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",  # Assuming your data represents lines
            "coordinates": coordinates
        },
        "properties": { 
            'title':next(iter(network_line["title"].values())),
            'text':next(iter(network_line["text"].values())),
            'category':category,
            # 'address':network_line['address'],
            'country':country,
            'view_count':next(iter(network_line["view_count"].values())),
            'word_count':next(iter(network_line["word_count"].values()))
        }
    }   
    geojson_data["features"].append(feature)
# Open the file in write mode
json_string = json.dumps(geojson_data, indent=None, separators=(',', ': '), ensure_ascii=False)
with open(file_path, 'w', encoding='utf-8') as file:
    # Write the cleaned JSON string to the file
    file.write(json_string)