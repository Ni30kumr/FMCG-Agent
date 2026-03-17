from openai import AzureOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)

def check_relevance(title, text):

    content = (title or "") + "\n\n" + (text or "")[:1200]

    prompt = f"""
You are an industry analyst.

Determine if the following article is about
M&A, acquisition, merger, or investment activity
in the FMCG (Fast Moving Consumer Goods) sector.

Return ONLY one word:

RELEVANT
NOT_RELEVANT

Article:
{content}
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You classify FMCG deal news."},
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    answer = response.choices[0].message.content.strip()

    if "RELEVANT" in answer.upper():
        return "RELEVANT"

    return "NOT_RELEVANT"


import pandas as pd
import time

df = pd.read_csv("deduplicated_news.csv")

relevance_labels = []

for i, row in df.iterrows():

    print("Checking:", row["title"])

    label = check_relevance(row["title"], row["text"])

    relevance_labels.append(label)

    time.sleep(0.5)

df["relevance"] = relevance_labels

df_relevant = df[df["relevance"] == "RELEVANT"]

print("Articles after relevance filtering:", len(df_relevant))

df_relevant.to_csv("relevant_fmcg_deals.csv", index=False)