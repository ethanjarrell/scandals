import json
import matplotlib.pyplot as plt
import pandas as pd

# Load the data
with open('../gatheringDataPipeline/info2.json', 'r') as f:
    data = json.load(f)

for entry in data:

    yearly = entry['yearlyData']
    name = entry['name'].replace(" ", "").lower()
    with open(f"{name}_yearlyData", 'w') as f:
        json.dump(yearly, f)

    # Prepare the x-axis
    years = sorted(int(y) for y in yearly.keys())

    # Extract normalized series
    ngram = [yearly[str(y)]['ngram']['normalized'] for y in years]
    wikipedia = [yearly[str(y)]['wikipedia']['normalized'] for y in years]
    trends = [yearly[str(y)]['trends']['normalized'] for y in years]
    youtube_views = [yearly[str(y)]['youtube']['normalized'] for y in years]

    # Determine the maximum height of the normalized series
    max_norm = max(
        max(ngram, default=0),
        max(wikipedia, default=0),
        max(trends, default=0),
        max(youtube_views, default=0)
    )

    # Extract raw sentiment and compute a scaling factor
    sentiment = [yearly[str(y)]['youtube']['sentiment'] for y in years]
    max_sent_abs = max(abs(s) for s in sentiment) if sentiment else 1
    scale_factor = max_norm / max_sent_abs if max_sent_abs else 1
    scaled_sentiment = [s * scale_factor for s in sentiment]

    # Create a pandas Series for sentiment
    sent_series = pd.Series(scaled_sentiment, index=years)

    # Compute a 3-year centered rolling average for smoothing
    smoothed_sent = sent_series.rolling(window=3, center=True, min_periods=1).mean()

    # Plot everything on a single axis
    plt.figure(figsize=(10, 5))
    plt.plot(years, ngram, label='Ngram')
    plt.plot(years, wikipedia, label='Wikipedia')
    plt.plot(years, trends, label='Trends')
    plt.plot(years, youtube_views, label='YouTube Views')
    plt.plot(years, smoothed_sent, label='Sentiment (scaled)', linestyle='--')

    # Draw zero baseline
    plt.axhline(0, linewidth=1)

    # Labels and legend
    plt.xlabel('Year')
    plt.ylabel('Value (0 at center; sentiment scaled to match)')
    plt.title(f"{entry['name']} Scandal – Yearly Trends with Scaled Sentiment")
    plt.legend(loc='upper left')

    plt.tight_layout()
    plt.show()
