"""
Alternative SAR Inundation Mapping Script using ASF Vertex API
for Charleston Peninsula Flood Event - November 2015

This script uses ASF Vertex API to search and download SAR imagery,
then processes it to show inundation.
"""

import os
import json
import requests
from datetime import datetime
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

# Load ASF queries
ASF_QUERIES_PATH = "sar_data/asf_vertex_queries.json"
CONFIG_PATH = "sar_data/collection_config.json"

def load_queries():
    """Load ASF Vertex queries."""
    with open(ASF_QUERIES_PATH, 'r') as f:
        return json.load(f)

def load_config():
    """Load configuration."""
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def search_asf_products(query_params: Dict) -> List[Dict]:
    """Search for SAR products using ASF Vertex API."""
    api_endpoint = "https://api.daac.asf.alaska.edu/services/search/param"
    
    print(f"Searching ASF Vertex for products...")
    print(f"Parameters: {json.dumps(query_params, indent=2)}")
    
    try:
        response = requests.get(api_endpoint, params=query_params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        products = data.get('results', [])
        
        print(f"✓ Found {len(products)} products")
        return products
    except Exception as e:
        print(f"Error searching ASF: {e}")
        return []

def display_products(products: List[Dict], period: str):
    """Display found products."""
    if not products:
        print(f"No products found for {period} period.")
        return
    
    print(f"\n{period.upper()} FLOOD PERIOD - Found Products:")
    print("-" * 70)
    for i, product in enumerate(products[:5], 1):  # Show first 5
        print(f"{i}. {product.get('granuleName', 'Unknown')}")
        print(f"   Date: {product.get('startTime', 'Unknown')}")
        print(f"   Platform: {product.get('platform', 'Unknown')}")
        print(f"   Beam Mode: {product.get('beamMode', 'Unknown')}")
        print(f"   Download URL: {product.get('browse', 'N/A')}")
        print()
    
    if len(products) > 5:
        print(f"... and {len(products) - 5} more products")

def get_download_urls(products: List[Dict]) -> List[str]:
    """Extract download URLs from products."""
    urls = []
    for product in products:
        # ASF provides download URLs in the product metadata
        download_url = product.get('url', '')
        if download_url:
            urls.append(download_url)
    return urls

def generate_download_script(products_before: List[Dict], products_after: List[Dict], 
                            output_dir: str):
    """Generate a script to download products."""
    script_content = """#!/bin/bash
# ASF Vertex Download Script for Charleston Peninsula SAR Imagery
# Generated automatically - modify as needed

# Create download directories
mkdir -p downloads/before_flood
mkdir -p downloads/after_flood

# Download before flood products
"""
    
    if products_before:
        script_content += "\n# Before Flood Products (November 1-5, 2015)\n"
        for i, product in enumerate(products_before[:3], 1):  # Limit to 3
            url = product.get('url', '')
            filename = product.get('granuleName', f'before_{i}.zip')
            if url:
                script_content += f"# wget -O downloads/before_flood/{filename} '{url}'\n"
    
    if products_after:
        script_content += "\n# After Flood Products (November 15-30, 2015)\n"
        for i, product in enumerate(products_after[:3], 1):  # Limit to 3
            url = product.get('url', '')
            filename = product.get('granuleName', f'after_{i}.zip')
            if url:
                script_content += f"# wget -O downloads/after_flood/{filename} '{url}'\n"
    
    script_content += """
# Note: Uncomment the wget lines above to download
# ASF requires authentication for downloads - you may need to:
# 1. Create an account at https://urs.earthdata.nasa.gov/
# 2. Use wget with credentials or curl with authentication
"""
    
    script_path = os.path.join(output_dir, 'download_asf_products.sh')
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"✓ Download script saved to: {script_path}")

def generate_processing_instructions(output_dir: str):
    """Generate instructions for processing downloaded SAR data."""
    instructions = """
# Processing Instructions for ASF SAR Imagery

## 1. Download Products
- Use the generated download script or manually download from ASF Vertex
- Products are typically in SAFE format (Sentinel-1) or other SAR formats

## 2. Process SAR Images
Recommended tools:
- **SNAP (ESA Sentinel Application Platform)**: Free, open-source
  - Download: https://step.esa.int/main/toolboxes/snap/
  - Use for: Calibration, terrain correction, speckle filtering
  
- **Python with rasterio/snap-python**:
  ```python
  import rasterio
  from snappy import ProductIO
  
  # Read SAFE product
  product = ProductIO.readProduct('path/to/product.SAFE')
  ```

## 3. Create Inundation Map
Steps:
1. Calibrate both before/after images to sigma-naught (sigma-0)
2. Apply terrain correction
3. Apply speckle filter (Lee filter recommended)
4. Calculate difference: after - before
5. Threshold to identify flooded areas (typically < -3 dB decrease)
6. Create visualization

## 4. Visualization
- Use QGIS, ArcGIS, or Python (matplotlib/rasterio) to create maps
- Flooded areas typically appear as dark regions in SAR (low backscatter)
- Create RGB composite: Red=after, Green=before, Blue=difference

## 5. Export Results
- Export as GeoTIFF for GIS analysis
- Create PNG/JPG for presentations
- Include metadata (acquisition dates, processing parameters)
"""
    
    instructions_path = os.path.join(output_dir, 'processing_instructions.md')
    with open(instructions_path, 'w', encoding='utf-8') as f:
        f.write(instructions)
    
    print(f"✓ Processing instructions saved to: {instructions_path}")

def main():
    """Main function."""
    print("="*70)
    print("ASF VERTEX SAR PRODUCT SEARCH - CHARLESTON PENINSULA")
    print("="*70)
    
    # Load queries and config
    try:
        queries_data = load_queries()
        config = load_config()
    except FileNotFoundError as e:
        print(f"Error: Required files not found. {e}")
        print("Please run collect_sar_imagery.py first.")
        return
    
    # Create output directory
    output_dir = os.path.join(config['output']['output_dir'], 'asf_search_results')
    os.makedirs(output_dir, exist_ok=True)
    
    # Search for before flood products
    print("\n" + "="*70)
    print("SEARCHING FOR BEFORE FLOOD PRODUCTS")
    print("="*70)
    before_params = queries_data['queries']['before_flood']['parameters']
    products_before = search_asf_products(before_params)
    display_products(products_before, "before flood")
    
    # Search for after flood products
    print("\n" + "="*70)
    print("SEARCHING FOR AFTER FLOOD PRODUCTS")
    print("="*70)
    after_params = queries_data['queries']['after_flood']['parameters']
    products_after = search_asf_products(after_params)
    display_products(products_after, "after flood")
    
    # Save results
    results = {
        'before_flood': products_before,
        'after_flood': products_after,
        'search_date': str(datetime.now())
    }
    
    results_path = os.path.join(output_dir, 'search_results.json')
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✓ Search results saved to: {results_path}")
    
    # Generate download script
    generate_download_script(products_before, products_after, output_dir)
    
    # Generate processing instructions
    generate_processing_instructions(output_dir)
    
    print("\n" + "="*70)
    print("SEARCH COMPLETE")
    print("="*70)
    print(f"Total products found:")
    print(f"  Before flood: {len(products_before)}")
    print(f"  After flood: {len(products_after)}")
    print(f"\nNext steps:")
    print(f"1. Review search results in: {results_path}")
    print(f"2. Use download script to get products")
    print(f"3. Process images using SNAP or Python")
    print(f"4. Follow processing instructions for inundation mapping")
    print("="*70)

if __name__ == "__main__":
    main()

