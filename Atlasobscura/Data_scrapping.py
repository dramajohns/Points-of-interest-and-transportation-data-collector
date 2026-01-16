# -*- coding: utf-8 -*-
"""
Atlas Obscura Web Scraper

Scrapes Points of Interest data from Atlas Obscura website
and exports to JSON/GeoJSON formats.
"""
import json
import os
import random
import time
from pathlib import Path

from bs4 import BeautifulSoup
import requests
import geohash

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

def scrap_data(URL): # get the needed data for the POI link
    page =requests.get(URL)
    soup1=BeautifulSoup(page.text, 'html')
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 OPR/100.0.0.0","Accept-Encoding":"gzip, deflate", "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "DNT":"1","Connection":"close", "Upgrade-Insecure-Requests":"1"}
    page = requests.get(URL, headers=headers)
    soup1 = BeautifulSoup(page.content, "html.parser")
    soup2 = BeautifulSoup(soup1.prettify(), "html.parser")
    # =====================================================
    #     Title
    title = soup1.find("h1", class_="DDPage__header-title").get_text()
    print(title)
    # =====================================================
    #     Address
    try:
        address= soup2.find("address", class_="DDPageSiderail__address")
        address_text = address.div.get_text()  # Extract the text content of the <div> element inside the <address>
        address_lines = [line.strip() for line in address_text.split('\n') if line.strip()] # Clean up address text and split it into lines
        city=address_lines[-2] # the city is not always available so we try to get it when possible
        country=address_lines[-1]
    except IndexError:
        try:
            city = 'N/A'
            country = address_lines[-1]
        except (IndexError, NameError):
            return None
    # =====================================================
    #     Coordinates
    try:
        coordinates= soup1.find("div", class_="DDPageSiderail__coordinates js-copy-coordinates").get_text().strip() # Extract the COORDINATES content of the <div> element inside the <COORDINATES>
        coordinates_list = [float(coord) for coord in coordinates.split(',')] # convert the coordinates into a list of float
        geohash_val = geohash.encode(coordinates_list[0], coordinates_list[1], precision=9) # get the geohash
    except AttributeError:
        coordinates_list= "N/A"
        geohash_val= "N/A" 

    # =====================================================
    #    Text
    text = soup1.find(id='place-body').get_text().replace('\n', ' ') # get the text content and format it
    text = text.strip() # more formating
    # =====================================================
    #    Category
    try:
        categories = soup2.find("div", class_="item-tags col-xs-12").get_text()
        category = ';'.join([line.strip() for line in categories.split('\n') if line.strip()])
    except (AttributeError, TypeError):
        category = 'N/A'
    # =====================================================
    #     Rating
    like_html = soup1.find("button", class_="btn-action-like")
    likes = like_html.find_next("div", class_="item-action-count").get_text()
    visited_html = soup1.find("button", class_="btn-action-been-to")
    visited = visited_html.find_next("div", class_="item-action-count").get_text()
    rating= int(likes)+int(visited)
    #     Images
    
    # Source
    src_html =soup1.find("a", class_="js-trigger-lightbox gallery-image-container")
    src_element = src_html.find("img") # access the img html
    try:
        img_src = src_element.get("src") # all the img data are not always available so we try to get them when possible
    except AttributeError:
        img_src = "N/A"
    # Credit
    try:
        img_html= soup1.find("span", class_="caption-credit") # the img licence is inside the credit element, so we skip getting the licence when the credit is not available
        img_credit=img_html.get_text()
        try:
            img_license=img_html.find("a").get("href")
        except AttributeError:
            img_license= "N/A"
        if img_license.startswith("/users"):
            img_license= "https://www.atlasobscura.com" + img_license
    except AttributeError:
        img_credit= "N/A"
        img_license= "N/A"
    # ========================================================
    #   OUTPUT
    
    # Create the dictionary
    data_dict = {
            "title": {
                "de": "",
                "en": title
                },
            "text": {
                "de": "",
                "en": text,
                "timestamp": ""
                },
            "category":category,
            "word_count": {
                "de": "",
                "en": len(text.split())
                },
            "view_count": {
                "de": "",
                "en": rating
                },
            "address": {
                "city": city,
                "county": "N/A",
                "state": "N/A",
                "country": country
                },
            "point": {
                "geohash": geohash_val,
                "geopoint": coordinates_list,
                "rank": ""
                },
            "image": {
                "artist": img_credit,
                "licence": img_license,
                "url": img_src
                }
            }
    return data_dict

def scrap_poi_links(URL): #get all POI links from a page link 
    page =requests.get(URL)
    soup1=BeautifulSoup(page.text, 'html')
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 OPR/100.0.0.0","Accept-Encoding":"gzip, deflate", "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "DNT":"1","Connection":"close", "Upgrade-Insecure-Requests":"1"}
    page = requests.get(URL, headers=headers)
    soup1 = BeautifulSoup(page.content, "html.parser")
    # soup2 = BeautifulSoup(soup1.prettify(), "html.parser")
    # ======================================================
    #   POI links  
    poi_list=[] # create list for the POI links
    all_poi= soup1.findAll("a", class_="content-card content-card-place") # find all the poi elemetns html
    for poi in all_poi :
        poi_link=poi.get("href") # get the link for the html
        link = "https://www.atlasobscura.com" + poi_link # format the link accordingly
        poi_list.append(link) # add the link to the list
    return(poi_list)

# ===========================================================
# MAIN
# ===========================================================
# Output paths using project-relative paths
output_dir = PROJECT_ROOT / "dataset"
output_dir.mkdir(exist_ok=True)

