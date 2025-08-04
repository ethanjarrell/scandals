import json

from gatheringDataPipeline.combineData import getNames

names = getNames()

print (json.dumps(names, indent=4))

with open("../gatheringDataPipeline/info.json") as f:
    info = json.load(f)

with open("../gatheringDataPipeline/info2.json") as f:
    info2 = json.load(f)

with open("../gatheringDataPipeline/info3.json", "w") as f:
    json.dump(info2[0], f, indent=4)