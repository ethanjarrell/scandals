from pytrends.request import TrendReq
import pandas as pd
import json
import random
import time


from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData

names = getNames()

def get_google_trends_data(keyword, geo='US', timeframe='all'):

    pytrends = TrendReq(hl='en-US', tz=360, retries=5, backoff_factor=0.4)


    # Build the payload
    pytrends.build_payload([keyword], geo=geo, timeframe=timeframe)

    # Get interest over time
    df = pytrends.interest_over_time()

    # Drop 'isPartial' column if it exists
    if 'isPartial' in df.columns:
        df = df.drop(columns=['isPartial'])

    return df


# Example usage
if __name__ == "__main__":

    for name in names:
        try:
            print(f"Fetching trends for: {name}")
            df = get_google_trends_data(name, geo='US', timeframe='all')

            if df.empty:
                print(f"⚠️ No data for {name}, skipping.")
                continue

            df = df.reset_index()
            df.columns = ['date', 'value']

            # Convert Timestamp to ISO format for JSON compatibility
            df['date'] = df['date'].dt.strftime('%Y-%m-%dT%H:%M:%SZ')

            json_data = df.to_dict(orient='records')
            if json_data:
                saveData(name, json_data, 'trends')
        except Exception as e:
            print(f"❌ Error fetching {name}: {e}")

        # ✅ Add jitter to avoid being rate-limited
        wait_time = random.uniform(20, 45)
        print(f"⏳ Waiting {wait_time:.1f}s before next request...")
        time.sleep(wait_time)



