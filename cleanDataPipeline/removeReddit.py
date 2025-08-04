import json
from pathlib import Path

for filename in ['info.json', 'info2.json']:
    path = Path('../gatheringDataPipeline') / filename
    with open(path, 'r') as f:
        data = json.load(f)
    for d in data:
        keys_to_remove = [k for k in d if k.startswith('reddit')]
        for k in keys_to_remove:
            del d[k]
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Updated {path}")