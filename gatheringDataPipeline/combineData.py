import json

with open("../athletes.json", "r") as f:
    athletes = json.load(f)
with open("../businessmen.json", "r") as f:
    businessmen = json.load(f)
with open("../celebrities.json", "r") as f:
    celebrities = json.load(f)
with open("../politics.json", "r") as f:
    politics = json.load(f)
with open("../religious.json", "r") as f:
    religious = json.load(f)


def getNames():
    names = []
    names.extend(politics)
    names.extend(celebrities)
    names.extend(businessmen)
    names.extend(religious)
    names.extend(athletes)
    return names
