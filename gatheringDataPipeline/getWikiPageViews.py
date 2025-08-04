import requests
import pandas as pd
from urllib.parse import quote
import random
import time
from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData

names = getNames()

def get_wikipedia_pageviews(title, start='19900101', end='20250701', granularity='monthly'):
    base_url = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
    project = "en.wikipedia.org"
    access = "all-access"
    agent = "user"
    encoded_title = quote(title.replace(" ", "_"))

    url = f"{base_url}/{project}/{access}/{agent}/{encoded_title}/{granularity}/{start}/{end}"
    headers = {'User-Agent': 'affairs-research/1.0 (your@email.com)'}

    resp = requests.get(url, headers=headers)
    if resp.status_code != 200:
        raise Exception(f"Error fetching pageviews for {title}: {resp.status_code}")

    data = resp.json()['items']
    df = pd.DataFrame([{
        'date': item['timestamp'][:6] + '01',  # YYYYMMDD
        'views': item['views']
    } for item in data])

    df['date'] = pd.to_datetime(df['date'], format='%Y%m%d').dt.tz_localize('UTC')
    return df


for name in names:
    try:
        df = get_wikipedia_pageviews(name)
        print(df.head())

        df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%dT%H:%M:%S%z')
        df['date'] = df['date']
        df['scaled_views'] = df['views']
        df['scaled_views'] = df['scaled_views'].round(3)
        df = df[['date', 'scaled_views']]
        json_data = df.to_dict(orient='records')

        saveData(name, json_data, "wikipedia")

    except Exception as e:
        print(f"⚠️ Failed to fetch {name}: {e}")

    # Sleep to avoid 429s
    wait = random.uniform(10, 30)
    print(f"Sleeping {wait:.1f} seconds before next request...")
    time.sleep(wait)