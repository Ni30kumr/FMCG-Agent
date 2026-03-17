import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load scraped dataset
df = pd.read_csv("fmcg_full_articles.csv")

# Use title + text for better similarity
df["combined"] = df["title"].fillna("") + " " + df["text"].fillna("")

print("Total articles before deduplication:", len(df))

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
embeddings = model.encode(df["combined"].tolist(), show_progress_bar=True)

# Compute similarity matrix
similarity_matrix = cosine_similarity(embeddings)

duplicates = set()

threshold = 0.85

for i in range(len(similarity_matrix)):
    for j in range(i + 1, len(similarity_matrix)):

        if similarity_matrix[i][j] > threshold:
            duplicates.add(j)

# Remove duplicates
df_dedup = df.drop(index=list(duplicates))

print("Articles after deduplication:", len(df_dedup))

df_dedup.to_csv("deduplicated_news.csv", index=False)