"""
SAR Inundation Mapping Script for Charleston Peninsula Flood Event - November 2015

This script:
1. Fetches Sentinel-1 SAR imagery before and after the flood
2. Processes the images to detect inundation
3. Generates visualization maps
4. Exports the imagery showing flooded areas
"""

import os
import json
from datetime import datetime
from typing import Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# Try importing required libraries
try:
    import ee
    EE_AVAILABLE = True
except ImportError:
    EE_AVAILABLE = False
    print("Warning: Google Earth Engine not available. Install with: pip install earthengine-api")

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import LinearSegmentedColormap
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: Matplotlib not available. Install with: pip install matplotlib")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("Warning: Requests not available. Install with: pip install requests")

# Load configuration
CONFIG_PATH = "sar_data/collection_config.json"

def load_config():
    """Load configuration from JSON file."""
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def initialize_earth_engine():
    """Initialize Google Earth Engine."""
    if not EE_AVAILABLE:
        raise ImportError("Google Earth Engine API not installed. Run: pip install earthengine-api")
    
    try:
        ee.Initialize()
        print("✓ Google Earth Engine initialized successfully")
        return True
    except Exception as e:
        error_msg = str(e)
        if "authorize" in error_msg.lower() or "authenticate" in error_msg.lower():
            print(f"\n⚠ Authentication Required")
            print("="*70)
            print("Earth Engine credentials not found or expired.")
            print("\nTo authenticate:")
            print("1. Open a new terminal/command prompt")
            print("2. Run: earthengine authenticate")
            print("3. Complete the browser authentication")
            print("4. Then run this script again")
            print("="*70)
            return False
        else:
            print(f"Error initializing Earth Engine: {e}")
            return False

def fetch_sar_imagery_gee(config: Dict):
    """Fetch SAR imagery using Google Earth Engine."""
    if not initialize_earth_engine():
        return None, None, None
    
    # Define area of interest
    bbox = config['location']['bbox']
    aoi = ee.Geometry.Rectangle([
        bbox['min_lon'],
        bbox['min_lat'],
        bbox['max_lon'],
        bbox['max_lat']
    ])
    
    print("\nFetching SAR imagery from Google Earth Engine...")
    
    # Load Sentinel-1 collection
    s1_collection = ee.ImageCollection('COPERNICUS/S1_GRD') \
        .filterBounds(aoi) \
        .filter(ee.Filter.listContains('system:band_names', 'VV')) \
        .filter(ee.Filter.eq('instrumentMode', 'IW'))
    
    # Before flood images
    before_start = config['temporal']['before_flood']['start']
    before_end = config['temporal']['before_flood']['end']
    before_flood = s1_collection.filterDate(before_start, before_end)
    
    # After flood images
    after_start = config['temporal']['after_flood']['start']
    after_end = config['temporal']['after_flood']['end']
    after_flood = s1_collection.filterDate(after_start, after_end)
    
    # Get first available image from each period
    try:
        before_image = before_flood.first()
        after_image = after_flood.first()
        
        # Get image info
        before_info = before_image.getInfo()
        after_info = after_image.getInfo()
        
        print(f"✓ Found before flood image: {before_info.get('id', 'Unknown')}")
        print(f"✓ Found after flood image: {after_info.get('id', 'Unknown')}")
        
        return before_image, after_image, aoi
    except Exception as e:
        print(f"Error fetching images: {e}")
        print("Note: Images may not be available for the specified dates.")
        return None, None, None

def download_image_gee(image, aoi, filename: str, output_dir: str):
    """Download image from Google Earth Engine."""
    try:
        # Get image URL
        url = image.select('VV').getDownloadUrl({
            'scale': 10,
            'crs': 'EPSG:4326',
            'region': aoi
        })
        
        # Download image
        if REQUESTS_AVAILABLE:
            response = requests.get(url)
            if response.status_code == 200:
                filepath = os.path.join(output_dir, filename)
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                print(f"✓ Downloaded: {filename}")
                return filepath
        else:
            print(f"Note: Image URL generated for {filename}")
            print(f"URL: {url}")
            return None
    except Exception as e:
        print(f"Error downloading {filename}: {e}")
        return None

