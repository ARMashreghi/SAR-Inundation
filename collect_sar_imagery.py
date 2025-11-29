"""
SAR Imagery Collection Script for Charleston Peninsula Flood Event - November 2015

This script collects Sentinel-1 SAR imagery before and after the flood event
in Charleston Peninsula, South Carolina, USA.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# Configuration based on the SAR Collection Prompt
CONFIG = {
    "location": {
        "name": "Charleston Peninsula, SC",
        "bbox": {
            "min_lon": -79.9600,
            "max_lon": -79.9311,
            "min_lat": 32.7765,
            "max_lat": 32.8000
        },
        "center": {
            "lon": -79.9311,
            "lat": 32.7765
        }
    },
    "temporal": {
        "before_flood": {
            "start": "2015-11-01",
            "end": "2015-11-05"
        },
        "after_flood": {
            "start": "2015-11-15",
            "end": "2015-11-30"
        }
    },
    "sar_params": {
        "sensor": "Sentinel-1",
        "product_type": "GRD",
        "mode": "IW",
        "polarization": ["VV", "VH"],
        "orbit_direction": ["ASCENDING", "DESCENDING"]
    },
    "output": {
        "format": "GeoTIFF",
        "projection": "EPSG:32617",  # UTM Zone 17N
        "output_dir": "sar_data"
    }
}


def print_config_summary():
    """Print a summary of the collection configuration."""
    print("=" * 70)
    print("SAR IMAGERY COLLECTION - CHARLESTON PENINSULA, NOVEMBER 2015")
    print("=" * 70)
    print(f"\nLocation: {CONFIG['location']['name']}")
    print(f"Bounding Box: {CONFIG['location']['bbox']}")
    print(f"\nBefore Flood Period: {CONFIG['temporal']['before_flood']['start']} to {CONFIG['temporal']['before_flood']['end']}")
    print(f"After Flood Period: {CONFIG['temporal']['after_flood']['start']} to {CONFIG['temporal']['after_flood']['end']}")
    print(f"\nSAR Parameters:")
    print(f"  Sensor: {CONFIG['sar_params']['sensor']}")
    print(f"  Product Type: {CONFIG['sar_params']['product_type']}")
    print(f"  Mode: {CONFIG['sar_params']['mode']}")
    print(f"  Polarization: {', '.join(CONFIG['sar_params']['polarization'])}")
    print(f"\nOutput Directory: {CONFIG['output']['output_dir']}")
    print("=" * 70)


def create_output_directory():
    """Create output directory if it doesn't exist."""
    output_dir = CONFIG['output']['output_dir']
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")
    return output_dir


def generate_google_earth_engine_query():
    """Generate Google Earth Engine query code for Sentinel-1 collection."""
    bbox = CONFIG['location']['bbox']
    before_start = CONFIG['temporal']['before_flood']['start']
    before_end = CONFIG['temporal']['before_flood']['end']
    after_start = CONFIG['temporal']['after_flood']['start']
    after_end = CONFIG['temporal']['after_flood']['end']
    
    query_code = f"""
# Google Earth Engine Query for Charleston Peninsula SAR Collection
# Requires: earthengine-api package and authentication

import ee
ee.Initialize()

# Define area of interest
aoi = ee.Geometry.Rectangle([
    {bbox['min_lon']},  # min_lon
    {bbox['min_lat']},  # min_lat
    {bbox['max_lon']},  # max_lon
    {bbox['max_lat']}   # max_lat
])

# Load Sentinel-1 collection
s1_collection = ee.ImageCollection('COPERNICUS/S1_GRD') \\
    .filterBounds(aoi) \\
    .filter(ee.Filter.listContains('system:band_names', 'VV')) \\
    .filter(ee.Filter.eq('instrumentMode', 'IW'))

# Before flood images
before_flood = s1_collection.filterDate('{before_start}', '{before_end}')

# After flood images
after_flood = s1_collection.filterDate('{after_start}', '{after_end}')

# Get first available image from each period
before_image = before_flood.first()
after_image = after_flood.first()

# Export images
task_before = ee.batch.Export.image.toDrive(
    image=before_image.select('VV'),
    description='Charleston_Before_Flood_Nov2015',
    folder='SAR_Charleston',
    region=aoi,
    scale=10,
    crs='EPSG:32617'
)

task_after = ee.batch.Export.image.toDrive(
    image=after_image.select('VV'),
    description='Charleston_After_Flood_Nov2015',
    folder='SAR_Charleston',
    region=aoi,
    scale=10,
    crs='EPSG:32617'
)

# Start export tasks
task_before.start()
task_after.start()

print("Export tasks started. Check Tasks tab in Earth Engine Code Editor.")
"""
    return query_code


