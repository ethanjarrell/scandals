import praw
from datetime import datetime
import time
import random

from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData



def get_reddit_mentions_official_api(keyword, total_limit=300):
    time_filters = ['all', 'year', 'month']
    results = []

    seen_ids = set()

    for tf in time_filters:
        for submission in reddit.subreddit('all').search(keyword, sort='top', time_filter=tf, limit=total_limit // len(time_filters)):
            if submission.id in seen_ids:
                continue
            seen_ids.add(submission.id)
            timestamp = datetime.utcfromtimestamp(submission.created_utc).isoformat() + 'Z'
            text = f"{submission.title}\n\n{submission.selftext}"[:1000]
            results.append({'date': timestamp, 'text': text})

    return results


names = getNames()
for name in names:
    try:
        print(f"Fetching Reddit comments for: {name}")
        data = get_reddit_mentions_official_api(name)
        if data:
            saveData(name, data, "reddit")
        else:
            print(f"⚠️ No Reddit mentions for {name}")
    except Exception as e:
        print(f"❌ Error for {name}: {e}")

    wait = random.uniform(10, 25)
    print(f"⏳ Waiting {wait:.1f}s before next request...")
    time.sleep(wait)