geojson_path = str(output_dir / "atlasobscura_geojson.json")
file_path = str(output_dir / "atlasobscura_data.json")
checkpoint_path = str(output_dir / "atlasobscura_checkpoint.json")
BASE_URL  ='https://www.atlasobscura.com/places?page={}&sort=published_at'
start_time = time.time() # code run time (optional)
data_dict={} # create our final dict
# Start from page 1
page_number = 1 #CHANGE HERE TO START FROM A SPECIFIC PAGE, FIRST TIME MUST BE 1. AFTER THAT SHOULD BE (LAST PAGE - 20) AND RUN THE CODE EVERY FEW WEEKS

sleeptimer=5 # the sleep timer for when the connection is lost
checkpoint_interval = 5  # Save data every 5 pages
try:
    while True:
        try:
            # Construct the URL for the current page
            url = BASE_URL.format(page_number)
            response = requests.get(url)
            
            # Parse the HTML content using BeautifulSoup
            soup = BeautifulSoup(response.content, "html.parser")
            time.sleep(random.uniform(0.25, .75))
            # Perform your data extraction
            poi_list=scrap_poi_links(url) #get POI link list in the page
            #print("page: ",page_number)
            for poi_link in poi_list:
                index=os.path.basename(poi_link) #get index name from link
                data=scrap_data(poi_link) #get the data from the POI link
                if data ==None : #skip POI if the address is missing
                        continue
                data_dict[index] = data # add the POI data to the final dict
                time.sleep(random.uniform(0.25, 0.75)) # random sleep timer to not overload the server
    
            print(f"Page {page_number} - Data extracted")
            
            # Check if the "Next" button is available
            next_button = soup.find("span", class_="next") # check for the next button at the end of the page
            if not next_button : #or page_number ==2:
                print("Reached the last page. Stopping...") # code will stop when no NEXT button is found / rached last page
                break
            elif sleeptimer > 160 :
                print("Reached 160 sec wait time. Stopping...") # stop the code after 160 sec of no response from the get.request (internet / server)
                print()
                break
            # Move to the next page
            sleeptimer=5 # restart the wait time to default 
            page_number += 1
        except requests.exceptions.RequestException as e  :
            print (f'ERROR : {e},\n RETRYING IN {sleeptimer}, sec')
            time.sleep(sleeptimer) # incase of error in the get.request the code will wait after every attempt, the wait time increase on each attempt
            sleeptimer*=2 # increase wait time after every attempt
            continue
        if page_number % checkpoint_interval == 0:
            # Save data to file at checkpoints
            json_string = json.dumps(data_dict, indent=4, separators=(',', ': '), ensure_ascii=False)
            soup = BeautifulSoup(json_string, 'html.parser')
            cleaned_json_string = soup.get_text()
            with open(checkpoint_path, 'w',encoding='utf-8') as file:
                file.write(cleaned_json_string)

except KeyboardInterrupt:
    # Save data on keyboard interrupt
    json_string = json.dumps(data_dict, indent=4, separators=(',', ': '), ensure_ascii=False)
    soup = BeautifulSoup(json_string, 'html.parser')
    cleaned_json_string = soup.get_text()
    with open(checkpoint_path, 'w',encoding='utf-8') as file:
        file.write(cleaned_json_string)
    print("Code interrupted. Data saved.")
    
end_time = time.time() # code run time (optional)
runtime = end_time - start_time # code run time (optional)
print(f"Code runtime: {runtime:.6f} seconds. \n reached page: {page_number}") # code run time (optional)


# =============================================================================
# Read existing JSON data from the file (if any)
existing_data = {}
try:
    with open(file_path, 'r', encoding='utf-8') as file:
        existing_data = json.load(file)
except FileNotFoundError:
    pass

# ... scrape new data and store it in 'data_dict' ...

# Merge the new data with the existing data
existing_data.update(data_dict)

def create_json(dict_data, file_path): #dict to json
    # Convert merged data to JSON
    json_string = json.dumps(dict_data, indent=0, separators=(',', ': '), ensure_ascii=False)

    # Remove HTML tags and special characters from the JSON string
    soup = BeautifulSoup(json_string, 'html.parser')
    cleaned_json_string = soup.get_text()

    # Open the file in write mode
    with open(file_path, 'w', encoding='utf-8') as file:
        # Write the cleaned JSON string to the file
        file.write(cleaned_json_string)

create_json(existing_data, file_path)# Write the merged data to a JSON file in firebase format

# =============================================================================
# Create a GeoJSON file for kepler
def create_geojson(dict_data, geojson_path): #dict to geojson
    # Create a GeoJSON FeatureCollection
    geojson_data = {
        "type": "FeatureCollection",
        "features": []
    }
    # Convert each network line to a GeoJSON Feature and add it to the FeatureCollection
    for _ ,network_line in dict_data.items():
        coordinates=[network_line["point"]["geopoint"][1]] + [network_line["point"]["geopoint"][0]]
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",  # Assuming your data represents lines
                "coordinates": coordinates
            },
            "properties": {
                'text': network_line['text']["de"]+'\n'+ network_line['text']["en"],
                'geohash':network_line["point"]["geohash"],
                'title':network_line['title']["de"]+'\n'+ network_line['title']["en"],
                'category':network_line["category"],
                'view_count': str(network_line['view_count']["de"])+'\n'+ str(network_line['view_count']["en"]),
                'word_count': str(network_line['word_count']["de"])+'\n'+ str(network_line['word_count']["en"])
            }
        }        
        geojson_data["features"].append(feature)
        create_json(geojson_data, geojson_path)# Write the merged data to a JSON file

create_geojson(existing_data, geojson_path)# Write the merged data to a JSON file in geojson format