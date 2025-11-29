"""
Helper script to set up and verify Google Earth Engine authentication
"""

import os
import subprocess
from pathlib import Path

def check_credentials():
    """Check if Earth Engine credentials exist."""
    cred_path = Path.home() / '.config' / 'earthengine' / 'credentials'
    return cred_path.exists()

def test_initialization():
    """Test if Earth Engine can be initialized."""
    try:
        import ee
        ee.Initialize()
        print("✓ Earth Engine is properly authenticated and initialized!")
        return True
    except Exception as e:
        print(f"✗ Earth Engine initialization failed: {e}")
        return False

def main():
    print("="*70)
    print("GOOGLE EARTH ENGINE AUTHENTICATION CHECK")
    print("="*70)
    
    # Check if credentials file exists
    if check_credentials():
        print("\n✓ Credentials file found")
    else:
        print("\n✗ Credentials file not found")
    
    # Test initialization
    print("\nTesting Earth Engine initialization...")
    if test_initialization():
        print("\n" + "="*70)
        print("SUCCESS! You're ready to run generate_inundation_maps.py")
        print("="*70)
    else:
        print("\n" + "="*70)
        print("AUTHENTICATION REQUIRED")
        print("="*70)
        print("\nTo authenticate Earth Engine:")
        print("1. Make sure you have a Google account")
        print("2. Sign up for Earth Engine at: https://earthengine.google.com/signup/")
        print("3. Once approved, run this command in a NEW terminal:")
        print("   earthengine authenticate")
        print("4. Complete the browser authentication")
        print("5. Run this script again to verify")
        print("="*70)
        
        # Offer to run authentication
        response = input("\nWould you like to run 'earthengine authenticate' now? (y/n): ")
        if response.lower() == 'y':
            print("\nRunning authentication...")
            try:
                subprocess.run(['earthengine', 'authenticate'], check=True)
                print("\n✓ Authentication command completed")
                print("Please complete the browser authentication, then run this script again.")
            except subprocess.CalledProcessError:
                print("\n✗ Authentication command failed")
            except FileNotFoundError:
                print("\n✗ 'earthengine' command not found. Make sure earthengine-api is installed.")

if __name__ == "__main__":
    main()

