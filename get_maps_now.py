"""
Quick script to help you get the inundation maps generated
This will guide you through authentication and then generate the maps
"""

import os
import subprocess
import sys
from pathlib import Path

def check_earth_engine_auth():
    """Check if Earth Engine is authenticated."""
    try:
        import ee
        try:
            ee.Initialize()
            return True, "✓ Earth Engine is authenticated!"
        except Exception as e:
            if "authorize" in str(e).lower() or "authenticate" in str(e).lower():
                return False, "✗ Authentication required"
            else:
                return False, f"✗ Error: {e}"
    except ImportError:
        return False, "✗ Earth Engine API not installed"

def install_dependencies():
    """Install required dependencies."""
    print("\n" + "="*70)
    print("STEP 1: Installing Dependencies")
    print("="*70)
    
    packages = ['earthengine-api', 'matplotlib', 'numpy']
    for package in packages:
        print(f"\nInstalling {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package], 
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"✓ {package} installed")
        except:
            print(f"⚠ {package} installation had issues (may already be installed)")

def authenticate_earth_engine():
    """Guide user through Earth Engine authentication."""
    print("\n" + "="*70)
    print("STEP 2: Earth Engine Authentication")
    print("="*70)
    
    print("\nTo authenticate Earth Engine:")
    print("1. Make sure you have a Google account")
    print("2. Sign up for Earth Engine at: https://earthengine.google.com/signup/")
    print("   (Approval is usually instant)")
    print("3. Open a NEW terminal/command prompt window")
    print("4. Navigate to this directory")
    print("5. Run: earthengine authenticate")
    print("6. Complete the browser authentication")
    print("7. Come back here and press Enter to continue...")
    
    input("\nPress Enter after you've completed authentication...")
    
    # Check if it worked
    is_auth, message = check_earth_engine_auth()
    print(f"\n{message}")
    return is_auth

def generate_maps():
    """Run the main script to generate maps."""
    print("\n" + "="*70)
    print("STEP 3: Generating Inundation Maps")
    print("="*70)
    
    print("\nRunning the map generation script...")
    print("This will:")
    print("- Fetch SAR imagery from Google Earth Engine")
    print("- Process before/after flood images")
    print("- Calculate inundation areas")
    print("- Export maps to sar_data/maps/ and Google Drive")
    print("\nThis may take several minutes...")
    
    try:
        subprocess.run([sys.executable, 'generate_inundation_maps.py'], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """Main function."""
    print("="*70)
    print("SAR INUNDATION MAPS - QUICK START GUIDE")
    print("="*70)
    print("\nThis script will help you:")
    print("1. Install dependencies")
    print("2. Authenticate Earth Engine")
    print("3. Generate the inundation maps")
    
    # Step 1: Install dependencies
    install_dependencies()
    
    # Step 2: Check/authenticate
    is_auth, message = check_earth_engine_auth()
    print(f"\n{message}")
    
    if not is_auth:
        if not authenticate_earth_engine():
            print("\n" + "="*70)
            print("AUTHENTICATION INCOMPLETE")
            print("="*70)
            print("\nPlease complete the authentication steps above.")
            print("Then run this script again or run:")
            print("  python generate_inundation_maps.py")
            return
    
    # Step 3: Generate maps
    if generate_maps():
        print("\n" + "="*70)
        print("SUCCESS!")
        print("="*70)
        print("\nYour maps have been generated!")
        print("\nCheck these locations:")
        print("1. Local folder: sar_data/maps/")
        print("2. Google Drive: SAR_Charleston/ folder")
        print("\nFiles generated:")
        print("- Before flood SAR image")
        print("- After flood SAR image")
        print("- RGB composite visualization")
        print("- Inundation map")
        print("- Interactive HTML viewer")
    else:
        print("\n" + "="*70)
        print("MAP GENERATION HAD ISSUES")
        print("="*70)
        print("\nPlease check the error messages above.")
        print("You can also try running directly:")
        print("  python generate_inundation_maps.py")

if __name__ == "__main__":
    main()

