# How to Get Your Inundation Maps

## Quick Summary

To generate the maps, you need to complete Earth Engine authentication **once**, then run the script. Here's exactly what to do:

## Step-by-Step Instructions

### 1. Install Dependencies (One-time setup)
```bash
pip install matplotlib numpy
```
(You already have earthengine-api installed)

### 2. Authenticate Earth Engine (One-time, required)

**Option A: Using Command Line (Recommended)**
1. Open a **NEW** PowerShell or Command Prompt window
2. Navigate to your project: `cd C:\GitHub\SAR-Inundation\SAR-Inundation`
3. Run: `earthengine authenticate`
4. A browser window will open - complete the authentication
5. Wait for "Successfully saved authorization credentials" message
6. Close that terminal window

**Option B: Sign up first (if you haven't)**
- Go to: https://earthengine.google.com/signup/
- Sign up with your Google account
- Wait for approval (usually instant)
- Then do Option A above

### 3. Generate the Maps

Once authenticated, run:
```bash
python generate_inundation_maps.py
```

This will:
- ✅ Fetch Sentinel-1 SAR imagery for November 2015
- ✅ Process before/after flood images  
- ✅ Calculate inundation areas
- ✅ Generate maps in `sar_data/maps/` folder
- ✅ Export to Google Drive `SAR_Charleston/` folder

### 4. Find Your Maps

After the script completes, check:

**Local files:**
- `sar_data/maps/inundation_map_viewer.html` - Interactive map
- `sar_data/maps/map_visualization_info.json` - Map metadata

**Google Drive:**
- Go to your Google Drive
- Look for folder: `SAR_Charleston/`
- Contains: Before/After images, RGB composite, Inundation map (all as GeoTIFF files)

## Troubleshooting

### "Authentication required" error
- Make sure you completed Step 2 above
- Try running `earthengine authenticate` again
- Check that credentials file exists: `C:\Users\YourName\.config\earthengine\credentials`

### "No images found" error
- The dates might not have available Sentinel-1 data
- Try adjusting dates in `sar_data/collection_config.json`
- Check if Sentinel-1A was operational in November 2015

### Script runs but no maps appear
- Check `sar_data/maps/` folder
- Check Google Drive `SAR_Charleston/` folder
- Export tasks may take time - check: https://code.earthengine.google.com/tasks

## Alternative: Use ASF Script (No Earth Engine)

If you prefer not to use Earth Engine:

```bash
python generate_inundation_maps_asf.py
```

This will search for products and provide download instructions, but requires manual processing.

## Need Help?

The authentication is a **one-time setup**. Once done, you can generate maps anytime by just running:
```bash
python generate_inundation_maps.py
```

