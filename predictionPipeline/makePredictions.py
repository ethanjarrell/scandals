import joblib
import json
import pandas as pd
import numpy as np

with open('../gatheringDataPipeline/info2.json', 'r') as f:
    scandals = json.load(f)

def extract_features_for_prediction(entry):
    info = entry.get('additional_info', [])
    yearly = entry.get('yearlyData', {})
    if not info or not yearly:
        return None

    # Start year of scandal
    start_year = min(
        int(ev['year'].replace("mid-", "").rstrip("s"))
        for ev in info
    )

    # Baseline sentiment from pre-scandal years
    pre_years = [y for y in yearly if int(y) < start_year]
    baseline = np.mean([
        yearly[y]['youtube']['sentiment'] for y in pre_years
        if 'youtube' in yearly[y] and 'sentiment' in yearly[y]['youtube']
    ]) if pre_years else 0.0

    # Post-scandal years (even if only 2025 so far)
    sent = {int(y): yearly[y]['youtube']['sentiment']
            for y in yearly if 'youtube' in yearly[y] and 'sentiment' in yearly[y]['youtube']}
    post_years = sorted(y for y in sent if y >= start_year)

    # If no post data, still return zero drop/interest
    if not post_years:
        peak_drop = 0.0
        peak_interest = 0.0
    else:
        min_sent = min(sent[y] for y in post_years)
        peak_drop = baseline - min_sent

        # Use all available post-year normalized interest values
        ints = []
        for y in post_years:
            m = yearly[str(y)]
            ngram_val = m['ngram'].get('normalizedTotal', m['ngram'].get('normalized', 0))
            ints += [
                ngram_val,
                m['wikipedia'].get('normalized', 0),
                m['youtube'].get('normalized', 0),
                m['trends'].get('normalized', 0)
            ]
        peak_interest = max(ints) if ints else 0.0

    return {
        'PeakDrop': peak_drop,
        'PeakInterest': peak_interest,
        'Illegal': int(any(ev['involved_illegal_activity'] for ev in info)),
        'Prison': int(any(ev['served_prison_time'] for ev in info)),
        'LostJob': int(any(ev['lost_job'] for ev in info)),
        'Apology': int(any(ev.get('public_apology', False) for ev in info)),
        'Comeback': int(any(ev['attempted_comeback'] for ev in info)),
        'ManyAffected': int(any(ev['people_affected'] == 'many' for ev in info)),
        'HighAwareness': int(any(ev['public_awareness'] == 'high' for ev in info))
    }


andy_data = [a for a in scandals if a['name'] == 'Andy Byron'][0]
new_scandal = extract_features_for_prediction(andy_data)
print(andy_data)

def predict_scandal_recovery(scandal_dict, model_path='scandal_recovery_model.joblib'):
    features = ['PeakDrop','PeakInterest','Illegal','Prison',
                'LostJob','Apology','Comeback','ManyAffected','HighAwareness']
    model = joblib.load(model_path)
    X_new = pd.DataFrame([scandal_dict])[features]
    return model.predict(X_new)[0]

# Load the saved model
model = joblib.load('scandal_recovery_model.joblib')

# Prepare DataFrame with the same feature order
features = ['PeakDrop','PeakInterest','Illegal','Prison',
            'LostJob','Apology','Comeback','ManyAffected','HighAwareness']
print (f"New scandal data: {new_scandal}")
X_new = pd.DataFrame([new_scandal])[features]

# Predict time to sentiment recovery
predicted_T = model.predict(X_new)[0]
print(f"Predicted recovery time: {predicted_T:.2f} years")


predicted_drop = drop_model.predict(X_new)[0]
print(f"Predicted peak sentiment drop: {predicted_drop:.3f}")

print(predict_scandal_recovery(new_scandal))
