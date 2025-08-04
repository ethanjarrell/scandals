import json

from gatheringDataPipeline.combineData import getNames

names = getNames()

with open("../gatheringDataPipeline/info.json", "r") as f:
    info = json.load(f)

for name in names:
    for i in info:
        if i["name"] == name:
            yearDict = {
                year: {
                    "ngram": {
                        "total": 0,
                        "average": 0,
                        "normalized": 0
                    },
                    "wikipedia": {
                        "total": 0,
                        "normalized": 0
                    },
                    "youtube": {
                        "total": 0,
                        "sentiment": 0,
                        "sentimentCount": 0,
                        "normalized": 0
                    },
                    "trends": {
                        "total": 0,
                        "normalized": 0
                    },
                }
                for year in range(1990, 2025)
            }
            for n in i.get("ngram", []):
                year = int(n["date"].split("-")[0])
                if year in yearDict:
                    yearDict[year]["ngram"]["total"] += 1
                    yearDict[year]["ngram"].setdefault("sum", 0)
                    yearDict[year]["ngram"]["sum"] += n["scaled_frequency"]

            for w in i.get("wikipedia", []):
                year = int(w["date"].split("-")[0])
                if year in yearDict:
                    yearDict[year]["wikipedia"]["total"] += w["scaled_views"]

            for y in i.get("youtube", []):
                year = int(y["date"].split("-")[0])
                if year in yearDict:
                    yearDict[year]["youtube"]["total"] += y["count"]
                    yearDict[year]["youtube"].setdefault("sentimentSum", 0)
                    yearDict[year]["youtube"].setdefault("sentimentCount", 0)
                    yearDict[year]["youtube"]["sentimentSum"] += y["sentiment"]
                    yearDict[year]["youtube"]["sentimentCount"] += 1

            for t in i.get("trends", []):
                year = int(t["date"].split("-")[0])
                if year in yearDict:
                    yearDict[year]["trends"]["total"] += t["value"]

            for year, data in yearDict.items():
                if data["ngram"]["total"] > 0:
                    data["ngram"]["average"] = round(data["ngram"]["sum"] / data["ngram"]["total"], 6)
                if data["youtube"].get("sentimentCount", 0) > 0:
                    data["youtube"]["sentiment"] = round(data["youtube"]["sentimentSum"] / data["youtube"]["sentimentCount"], 6)
            i["yearlyData"] = yearDict


with open("../gatheringDataPipeline/info2.json", "w") as f:
    json.dump(info, f, indent=4)