import json

from gatheringDataPipeline.combineData import getNames


def normalize_yearly_data_by_type(people_data):
    # Step 1: Track max values for each metric type
    max_values = {
        "ngramAverage": 0.0,
        "ngramTotal": 0,
        "wikipediaTotal": 0,
        "youtubeTotal": 0,
        "youtubeSentimentCount": 0,
        "youtubeSentimentAbs": 0.0,  # use absolute value to capture magnitude
        "trendsTotal": 0,
    }

    # Step 2: Find global max values across all people and years
    for person in people_data:
        for year_data in person.get("yearlyData", {}).values():
            ngram = year_data["ngram"]
            max_values["ngramAverage"] = max(max_values["ngramAverage"], ngram.get("average", 0.0))
            max_values["ngramTotal"] = max(max_values["ngramTotal"], ngram.get("total", 0))

            wikipedia = year_data["wikipedia"]
            max_values["wikipediaTotal"] = max(max_values["wikipediaTotal"], wikipedia.get("total", 0))

            youtube = year_data["youtube"]
            max_values["youtubeTotal"] = max(max_values["youtubeTotal"], youtube.get("total", 0))
            max_values["youtubeSentimentCount"] = max(max_values["youtubeSentimentCount"], youtube.get("sentimentCount", 0))
            max_values["youtubeSentimentAbs"] = max(max_values["youtubeSentimentAbs"], abs(youtube.get("sentiment", 0.0)))

            trends = year_data["trends"]
            max_values["trendsTotal"] = max(max_values["trendsTotal"], trends.get("total", 0))

    # Step 3: Normalize each value and store in separate keys
    for person in people_data:
        for year_data in person.get("yearlyData", {}).values():
            ngram = year_data["ngram"]
            if max_values["ngramAverage"] > 0:
                ngram["normalizedAverage"] = round(100.0 * ngram.get("average", 0.0) / max_values["ngramAverage"], 2)
            else:
                ngram["normalizedAverage"] = 0.0

            if max_values["ngramTotal"] > 0:
                ngram["normalizedTotal"] = round(100.0 * ngram.get("total", 0) / max_values["ngramTotal"], 2)
            else:
                ngram["normalizedTotal"] = 0.0

            wikipedia = year_data["wikipedia"]
            if max_values["wikipediaTotal"] > 0:
                wikipedia["normalized"] = round(100.0 * wikipedia.get("total", 0) / max_values["wikipediaTotal"], 2)
            else:
                wikipedia["normalized"] = 0.0

            youtube = year_data["youtube"]
            if max_values["youtubeTotal"] > 0:
                youtube["normalized"] = round(100.0 * youtube.get("total", 0) / max_values["youtubeTotal"], 2)
            else:
                youtube["normalized"] = 0.0

            if max_values["youtubeSentimentCount"] > 0:
                youtube["normalizedSentimentCount"] = round(
                    100.0 * youtube.get("sentimentCount", 0) / max_values["youtubeSentimentCount"], 2)
            else:
                youtube["normalizedSentimentCount"] = 0.0

            # Normalize sentiment to 0–100 (from -1 to 1) by rescaling: sentiment = ((val + 1) / 2) * 100
            sentiment = youtube.get("sentiment", 0.0)
            youtube["normalizedSentiment"] = round(((sentiment + 1.0) / 2.0) * 100.0, 2)

            trends = year_data["trends"]
            if max_values["trendsTotal"] > 0:
                trends["normalized"] = round(100.0 * trends.get("total", 0) / max_values["trendsTotal"], 2)
            else:
                trends["normalized"] = 0.0

    return people_data



with open("../gatheringDataPipeline/info.json", "r") as f:
    data = json.load(f)

result = normalize_yearly_data_by_type(data)

with open("../gatheringDataPipeline/info2.json", "w") as f:
    json.dump(result, f, indent=4)