def calculate_inundation(before_image, after_image, aoi):
    """Calculate inundation map from before and after images."""
    print("\nCalculating inundation map...")
    
    try:
        # Select VV polarization for both images
        before_vv = before_image.select('VV')
        after_vv = after_image.select('VV')
        
        # Apply speckle filtering
        before_filtered = before_vv.focal_median(radius=50, units='meters')
        after_filtered = after_vv.focal_median(radius=50, units='meters')
        
        # Calculate difference (flooded areas typically have lower backscatter)
        # In SAR, water appears dark (low backscatter)
        difference = before_filtered.subtract(after_filtered)
        
        # Threshold for inundation detection
        # Negative values indicate lower backscatter in after image (potential flooding)
        # We'll use a threshold to identify significant decreases
        threshold = -3  # dB threshold
        inundation = difference.lt(threshold).And(after_filtered.lt(-15))  # Additional check for low backscatter
        
        # Create RGB composite for visualization
        # Red: after image (flooded areas will be dark)
        # Green: before image
        # Blue: difference map
        rgb_composite = ee.Image.cat([
            after_filtered.multiply(-1),  # Invert for better visualization
            before_filtered.multiply(-1),
            difference.multiply(-1)
        ]).rename(['Red', 'Green', 'Blue'])
        
        # Create inundation overlay (red mask for flooded areas)
        inundation_mask = inundation.multiply(255).byte()
        
        print("✓ Inundation calculation complete")
        return rgb_composite, inundation, inundation_mask, before_filtered, after_filtered
        
    except Exception as e:
        print(f"Error calculating inundation: {e}")
        return None, None, None, None, None

def export_to_drive_gee(before_image, after_image, rgb_composite, inundation, 
                        inundation_mask, aoi, output_dir: str):
    """Export images to Google Drive."""
    print("\nExporting images to Google Drive...")
    
    try:
        # Export before flood image
        task_before = ee.batch.Export.image.toDrive(
            image=before_image.select('VV'),
            description='Charleston_Before_Flood_Nov2015',
            folder='SAR_Charleston',
            region=aoi,
            scale=10,
            crs='EPSG:32617',
            maxPixels=1e9
        )
        task_before.start()
        print("✓ Started export: Before Flood Image")
        
        # Export after flood image
        task_after = ee.batch.Export.image.toDrive(
            image=after_image.select('VV'),
            description='Charleston_After_Flood_Nov2015',
            folder='SAR_Charleston',
            region=aoi,
            scale=10,
            crs='EPSG:32617',
            maxPixels=1e9
        )
        task_after.start()
        print("✓ Started export: After Flood Image")
        
        # Export RGB composite
        task_rgb = ee.batch.Export.image.toDrive(
            image=rgb_composite,
            description='Charleston_RGB_Composite_Nov2015',
            folder='SAR_Charleston',
            region=aoi,
            scale=10,
            crs='EPSG:32617',
            maxPixels=1e9
        )
        task_rgb.start()
        print("✓ Started export: RGB Composite")
        
        # Export inundation map
        task_inundation = ee.batch.Export.image.toDrive(
            image=inundation_mask,
            description='Charleston_Inundation_Map_Nov2015',
            folder='SAR_Charleston',
            region=aoi,
            scale=10,
            crs='EPSG:32617',
            maxPixels=1e9
        )
        task_inundation.start()
        print("✓ Started export: Inundation Map")
        
        print("\n" + "="*70)
        print("EXPORT TASKS STARTED")
        print("="*70)
        print("Check your Google Drive 'SAR_Charleston' folder for the exported images.")
        print("You can also monitor tasks at: https://code.earthengine.google.com/tasks")
        print("="*70)
        
        return True
    except Exception as e:
        print(f"Error exporting to Drive: {e}")
        return False

