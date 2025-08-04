import json

def normalize_all(dicts, value_keys=('scaled_frequency', 'scaled_views')):
    all_values = []
    for d in dicts:
        for key in d:
            if isinstance(d[key], list):  # e.g., 'ngram' or 'wikipedia'
                for entry in d[key]:
                    for v_key in value_keys:
                        if v_key in entry:
                            all_values.append(entry[v_key])

    if not all_values:
        return dicts  # nothing to normalize

    global_min = min(all_values)
    global_max = max(all_values)

    # Avoid division by zero
    def scale_value(v):
        if global_max == global_min:
            return 50.0  # everything the same
        return 1.0 + (v - global_min) * 99.0 / (global_max - global_min)

    # 2. Apply normalization
    for d in dicts:
        for key in d:
            if isinstance(d[key], list):
                for entry in d[key]:
                    for v_key in value_keys:
                        if v_key in entry:
                            entry['normalizedValue'] = round(scale_value(entry[v_key]), 3)
    return dicts

with open("../gatheringDataPipeline/info2.json", "r") as f:
    data = json.load(f)
response = normalize_all(data)

with open("../gatheringDataPipeline/normalized.json", "w") as f:
    json.dump(response, f, indent=2)
