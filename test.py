import pandas as pd
from quality import score_copy

# load dataset (replace with your source)
df = pd.read_csv("sample_products.csv")

# assume columns: title, description, rank
df = df.dropna(subset=["title", "description", "rank"])

# mark top 10% as "good", bottom 10% as "bad"
df["quality_label"] = "mid"
df.loc[df["rank"] <= df["rank"].quantile(0.1), "quality_label"] = "good"
df.loc[df["rank"] >= df["rank"].quantile(0.9), "quality_label"] = "bad"

# score a sample
sample = df.sample(50, random_state=42)
results = []
for _, row in sample.iterrows():
    text = row["title"] + " " + row["description"]
    res = score_copy(text, enable_llm=False)
    results.append({
        "title": row["title"],
        "label": row["quality_label"],
        "score": res["combined_score"]
    })

res_df = pd.DataFrame(results)
print(res_df.groupby("label")["score"].mean())
