from googleapiclient.discovery import build
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime
import time
import random
from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData



def get_comments_for_query(query, max_results=100):
    results = {}  # { "2023-04": {"count": X, "sentiment": Y}, ... }
    seen_video_ids = set()

    # Search for videos related to the query
    search_response = youtube.search().list(
        q=query,
        part="id",
        type="video",
        maxResults=100
    ).execute()

    for item in search_response.get("items", []):
        if "videoId" not in item["id"]:
            continue
        video_id = item["id"]["videoId"]
        if video_id in seen_video_ids:
            continue
        seen_video_ids.add(video_id)

        try:
            comment_response = youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=50,
                textFormat="plainText"
            ).execute()

            analyzer = SentimentIntensityAnalyzer()

            def analyzeSentiment(text):
                score = analyzer.polarity_scores(text)
                return score['compound']  # Ranges from -1 (negative) to +1 (positive)

            for comment_item in comment_response.get("items", []):
                snippet = comment_item["snippet"]["topLevelComment"]["snippet"]
                dt = datetime.strptime(snippet["publishedAt"], "%Y-%m-%dT%H:%M:%SZ")
                month_year = dt.strftime("%Y-%m")
                text = snippet["textDisplay"]
                sentiment = analyzeSentiment(text)

                if month_year not in results:
                    results[month_year] = {"count": 1, "sentiment": sentiment}
                else:
                    prev = results[month_year]
                    new_count = prev["count"] + 1
                    # Online average update
                    new_sentiment = (prev["sentiment"] * prev["count"] + sentiment) / new_count
                    results[month_year]["count"] = new_count
                    results[month_year]["sentiment"] = new_sentiment

        except Exception as e:
            print(f"⚠️ Error fetching comments from video {video_id}: {e}")

    # Optionally convert to list of dicts sorted by date
    return [
        {"date": k , "count": v["count"], "sentiment": round(v["sentiment"], 4)}
        for k, v in sorted(results.items())
    ]


# Main loop
names = getNames()
for name in names:
    if name == "Mike Tyson":
        try:
            print(f"📺 Fetching YouTube comments for: {name}")
            data = get_comments_for_query(name)

            if data:
                saveData(name, data, "youtube")
            else:
                print(f"⚠️ No YouTube comments found for {name}")

        except Exception as e:
            print(f"❌ Error for {name}: {e}")

        # Add jitter
        wait = random.uniform(10, 20)
        print(f"⏳ Waiting {wait:.1f}s before next request...")
        time.sleep(wait)