def generate_copernicus_api_query():
    """Generate Copernicus Open Access Hub API query."""
    bbox = CONFIG['location']['bbox']
    before_start = CONFIG['temporal']['before_flood']['start']
    before_end = CONFIG['temporal']['before_flood']['end']
    after_start = CONFIG['temporal']['after_flood']['start']
    after_end = CONFIG['temporal']['after_flood']['end']
    
    query_info = {
        "api_endpoint": "https://scihub.copernicus.eu/dhus/search",
        "queries": {
            "before_flood": {
                "url": f"https://scihub.copernicus.eu/dhus/search?q="
                       f"platformname:Sentinel-1 AND "
                       f"producttype:GRD AND "
                       f"beginposition:[{before_start}T00:00:00.000Z TO {before_end}T23:59:59.999Z] AND "
                       f"footprint:\"Intersects(POLYGON(({bbox['min_lon']} {bbox['min_lat']}, "
                       f"{bbox['max_lon']} {bbox['min_lat']}, "
                       f"{bbox['max_lon']} {bbox['max_lat']}, "
                       f"{bbox['min_lon']} {bbox['max_lat']}, "
                       f"{bbox['min_lon']} {bbox['min_lat']})))\"",
                "description": "Before flood SAR imagery query"
            },
            "after_flood": {
                "url": f"https://scihub.copernicus.eu/dhus/search?q="
                       f"platformname:Sentinel-1 AND "
                       f"producttype:GRD AND "
                       f"beginposition:[{after_start}T00:00:00.000Z TO {after_end}T23:59:59.999Z] AND "
                       f"footprint:\"Intersects(POLYGON(({bbox['min_lon']} {bbox['min_lat']}, "
                       f"{bbox['max_lon']} {bbox['min_lat']}, "
                       f"{bbox['max_lon']} {bbox['max_lat']}, "
                       f"{bbox['min_lon']} {bbox['max_lat']}, "
                       f"{bbox['min_lon']} {bbox['min_lat']})))\"",
                "description": "After flood SAR imagery query"
            }
        },
        "authentication": {
            "note": "Requires Copernicus Open Access Hub account credentials",
            "username": "YOUR_USERNAME",
            "password": "YOUR_PASSWORD"
        }
    }
    return query_info


def generate_asf_vertex_query():
    """Generate ASF Vertex query information."""
    bbox = CONFIG['location']['bbox']
    before_start = CONFIG['temporal']['before_flood']['start']
    before_end = CONFIG['temporal']['before_flood']['end']
    after_start = CONFIG['temporal']['after_flood']['start']
    after_end = CONFIG['temporal']['after_flood']['end']
    
    query_info = {
        "api_endpoint": "https://api.daac.asf.alaska.edu/services/search/param",
        "queries": {
            "before_flood": {
                "parameters": {
                    "platform": "Sentinel-1A",
                    "processingLevel": "GRD_HD",
                    "beamMode": "IW",
                    "start": before_start,
                    "end": before_end,
                    "output": "json",
                    "polygon": f"{bbox['min_lon']},{bbox['min_lat']},"
                               f"{bbox['max_lon']},{bbox['min_lat']},"
                               f"{bbox['max_lon']},{bbox['max_lat']},"
                               f"{bbox['min_lon']},{bbox['max_lat']},"
                               f"{bbox['min_lon']},{bbox['min_lat']}"
                }
            },
            "after_flood": {
                "parameters": {
                    "platform": "Sentinel-1A",
                    "processingLevel": "GRD_HD",
                    "beamMode": "IW",
                    "start": after_start,
                    "end": after_end,
                    "output": "json",
                    "polygon": f"{bbox['min_lon']},{bbox['min_lat']},"
                               f"{bbox['max_lon']},{bbox['min_lat']},"
                               f"{bbox['max_lon']},{bbox['max_lat']},"
                               f"{bbox['min_lon']},{bbox['max_lat']},"
                               f"{bbox['min_lon']},{bbox['min_lat']}"
                }
            }
        }
    }
    return query_info


def save_queries_to_files(output_dir: str):
    """Save generated queries to files for reference."""
    # Save Google Earth Engine query
    gee_code = generate_google_earth_engine_query()
    gee_file = os.path.join(output_dir, "google_earth_engine_query.py")
    with open(gee_file, 'w') as f:
        f.write(gee_code)
    print(f"\n✓ Saved Google Earth Engine query to: {gee_file}")
    
    # Save Copernicus API query
    copernicus_query = generate_copernicus_api_query()
    copernicus_file = os.path.join(output_dir, "copernicus_api_queries.json")
    with open(copernicus_file, 'w') as f:
        json.dump(copernicus_query, f, indent=2)
    print(f"✓ Saved Copernicus API queries to: {copernicus_file}")
    
    # Save ASF Vertex query
    asf_query = generate_asf_vertex_query()
    asf_file = os.path.join(output_dir, "asf_vertex_queries.json")
    with open(asf_file, 'w') as f:
        json.dump(asf_query, f, indent=2)
    print(f"✓ Saved ASF Vertex queries to: {asf_file}")


def main():
    """Main function to run SAR collection setup."""
    print_config_summary()
    
    # Create output directory
    output_dir = create_output_directory()
    
    # Generate and save queries
    print("\nGenerating queries for different data sources...")
    save_queries_to_files(output_dir)
    
    # Save configuration
    config_file = os.path.join(output_dir, "collection_config.json")
    with open(config_file, 'w') as f:
        json.dump(CONFIG, f, indent=2)
    print(f"✓ Saved configuration to: {config_file}")
    
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("1. Choose a data source (Google Earth Engine, Copernicus, or ASF)")
    print("2. Set up authentication/credentials for your chosen source")
    print("3. Run the appropriate query script from the output directory")
    print("4. Download the SAR imagery files")
    print("5. Process and analyze the before/after flood images")
    print("=" * 70)
    print("\nQuery files have been generated in the 'sar_data' directory.")
    print("Review the generated query files for instructions on how to use them.")


if __name__ == "__main__":
    main()

