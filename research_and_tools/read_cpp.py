import urllib.request
import os

url = "https://raw.githubusercontent.com/godotengine/godot/3.5/core/compressed_translation.cpp"
response = urllib.request.urlopen(url)
content = response.read().decode('utf-8')
print("Total characters:", len(content))
print("Number of lines:", len(content.splitlines()))

# Write it to a local file
with open("compressed_translation.cpp", "w", encoding="utf-8") as f:
    f.write(content)
