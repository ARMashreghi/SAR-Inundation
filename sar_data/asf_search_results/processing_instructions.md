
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
