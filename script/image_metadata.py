#!/usr/bin/env python
# coding: utf-8

#import libraries
import subprocess
import json
from geopy.geocoders import Nominatim
from pathlib import Path

#import the exiftool by giving its path
"Download exiftool from https://exiftool.org/index.html link and place it in folder, call the .exe file below"
exifToolPath =  #path of exiftool location
#import the ffprobe by giving its path
ffprobePath =  #path of exiftool location
#sample image path 
imgPath = #sample image path

def exif_meta(imgPath):
    #use Exif tool to get the metadata
    result = subprocess.run(
        [exifToolPath, "-j", str(imgPath)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )

    metadata = json.loads(result.stdout)[0]

    # Print output
    #for k, v in metadata.items():
    #    print(f"{k:35}: {v}")
    #Extract location Original (where photo was taken)
    latitude  = metadata.get("GPSLatitude")
    longitude = metadata.get("GPSLongitude")
    # Extract Date/Time Original (when photo was taken)
    date_taken = metadata.get("DateTimeOriginal")
    def dms_to_decimal(dms_str):
        """
        Convert DMS string from ExifTool (e.g. '43 deg 28\' 2.81" N')
        to decimal degrees.
        """
        dms_str = dms_str.replace("deg", "°")
        parts = dms_str.strip().split()
        deg = float(parts[0])
        minutes = float(parts[2].replace("'", ""))
        seconds = float(parts[3].replace('"', ""))
        direction = parts[4]

        decimal = deg + (minutes/60.0) + (seconds/3600.0)
        if direction in ["S", "W"]:
            decimal *= -1
        return decimal

    print("Photo taken on:", date_taken)
    print("Latitude :", latitude)
    print("Longitude:", longitude)
    if (latitude != None) and (longitude != None):
        # Initialize geolocator
        lat = dms_to_decimal(latitude)
        long = dms_to_decimal(longitude)
        geolocator = Nominatim(user_agent="exif_location_app")

        # Reverse geocoding
        location = geolocator.reverse((lat, long), language="en")

        print("Full address:", location.address)
        print("City:", location.raw.get("address", {}).get("city"))
        print("State:", location.raw.get("address", {}).get("state"))
        print("Country:", location.raw.get("address", {}).get("country"))
    else:
        print("Original location not found")
    return date_taken,latitude,longitude,location.address

data_geo=exif_meta(imgPath)

def ffprobe_metadata(image_path):
    cmd = [
        ffprobePath,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(image_path)
    ]
    
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    metadata = json.loads(result.stdout)

    info = {"File": Path(image_path).name}

    # Format info
    info["Format"] = metadata["format"].get("format_long_name")
    info["FileSize"] = metadata["format"].get("size")

    # Stream info (images are single-frame video streams)
    for stream in metadata.get("streams", []):
        if stream.get("codec_type") == "video":
            info["Resolution"] = f"{stream.get('width')}x{stream.get('height')}"
            info["PixelFormat"] = stream.get("pix_fmt")
            info["Codec"] = stream.get("codec_name")
            break

    return info

metadata = ffprobe_metadata(imgPath)

for k, v in metadata.items():
    print(f"{k:12}: {v}")

