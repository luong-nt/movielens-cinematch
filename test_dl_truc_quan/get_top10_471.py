import os
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(ROOT_DIR, "app", "model")
LAKEHOUSE_DIR = os.path.join(ROOT_DIR, "data", "lakehouse")

USER_ID = 471

def read_delta_table(table_path, columns=None):
    parquet_files = [
        os.path.join(table_path, f)
        for f in os.listdir(table_path)
        if f.endswith(".parquet")
    ]
    return pd.read_parquet(parquet_files, columns=columns)

# 1. Doc vector userFactors va itemFactors tu mo hinh ALS
user_df = read_delta_table(os.path.join(MODEL_DIR, "userFactors")).drop_duplicates(subset=["id"])
item_df = read_delta_table(os.path.join(MODEL_DIR, "itemFactors")).drop_duplicates(subset=["id"])

u_row = user_df[user_df["id"] == USER_ID]
if u_row.empty:
    raise ValueError(f"Khong tim thay User ID {USER_ID} trong userFactors")

u_vec = np.array(u_row.iloc[0]["features"], dtype=np.float32)
item_matrix = np.vstack(item_df["features"].values).astype(np.float32)
scores = np.clip(item_matrix @ u_vec, 0.5, 5.0)

pred_df = pd.DataFrame({
    "movieId": item_df["id"].values,
    "pred_rating": scores
})

# 2. Loai bo cac phim User 471 da danh gia
ratings_path = os.path.join(LAKEHOUSE_DIR, "silver", "ratings_clean")
if not os.path.exists(ratings_path):
    ratings_path = os.path.join(LAKEHOUSE_DIR, "bronze", "ratings")

rdf = read_delta_table(ratings_path, columns=["userId", "movieId"])
seen_movies = set(rdf[rdf["userId"] == USER_ID]["movieId"].unique())

top10 = (
    pred_df[~pred_df["movieId"].isin(seen_movies)]
    .sort_values(by=["pred_rating", "movieId"], ascending=[False, True])
    .head(10)
    .reset_index(drop=True)
)

# 3. Ghep thong tin ten phim va the loai chuan tu bronze/movies
bronze_movies_path = os.path.join(LAKEHOUSE_DIR, "bronze", "movies")
silver_movies_path = os.path.join(LAKEHOUSE_DIR, "silver", "movies_clean")

if os.path.exists(bronze_movies_path):
    movies_df = read_delta_table(bronze_movies_path).drop_duplicates(subset=["movieId"])
else:
    movies_df = read_delta_table(silver_movies_path).drop_duplicates(subset=["movieId"])
    title_col = next((c for c in movies_df.columns if "title" in c.lower()), None)
    if title_col and title_col != "title":
        movies_df = movies_df.rename(columns={title_col: "title"})

top10 = top10.merge(movies_df, on="movieId", how="left")

# 4. Lay top 3 the tu khoa (tags) pho bien nhat cua tung phim
tags_path = os.path.join(LAKEHOUSE_DIR, "bronze", "tags")
top_tags_map = {}
if os.path.exists(tags_path):
    tdf = read_delta_table(tags_path, columns=["movieId", "tag"])
    tdf = tdf[tdf["movieId"].isin(top10["movieId"])].dropna(subset=["tag"])
    tdf["tag_clean"] = tdf["tag"].astype(str).str.strip()
    for mid, grp in tdf.groupby("movieId"):
        top_tags = grp["tag_clean"].value_counts().head(3).index.tolist()
        top_tags_map[mid] = ", ".join(top_tags)

print(f"\n=== TOP 10 PHIM GOI Y CHO USER ID = {USER_ID} ===")
print(f"{'Hang':<4} | {'Ten bo phim (title)':<48} | {'The loai (genres)':<28} | {'Diem du doan':<12} | {'Tags noi bat'}")
print("-" * 130)
for idx, row in top10.iterrows():
    title_str = str(row.get("title", f"Movie {row['movieId']}"))
    genres_raw = row.get("genres", "")
    if isinstance(genres_raw, str):
        genres_str = genres_raw.replace("|", " | ")
    elif isinstance(row.get("genres_array"), (list, np.ndarray)):
        genres_str = " | ".join(row["genres_array"])
    else:
        genres_str = "—"
    tags_str = top_tags_map.get(row["movieId"], "—")
    print(f"{idx+1:<4} | {title_str:<48} | {genres_str:<28} | {row['pred_rating']:<12.4f} | {tags_str}")