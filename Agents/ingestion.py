import requests
import pandas as pd
import trafilatura
import re
import time
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("NEWSAPI_KEY")

url = "https://newsapi.org/v2/everything"

params = {
    "q": "(FMCG OR 'consumer goods') AND (acquisition OR merger OR investment OR deal)",
    "language": "en",
    "sortBy": "publishedAt",
    "pageSize": 20,
    "apiKey": API_KEY
}

response = requests.get(url, params=params)
articles = response.json()["articles"]

data = []

def get_full_article(url):
    try:
        downloaded = trafilatura.fetch_url(url)

        if downloaded:
            text = trafilatura.extract(downloaded)

            if text:
                text = re.sub(r"\s+", " ", text)
                return text

    except Exception as e:
        print("Scraping failed:", url)

    return None


for article in articles:

    print("Scraping:", article["url"])

    full_text = get_full_article(article["url"])

    data.append({
        "title": article["title"],
        "source": article["source"]["name"],
        "date": article["publishedAt"],
        "text": full_text,
        "url": article["url"]
    })

    time.sleep(1)  # avoid blocking

df = pd.DataFrame(data)

print(df.head())

df.to_csv("fmcg_full_articles.csv", index=False)