
# Google Earth Engine Query for Charleston Peninsula SAR Collection
# Requires: earthengine-api package and authentication

import ee
ee.Initialize()

# Define area of interest
aoi = ee.Geometry.Rectangle([
    -79.96,  # min_lon
    32.7765,  # min_lat
    -79.9311,  # max_lon
    32.8   # max_lat
])

# Load Sentinel-1 collection
s1_collection = ee.ImageCollection('COPERNICUS/S1_GRD') \
    .filterBounds(aoi) \
    .filter(ee.Filter.listContains('system:band_names', 'VV')) \
    .filter(ee.Filter.eq('instrumentMode', 'IW'))

# Before flood images
before_flood = s1_collection.filterDate('2015-11-01', '2015-11-05')

# After flood images
after_flood = s1_collection.filterDate('2015-11-15', '2015-11-30')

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
