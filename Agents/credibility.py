import pandas as pd

df = pd.read_csv("relevant_fmcg_deals.csv")

source_scores = {
    "Reuters": 1.0,
    "Bloomberg": 1.0,
    "Financial Times": 1.0,
    "Wall Street Journal": 1.0,
    "CNBC": 0.9,
    "Yahoo Finance": 0.7,
    "Business Insider": 0.7,
    "MarketWatch": 0.7
}


def get_source_score(source):

    if source in source_scores:
        return source_scores[source]

    return 0.5


df["credibility_score"] = df["source"].apply(get_source_score)

print(df[["title", "source", "credibility_score"]].head())

df = df.sort_values(by="credibility_score", ascending=False)

df.to_csv("credible_fmcg_deals.csv", index=False)