import urllib.request
import os

url = "https://raw.githubusercontent.com/antirez/smaz/master/smaz.c"
response = urllib.request.urlopen(url)
content = response.read().decode('utf-8', errors='replace')
print("Total characters:", len(content))
print("Number of lines:", len(content.splitlines()))

# Write it to a local file
with open("smaz.c", "w", encoding="utf-8") as f:
    f.write(content)
