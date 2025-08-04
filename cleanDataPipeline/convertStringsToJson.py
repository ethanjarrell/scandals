import json
import os


def fix_ngram_json(path="../gatheringDataPipeline/info2.json"):
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} not found.")

    with open(path, "r") as f:
        info = json.load(f)

    modified = False

    for person in info:
        ngram_data = person.get("trends")
        if isinstance(ngram_data, str):
            try:
                parsed = json.loads(ngram_data)
                person["trends"] = parsed
                modified = True
                print(f"✅ Converted ngram for {person['name']}")
            except json.JSONDecodeError:
                print(f"⚠️ Could not parse ngram for {person['name']} — skipping")

    if modified:
        with open(path, "w") as f:
            json.dump(info, f, indent=2)
        print("✅ Saved updated info.json")
    else:
        print("ℹ️ No changes made — all ngram fields already parsed")

# Run the fix
if __name__ == "__main__":
    fix_ngram_json()
