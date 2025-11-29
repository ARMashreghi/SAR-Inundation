# SAR Imagery Collection Prompt: Charleston Peninsula Flood Event - November 2015

## Objective

Collect Synthetic Aperture Radar (SAR) imagery of the Charleston Peninsula, South Carolina, USA, to analyze flood inundation before and after the flood event in November 2015.

## Location Specifications

- **Region**: Charleston Peninsula, Charleston County, South Carolina, USA
- **Geographic Coordinates**: 
  - Latitude: 32.7765° N to 32.8000° N
  - Longitude: 79.9311° W to 79.9600° W
- **Area of Interest (AOI)**: Bounding box or polygon covering the Charleston Peninsula including downtown Charleston and surrounding areas

## Temporal Requirements

- **Time Period**: November 2015
- **Before Flood Image**: 
  - Target date: Early November 2015 (preferably November 1-5, 2015)
  - Purpose: Baseline reference showing normal conditions
- **After Flood Image**: 
  - Target date: Mid-to-late November 2015 (preferably November 15-30, 2015)
  - Purpose: Post-flood conditions showing inundation extent
- **Temporal Resolution**: Daily or multi-temporal if available

## SAR Sensor Specifications

- **Preferred Mission**: Sentinel-1 (C-band SAR)
  - Sentinel-1A was operational in 2015
  - Interferometric Wide (IW) swath mode preferred
  - Ground Range Detected (GRD) or Single Look Complex (SLC) products
- **Alternative Missions** (if Sentinel-1 unavailable):
  - RADARSAT-2 (C-band)
  - TerraSAR-X (X-band)
  - ALOS-2 PALSAR-2 (L-band)

## Data Parameters

- **Polarization**: 
  - VV (Vertical-Vertical) - primary for water detection
  - VH (Vertical-Horizontal) - secondary for enhanced contrast
  - Dual-polarization (VV+VH) preferred
- **Incidence Angle**: 30-45 degrees (optimal for flood detection)
- **Spatial Resolution**: ≤ 20 meters (preferably 10-20m)
- **Orbit Direction**: Ascending or descending (both acceptable)

## Data Processing Requirements

- **Radiometric Calibration**: Sigma-naught (σ°) calibrated
- **Geometric Correction**: Terrain corrected (if available)
- **Speckle Filtering**: Lee filter or similar (optional, for visualization)
- **Coordinate System**: WGS84 / UTM Zone 17N (EPSG:32617) or geographic coordinates

## Output Specifications

- **Format**: GeoTIFF or NetCDF
- **Projection**: UTM Zone 17N or Geographic (WGS84)
- **Metadata**: Include acquisition date, sensor, orbit, polarization, and processing level
- **Deliverables**:
  1. Pre-flood SAR image (early November 2015)
  2. Post-flood SAR image (mid-to-late November 2015)
  3. Difference/comparison visualization (optional)

## Quality Criteria

- **Cloud-free conditions**: Not applicable (SAR penetrates clouds)
- **Minimal artifacts**: Low speckle noise, no major processing errors
- **Temporal consistency**: Similar acquisition geometry between before/after images
- **Coverage**: Complete coverage of Charleston Peninsula AOI

## Additional Context

- **Flood Event**: Historical flood event in Charleston, SC in November 2015
- **Application**: Flood inundation mapping and extent analysis
- **Analysis Goals**: 
  - Identify flooded areas through backscatter changes
  - Quantify inundation extent
  - Compare pre- and post-flood conditions

## Data Sources to Query

1. **Copernicus Open Access Hub** (Sentinel-1 data)
2. **Alaska Satellite Facility (ASF)** - Vertex
3. **Google Earth Engine** (Sentinel-1 collection)
4. **Sentinel Hub** (commercial API)
5. **USGS EarthExplorer** (if RADARSAT-2 available)

## Query String Example

```
Location: Charleston Peninsula, SC (32.7765°N, 79.9311°W)
Date Range: 2015-11-01 to 2015-11-30
Sensor: Sentinel-1A
Product Type: GRD
Polarization: VV, VH
Mode: IW
Orbit: Ascending or Descending
```

## Notes

- Sentinel-1A began operations in April 2014, so data should be available for November 2015
- The Charleston flood event in November 2015 was significant, making it a good case study
- SAR backscatter typically decreases over water/flooded areas (dark pixels) compared to non-flooded land (bright pixels)
- Consider acquiring multiple dates within November for temporal analysis

