import requests
import pandas as pd
import urllib.parse
import random
import time
from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData

names = getNames()

def get_ngram_data(query, corpus=26, year_start=1990, year_end=2019, smoothing=3):

    encoded_query = urllib.parse.quote(query)
    url = f"https://books.google.com/ngrams/json?content={encoded_query}&year_start={year_start}&year_end={year_end}&corpus={corpus}&smoothing={smoothing}"

    resp = requests.get(url)
    if resp.status_code != 200:
        raise Exception(f"Error fetching data: {resp.status_code}")

    data = resp.json()
    if not data:
        print(f"No results for '{query}'")
        return pd.DataFrame()


    timeseries = data[0]['timeseries']
    years = list(range(year_start, year_end + 1))
    return pd.DataFrame({'year': years, 'frequency': timeseries})


for name in names:
    try:
        df = get_ngram_data(name)
        print(df.head())

        df['date'] = pd.to_datetime(df['year'], format='%Y')
        df['date'] = df['date'].dt.tz_localize('UTC')
        df['scaled_frequency'] = df['frequency'] * 1e9
        df['scaled_frequency'] = df['scaled_frequency'].round(3)
        df = df[['date', 'scaled_frequency']]
        json_data = df.to_json(orient='records', date_format='iso')
        saveData(name, json_data, "ngram")

    except Exception as e:
        print(f"⚠️ Failed to fetch {name}: {e}")

    # Sleep to avoid 429s
    wait = random.uniform(10, 30)
    print(f"Sleeping {wait:.1f} seconds before next request...")
    time.sleep(wait)
