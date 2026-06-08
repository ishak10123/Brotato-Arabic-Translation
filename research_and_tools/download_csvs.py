import urllib.request
import os

def download_file(url, dest):
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    print(f"Downloading {url} to {dest}...")
    try:
        with urllib.request.urlopen(req) as response:
            data = response.read()
            with open(dest, 'wb') as f:
                f.write(data)
            print("Download completed successfully!")
            return True
    except Exception as e:
        print("Failed to download:", e)
        return False

if __name__ == '__main__':
    os.makedirs("github_csvs", exist_ok=True)
    download_file(
        "https://raw.githubusercontent.com/BrotatoMods/Brotato-Translations/main/translations-v1.1.14.1.csv",
        "github_csvs/translations_main.csv"
    )
    download_file(
        "https://raw.githubusercontent.com/BrotatoMods/Brotato-Translations/main/translations-v1.1.13.2-dlc_1.csv",
        "github_csvs/translations_dlc.csv"
    )
