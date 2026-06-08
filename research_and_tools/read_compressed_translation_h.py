import urllib.request
import os

url = "https://raw.githubusercontent.com/godotengine/godot/3.5/core/compressed_translation.h"
try:
    response = urllib.request.urlopen(url)
    content = response.read().decode('utf-8', errors='replace')
    print("Total characters (compressed_translation.h):", len(content))
    print("Number of lines:", len(content.splitlines()))
    with open("compressed_translation.h", "w", encoding="utf-8") as f:
        f.write(content)
except Exception as e:
    print("Failed to download compressed_translation.h:", e)
