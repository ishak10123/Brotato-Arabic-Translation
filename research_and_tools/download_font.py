import urllib.request
import os

def download_font():
    url = "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSansArabic/NotoSansArabic-Medium.ttf"
    dest = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\fonts\raw\NotoSansArabic-Medium.ttf"
    
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    
    print(f"Downloading Arabic font from {url}...")
    try:
        urllib.request.urlretrieve(url, dest)
        print(f"[SUCCESS] Downloaded to {dest} (Size: {os.path.getsize(dest)} bytes)")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to download font: {e}")
        return False

if __name__ == '__main__':
    download_font()
