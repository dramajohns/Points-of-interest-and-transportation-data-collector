# -*- coding: utf-8 -*-
"""
Created on Fri May  5 12:24:23 2023

@author: fedib
"""
import flexpolyline as fp
import os, matplotlib
import pandas as pd
import requests
import json

#STATIONS
url = 'https://transit.hereapi.com/v8/stations'
params = {
    'in': '39.466667,-0.37625',
    'limit': '4',
    'apiKey': '98MD9pgfHOAGpuIWXdGS75dSl2R5OZwUEkJhgiE3ngk',
    'return':'accessPoints'
}
response = requests.get(url, params=params)
print(response.text)
39.466667 -0.37625


#ROUTE
import flexpolyline as fp
import os, matplotlib
import pandas as pd
import requests
import json

url = 'https://transit.router.hereapi.com/v8/routes'
params = {
    'origin': '39.4595,-0.38161',
    'destination': '39.459896,-0.35399',
    'apiKey': '98MD9pgfHOAGpuIWXdGS75dSl2R5OZwUEkJhgiE3ngk',
    'return': 'polyline'
}
response = requests.get(url, params=params)
print(response.text)
#valencia station : 39.4595, -0.38161
# Ciudad de las Artes y las Ciencias : 39.459896, -0.35399
# Extract coordinates from the location field
################
data = json.loads(response.text)

locations = [(section['departure']['place']['location']['lat'], section['departure']['place']['location']['lng']) for section in data['routes'][0]['sections']]
polylines = [section['polyline'] for section in data['routes'][0]['sections']]

# create a pandas DataFrame with the locations and polylines
df = pd.DataFrame(list(zip(locations, polylines)), columns=['location', 'polyline'])
df['polyline'] = df['polyline'].apply(fp.decode)
df[['latitudes', 'longitudes']] = df['polyline'].apply(lambda x: pd.Series(zip(*x)))

df_geopoints = pd.DataFrame({
    'latitude': df['latitudes'].explode(),
    'longitude': df['longitudes'].explode()
})
df_geopoints = df_geopoints.reset_index()
# display the new DataFrame
print(df_geopoints.head())
