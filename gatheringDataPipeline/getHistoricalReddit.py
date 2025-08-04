import os
import requests
from time import sleep

def download_month(year, month, dest_dir="reddit_zst"):
    os.makedirs(dest_dir, exist_ok=True)
    yyyymm = f"{year}-{month:02d}"
    filename = f"RC_{year}-{month:02d}.zst"
    url = f"https://archive.org/download/pushshift-reddit-{yyyymm}/comments/{filename}"
    dest_path = os.path.join(dest_dir, filename)

    if os.path.exists(dest_path):
        print(f"✅ Already downloaded: {filename}")
        return

    print(f"⬇️ Downloading {filename}...")
    try:
        response = requests.get(url, stream=True)
        if response.status_code == 200:
            with open(dest_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"✅ Downloaded {filename}")
        else:
            print(f"❌ Failed to download {filename} (HTTP {response.status_code})")
    except Exception as e:
        print(f"❌ Exception during download: {e}")

# Example: download all months from Jan–Mar 2012
for year in range(2005, 2025):
    for month in range(1, 12):
        download_month(year, month)
        sleep(2)  # be polite to the server
