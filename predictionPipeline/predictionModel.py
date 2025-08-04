import json
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import joblib

# 1) Load your data
file_path = '../gatheringDataPipeline/info2.json'  # adjust if needed
with open(file_path, 'r') as f:
    scandals = json.load(f)

# 2) Assemble one row per scandal
rows = []
for entry in scandals:
    info = entry.get('additional_info', [])
    yearly = entry.get('yearlyData', {})
    if not info or not yearly:
        continue

    # Scandal start
    start_year = min(
        int(ev['year'].replace("mid-", "").rstrip("s"))
        for ev in info
    )
    # Baseline sentiment = mean sentiment before start_year
    pre_years = [y for y in yearly if int(y) < start_year]
    baseline = np.mean([yearly[y]['youtube']['sentiment'] for y in pre_years]) if pre_years else 0.0

    # Gather all post-start sentiments
    sent = {int(y): yearly[y]['youtube']['sentiment']
            for y in yearly}
    post_years = sorted(y for y in sent if y >= start_year)
    if not post_years:
        continue
    # Peak drop = baseline minus minimum sentiment
    min_sent = min(sent[y] for y in post_years)
    peak_drop = baseline - min_sent

    # Recovery year = first year where sentiment >= baseline
    recovery = next((y for y in post_years if sent[y] >= baseline), np.nan)
    T = (recovery - start_year) if not np.isnan(recovery) else np.nan

    # Peak interest = max of normalized metrics after start
    ints = []
    for y in post_years:
        m = yearly[str(y)]
        ngram_val = m['ngram'].get('normalizedTotal', m['ngram']['normalized'])
        ints += [
            ngram_val,
            m['wikipedia']['normalized'],
            m['youtube']['normalized'],
            m['trends']['normalized']
        ]
    peak_interest = max(ints) if ints else 0.0

    # Flags from additional_info
    rows.append({
        'Name': entry.get('name'),
        'T': T,
        'PeakDrop': peak_drop,
        'PeakInterest': peak_interest,
        'Illegal': int(any(ev['involved_illegal_activity'] for ev in info)),
        'Prison': int(any(ev['served_prison_time']      for ev in info)),
        'LostJob':int(any(ev['lost_job']                for ev in info)),
        'Apology': int(any(ev.get('public_apology', False) for ev in info)),
        'Comeback':int(any(ev['attempted_comeback']     for ev in info)),
        'ManyAffected':int(any(ev['people_affected']=='many'      for ev in info)),
        'HighAwareness':int(any(ev['public_awareness']=='high'    for ev in info))
    })

# 3) Build DataFrame
df = pd.DataFrame(rows).dropna(subset=['T'])
print(df.head())

# 4) Fit a simple linear model
feature_cols = ['PeakDrop','PeakInterest','Illegal','Prison',
                'LostJob','Apology','Comeback','ManyAffected','HighAwareness']
X = df[feature_cols].astype(float)
y = df['T'].astype(float)

model = LinearRegression().fit(X, y)
joblib.dump(model, 'scandal_recovery_model.joblib')

print("\nIntercept:", model.intercept_)
print("Coefficients:")
for feat, coef in zip(feature_cols, model.coef_):
    print(f"  {feat:12s} → {coef:.3f}")
