import urllib.request
import json

url = "https://api.github.com/repos/BrotatoMods/Brotato-Translations/contents/"
req = urllib.request.Request(
    url,
    headers={'User-Agent': 'Mozilla/5.0'}
)
try:
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode('utf-8'))
        for item in data:
            print(f"{item['name']} (type: {item['type']}, download_url: {item['download_url']})")
except Exception as e:
    print("Failed to fetch repository contents:", e)
