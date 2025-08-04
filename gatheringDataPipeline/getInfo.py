import openai
import time
import json
import os
from openai import OpenAI
from typing import List, Dict
from gatheringDataPipeline.combineData import getNames
from gatheringDataPipeline.saveData import saveData

names = getNames()

with open("info.json", "r") as f:
    data = json.load(f)


# Prompt template to request JSON
def build_prompt(name: str, scandal: str) -> str:
    return f"""
You are a researcher studying the timeline of public scandals.

Your task is to extract the key events from the scandal below and return them as a JSON array. Each object must contain:

- "year": the 4-digit year the event occurred
- "label": a short, specific description of the key event that year

Only include years where a meaningful event happened. Do not include filler or speculation.

⚠️ Return ONLY valid JSON — no preamble, no explanation.

Format:
[
  {{ "year": "1991", "label": "caught cheating" }},
  {{ "year": "1992", "label": "resigned from congress" }},
  {{ "year": "1994", "label": "ran for second term" }}
]

Now extract a timeline from this scandal:

Person: {name}
Scandal: {scandal}
"""

# Function to get GPT response and parse as JSON
def get_scandal_info(name: str, scandal: str) -> Dict:
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": build_prompt(name, scandal)}],
            temperature=0.5
        )
        content = response.choices[0].message.content.strip()
        data = json.loads(content)
        print(f"✅ {name}")
        return data
    except Exception as e:
        print(f"❌ Error for {name}: {e}")
        return {"name": name, "error": str(e)}

# Loop through names and collect results
for name in names:
    scandal = ""
    for d in data:
        if d["name"] == name:
            scandal = d["scandal"]
    info = get_scandal_info(name, scandal)
    saveData(name, info, "events")



    time.sleep(1.5)  # Avoid hitting rate limits

print("Done! All results saved to scandal_results.json")