def generate_map_visualization_gee(before_image, after_image, rgb_composite, 
                                   inundation, aoi, output_dir: str):
    """Generate map visualization using Earth Engine."""
    print("\nGenerating map visualization...")
    
    try:
        # Create a map
        map_url = rgb_composite.getMapId({
            'min': -25,
            'max': 0,
            'bands': ['Red', 'Green', 'Blue']
        })
        
        print(f"✓ Map visualization URL generated")
        print(f"Tile URL: {map_url['tile_fetcher'].url_format}")
        
        # Save map info
        map_info = {
            'tile_url': map_url['tile_fetcher'].url_format,
            'map_id': map_url['mapid'],
            'token': map_url['token']
        }
        
        map_info_path = os.path.join(output_dir, 'map_visualization_info.json')
        with open(map_info_path, 'w') as f:
            json.dump(map_info, f, indent=2)
        
        print(f"✓ Map info saved to: {map_info_path}")
        
        # Generate HTML viewer
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Charleston Peninsula SAR Inundation Map - November 2015</title>
    <script src="https://maps.googleapis.com/maps/api/js?key=YOUR_API_KEY"></script>
    <style>
        body {{ margin: 0; padding: 20px; font-family: Arial, sans-serif; }}
        #map {{ height: 800px; width: 100%; }}
        .info {{ margin-bottom: 20px; padding: 15px; background: #f0f0f0; border-radius: 5px; }}
    </style>
</head>
<body>
    <div class="info">
        <h2>Charleston Peninsula SAR Inundation Analysis - November 2015</h2>
        <p><strong>Location:</strong> Charleston Peninsula, South Carolina, USA</p>
        <p><strong>Before Flood:</strong> November 1-5, 2015</p>
        <p><strong>After Flood:</strong> November 15-30, 2015</p>
        <p><strong>Data Source:</strong> Sentinel-1 SAR (C-band)</p>
        <p><strong>Note:</strong> Dark areas in the after image indicate potential flooded regions (low SAR backscatter)</p>
    </div>
    <div id="map"></div>
    <script>
        function initMap() {{
            var map = new google.maps.Map(document.getElementById('map'), {{
                center: {{lat: 32.788, lng: -79.945}},
                zoom: 13
            }});
            
            // Add Earth Engine tile layer
            var eeTileUrl = '{map_url['tile_fetcher'].url_format}';
            var eeLayer = new google.maps.ImageMapType({{
                getTileUrl: function(coord, zoom) {{
                    return eeTileUrl.replace('{{x}}', coord.x).replace('{{y}}', coord.y).replace('{{z}}', zoom);
                }},
                tileSize: new google.maps.Size(256, 256),
                maxZoom: 18,
                name: 'SAR Inundation Map'
            }});
            map.overlayMapTypes.push(eeLayer);
        }}
        initMap();
    </script>
</body>
</html>
"""
        
        html_path = os.path.join(output_dir, 'inundation_map_viewer.html')
        with open(html_path, 'w') as f:
            f.write(html_content)
        
        print(f"✓ HTML viewer saved to: {html_path}")
        
        return True
    except Exception as e:
        print(f"Error generating map visualization: {e}")
        return False

def main():
    """Main function to generate inundation maps."""
    print("="*70)
    print("SAR INUNDATION MAPPING - CHARLESTON PENINSULA, NOVEMBER 2015")
    print("="*70)
    
    # Load configuration
    try:
        config = load_config()
    except FileNotFoundError:
        print(f"Error: Configuration file not found at {CONFIG_PATH}")
        print("Please run collect_sar_imagery.py first to generate the configuration.")
        return
    
    # Create output directory
    output_dir = config['output']['output_dir']
    maps_dir = os.path.join(output_dir, 'maps')
    os.makedirs(maps_dir, exist_ok=True)
    
    # Fetch SAR imagery
    if EE_AVAILABLE:
        before_image, after_image, aoi = fetch_sar_imagery_gee(config)
        
        if before_image is None or after_image is None:
            print("\nCould not fetch images. This may be due to:")
            print("1. No images available for the specified dates")
            print("2. Earth Engine authentication required (run: earthengine authenticate)")
            print("3. Network connectivity issues")
            return
        
        # Calculate inundation
        rgb_composite, inundation, inundation_mask, before_filtered, after_filtered = \
            calculate_inundation(before_image, after_image, aoi)
        
        if rgb_composite is None:
            print("Error calculating inundation. Exiting.")
            return
        
        # Export to Google Drive
        export_to_drive_gee(before_image, after_image, rgb_composite, inundation, 
                           inundation_mask, aoi, maps_dir)
        
        # Generate map visualization
        generate_map_visualization_gee(before_image, after_image, rgb_composite, 
                                      inundation, aoi, maps_dir)
        
        print("\n" + "="*70)
        print("PROCESSING COMPLETE")
        print("="*70)
        print(f"Output files saved to: {maps_dir}")
        print("\nNext steps:")
        print("1. Check Google Drive 'SAR_Charleston' folder for exported GeoTIFF files")
        print("2. Open 'inundation_map_viewer.html' in a web browser (requires Google Maps API key)")
        print("3. Process the exported images in GIS software (QGIS, ArcGIS) for detailed analysis")
        print("="*70)
    else:
        print("\nGoogle Earth Engine is not available.")
        print("Please install it with: pip install earthengine-api")
        print("Then authenticate with: earthengine authenticate")

if __name__ == "__main__":
    main()

