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


query = overpassQueryBuilder(area=area_id, elementType=['relation'], selector='"route"="bus"',includeGeometry=True)
result = overpass.query(query, timeout=600) 

# bus_routes = [route for route in result.elements() if route.tag('route') == 'bus']

# vienna = Nominatim().query('Vienna, Austria')
# query = overpassQueryBuilder(area=vienna.areaId(), elementType=['way', 'relation'], selector='"natural"="water"', includeGeometry=True)
# result = Overpass().query(query)

result.elements()[0].geometry()["coordinates"]
for route in result.elements()[2]:
    if route['type']=='way':
        print(route.geometry())

    
for route in bus_routes:
    # try:
        geometry = route.geometry()
        lats = []
        lons = []

        for geom in geometry:
             if geom.Type() == 'LineStrings':
                coords = geom.geometry()['coordinates']
                lats.extend([coord[1] for coord in coords])
                lons.extend([coord[0] for coord in coords])
        plt.plot(lons, lats)
     # except Exception as e:
     #     print(f"Skipped bus route with relation ID {route.id()}: {str(e)}")

# Display the plot
plt.show()
