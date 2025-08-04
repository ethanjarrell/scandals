import json

with open("info.json", "r") as f:
    info = json.load(f)

def saveData(name, data, key):
    for i in info:
        if i["name"] == name:
            i[key] = data
    with open("info2.json", "w") as f:
        json.dump(info, f, indent=4)
    print (f"Saved {key} data for {name}")