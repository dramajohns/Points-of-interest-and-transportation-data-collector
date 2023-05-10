import requests
import urllib.parse

# Set API key and headers for API request
API_KEY = "5f163e1d09ba6cd31c058f2cbc909519"
headers = {
    "Accept": "application/sparql-results+json",
    "x-api-key": API_KEY
}

# Define SPARQL endpoint URL
endpoint="https://proxy.opendatagermany.io/api/ts/v1/kg/sparql?query="

# Define function to generate SPARQL query to retrieve points of interest within a certain radius of a given location
def get_poi_in_radius(radius: float, lat: float, long: float,limit: int) -> str:
    # Import necessary libraries
    from math import cos, radians
    
    # Calculate latitude and longitude offsets based on radius
    lat_offset = radius / 111
    long_offset = radius / (111 * cos(radians(lat)))
    
    # Calculate minimum and maximum latitude and longitude values for search radius
    min_lat = lat - lat_offset
    max_lat = lat + lat_offset
    min_long = long - long_offset
    max_long = long + long_offset
    
    # Define SPARQL query to retrieve points of interest within search radius
    query = f"""
    PREFIX schema: <https://schema.org/>
    PREFIX odta: <https://odta.io/voc/>

    SELECT ?PointOfInterest ?name ?description ?city ?latitude ?longitude
    WHERE {{
       ?poi a odta:PointOfInterest ;
       schema:name ?name ;
       schema:description ?description;
       schema:geo [
       schema:latitude ?latitude ;
       schema:longitude ?longitude
       ] ;
       schema:address [
       schema:addressLocality ?city
                     ];
       schema:geo [
       schema:latitude ?latitude ;
       schema:longitude ?longitude
       ] .
       FILTER (?latitude > {min_lat} && ?latitude < {max_lat} && ?longitude > {min_long} && ?longitude < {max_long})
       
    }}
    LIMIT {limit}
    """
    return query

# Define function to convert SPARQL query to URL for API request
def sparql_to_url(endpoint, query):
    # Encode the query and endpoint as URL-safe strings
    encoded_query = urllib.parse.quote(query)
    # Build the full URL
    url = f"{endpoint}{encoded_query}"
    return url

# Generate SPARQL query to retrieve points of interest within a 1 km radius of a specific location and limit results to 4
query=get_poi_in_radius(1, 53.86937805, 10.68614943965544,4)

# Make API request to SPARQL endpoint using the generated query and print the response
response = requests.get(sparql_to_url(endpoint,query), headers=headers)
print(response.text)