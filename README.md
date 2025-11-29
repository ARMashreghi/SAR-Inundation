# SAR-Inundation

SAR (Synthetic Aperture Radar) Inundation Mapping for Charleston Peninsula Flood Event - November 2015

This project collects and processes Sentinel-1 SAR imagery to analyze flood inundation before and after the November 2015 flood event in Charleston Peninsula, South Carolina, USA.

## Project Structure

```
SAR-Inundation/
├── collect_sar_imagery.py              # Initial setup script - generates queries
├── generate_inundation_maps.py         # Main script - Google Earth Engine approach
├── generate_inundation_maps_asf.py     # Alternative - ASF Vertex API approach
├── requirements.txt                    # Python dependencies
├── SAR_Collection_Prompt_Charleston_Nov2015.md  # Detailed collection prompt
└── sar_data/                          # Output directory
    ├── collection_config.json         # Configuration parameters
    ├── google_earth_engine_query.py   # GEE query code
    ├── copernicus_api_queries.json    # Copernicus API queries
    ├── asf_vertex_queries.json        # ASF Vertex queries
    └── maps/                          # Generated maps and visualizations
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Earth Engine (Recommended)

For the main script using Google Earth Engine:

```bash
# Install Earth Engine API
pip install earthengine-api

# Authenticate (first time only)
earthengine authenticate
```

### 3. Run the Collection Setup

```bash
python collect_sar_imagery.py
```

This generates query files and configuration for different data sources.

### 4. Generate Inundation Maps

**Option A: Using Google Earth Engine (Recommended)**
```bash
python generate_inundation_maps.py
```

This script will:
- Fetch Sentinel-1 SAR imagery before and after the flood
- Calculate inundation areas
- Export images to Google Drive
- Generate visualization maps

**Option B: Using ASF Vertex API**
```bash
python generate_inundation_maps_asf.py
```

This script will:
- Search ASF Vertex for available SAR products
- Generate download scripts
- Provide processing instructions

## Output Files

### Google Earth Engine Script Outputs:
- **Google Drive folder**: `SAR_Charleston/`
  - `Charleston_Before_Flood_Nov2015.tif` - Pre-flood SAR image
  - `Charleston_After_Flood_Nov2015.tif` - Post-flood SAR image
  - `Charleston_RGB_Composite_Nov2015.tif` - RGB composite visualization
  - `Charleston_Inundation_Map_Nov2015.tif` - Inundation mask

- **Local files** (in `sar_data/maps/`):
  - `inundation_map_viewer.html` - Interactive HTML map viewer
  - `map_visualization_info.json` - Map metadata

### ASF Script Outputs:
- `asf_search_results/search_results.json` - Found products
- `asf_search_results/download_asf_products.sh` - Download script
- `asf_search_results/processing_instructions.md` - Processing guide

## Configuration

The collection parameters are defined in `sar_data/collection_config.json`:

- **Location**: Charleston Peninsula, SC
  - Bounding Box: 32.7765°N to 32.8000°N, 79.9600°W to 79.9311°W
- **Temporal**:
  - Before flood: November 1-5, 2015
  - After flood: November 15-30, 2015
- **SAR Parameters**:
  - Sensor: Sentinel-1
  - Product Type: GRD (Ground Range Detected)
  - Mode: IW (Interferometric Wide)
  - Polarization: VV, VH

## Understanding the Results

### SAR Inundation Detection

- **Water appears dark** in SAR imagery (low backscatter)
- **Flooded areas** show decreased backscatter compared to pre-flood conditions
- The **inundation map** highlights areas where backscatter decreased significantly (typically >3 dB)

### Visualization

- **RGB Composite**: 
  - Red channel: After flood image (inverted)
  - Green channel: Before flood image (inverted)
  - Blue channel: Difference map
  - Dark areas indicate potential flooding

- **Inundation Mask**: Binary map showing flooded areas (white) vs. non-flooded (black)

## Data Sources

1. **Google Earth Engine** - Easiest to use, requires authentication
2. **Copernicus Open Access Hub** - Direct Sentinel-1 access
3. **ASF Vertex** - Alaska Satellite Facility, comprehensive SAR archive
4. **Sentinel Hub** - Commercial API (requires subscription)

## Processing Workflow

1. **Data Collection**: Fetch SAR imagery for before/after periods
2. **Pre-processing**: Calibration, terrain correction, speckle filtering
3. **Inundation Detection**: Calculate difference and apply thresholds
4. **Visualization**: Create maps and export results
5. **Analysis**: Quantify flood extent and affected areas

## Requirements

- Python 3.7+
- Google Earth Engine account (for GEE script)
- Internet connection for data download
- Optional: GIS software (QGIS, ArcGIS) for advanced analysis

## Notes

- Sentinel-1A was operational in 2015, so data should be available
- SAR data is weather-independent (penetrates clouds)
- Processing may take time depending on image size and network speed
- Google Drive exports may take several minutes to hours to complete

## Troubleshooting

### Earth Engine Authentication Issues
```bash
earthengine authenticate --force
```

### No Images Found
- Check date ranges - images may not be available for exact dates
- Try broader date ranges
- Verify area of interest coordinates

### Export Tasks Not Appearing
- Check Google Drive permissions
- Verify Earth Engine quota limits
- Monitor tasks at: https://code.earthengine.google.com/tasks

## References

- [Sentinel-1 Mission](https://sentinel.esa.int/web/sentinel/missions/sentinel-1)
- [Google Earth Engine](https://earthengine.google.com/)
- [ASF Vertex](https://vertex.daac.asf.alaska.edu/)
- [Copernicus Open Access Hub](https://scihub.copernicus.eu/)

## License

This project is for research and educational purposes.
