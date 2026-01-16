# Open Data

A Python toolkit for collecting, transforming, and storing Points of Interest (POI) and public transportation data from multiple open data sources.

## Overview

This project aggregates open data from:
- **OpenStreetMap** - Bus, tram, subway, and ferry routes via Overpass API
- **Atlas Obscura** - Unique travel destinations and hidden gems
- **OpenData Germany** - POI data via SPARQL queries

Data is transformed into GeoJSON format for visualization and can be uploaded to Firebase for storage.

## Project Structure

```
open_data/
├── Atlasobscura/           # Atlas Obscura web scraper
│   └── Data_scrapping.py   # Scrapes POI data from atlasobscura.com
├── Data_upload/            # Firebase upload utilities
│   └── firebase&storage.py # Uploads data to Firebase Storage/Firestore
├── Open_Data/              # OpenData Germany integration
│   └── POI_OpenData.py     # SPARQL queries for German POI data
├── OSM_tram&bus/           # OpenStreetMap transportation data
│   └── osm_data_by_states.py  # Queries OSM for transit routes by country/state
├── dataset/                # Output data directory
├── cache/                  # API response cache (Overpass, Nominatim)
├── data_classification.py  # ML model for POI category prediction
└── Legacy_code/            # Archived/deprecated scripts
```

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Urban-Monkeys/open_data.git
   cd open_data
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and paths
   ```

## Configuration

Create a `.env` file with the following variables:

```env
# OpenData Germany API Key (required for Open_Data module)
OPENDATA_GERMANY_API_KEY=your_api_key_here

# Firebase credentials (required for Data_upload module)
FIREBASE_CREDENTIALS_PATH=path/to/firebase-credentials.json
FIREBASE_STORAGE_BUCKET=your-project.appspot.com

# Optional: Custom data path for uploads
LOCAL_DATA_PATH=./dataset/data by state/Netherlands
```

## Usage

### Collect OpenStreetMap Transportation Data

```python
from OSM_tram_bus.osm_data_by_states import network_by_country

# Get all tram/subway routes for a country
network_json = network_by_country('Germany', './dataset/', 'tram')

# Get all bus/ferry/funicular routes
network_json = network_by_country('France', './dataset/', 'bus')
```

### Scrape Atlas Obscura Data

```bash
python Atlasobscura/Data_scrapping.py
```

The scraper includes:
- Checkpoint saving every 5 pages
- Rate limiting to avoid overloading servers
- Automatic retry with exponential backoff

### Query OpenData Germany

```python
from Open_Data.POI_OpenData import main
main()  # Outputs to dataset/poi_opendata_all.json
```

### Upload to Firebase

```bash
python Data_upload/firebase&storage.py
```

## Output Formats

All modules output data in two formats:

1. **JSON** - Firebase-compatible format with structured POI data
2. **GeoJSON** - Standard format for geographic visualization (Kepler.gl, QGIS, etc.)

## Data Schema

POI data follows this structure:

```json
{
  "poi_id": {
    "title": {"de": "", "en": "POI Name"},
    "text": {"de": "", "en": "Description", "timestamp": ""},
    "category": "category;tags",
    "address": {"city": "", "county": "", "state": "", "country": ""},
    "point": {"geohash": "u33dc0", "geopoint": [lon, lat], "rank": ""},
    "image": {"artist": "", "licence": "", "url": ""}
  }
}
```

## Dependencies

- **requests** / **beautifulsoup4** - Web scraping
- **OSMPythonTools** - OpenStreetMap API wrapper
- **pandas** - Data manipulation
- **geohash2** - Geohash encoding
- **firebase-admin** - Firebase integration
- **tensorflow** / **keras** - ML classification (optional)

## License

See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Authors

- Urban Monkeys Team
