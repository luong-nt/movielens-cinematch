import os
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import streamlit as st


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parent
ASSETS_DIR = PROJECT_DIR / "assets"
IMAGE_DIR = PROJECT_DIR / "img"

MODEL_INFO_PATH = ASSETS_DIR / "model_info.json"
RECS_PATH = ASSETS_DIR / "serving_recs.json"
MOVIES_PATH = ASSETS_DIR / "movie_metadata.json"
HISTORY_PATH = ASSETS_DIR / "user_history.json"
ALS_FACTORS_PATH = ASSETS_DIR / "als_factors.npz"

PLACEHOLDER_PATH = IMAGE_DIR / "placeholder.jpg"

TMDB_DETAIL_URL = "https://api.themoviedb.org/3/movie/"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

st.set_page_config(
    page_title="CineMatch",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)


def get_tmdb_api_key() -> str:
    env_key = os.environ.get("TMDB_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        return str(st.secrets.get("TMDB_API_KEY", "")).strip()
    except Exception:
        return ""


TMDB_API_KEY = get_tmdb_api_key()


# ============================================================
# 2. CUSTOM CSS
# ============================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background-color: #10121b;
        color: #f2f2f5;
    }

    [data-testid="stHeader"] {
        background-color: transparent;
    }

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 0;
    }

    .main-subtitle {
        color: #cbd5e1;
        font-size: 15px;
        margin-top: 5px;
        margin-bottom: 22px;
    }

    .section-title {
        font-size: 24px;
        font-weight: 700;
        color: #ffffff;
        margin-top: 12px;
        margin-bottom: 15px;
    }

    /* Chữ nhãn của các ô nhập liệu, radio, multiselect */
    label[data-testid="stWidgetLabel"],
    label[data-testid="stWidgetLabel"] p,
    label[data-testid="stWidgetLabel"] span {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }

    /* Chữ các lựa chọn trong thanh chọn mức sao (st.radio) */
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] label p,
    div[data-testid="stRadio"] div[data-testid="stMarkdownContainer"] p {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }

    /* Chữ caption & thông báo phụ */
    div[data-testid="stCaptionContainer"],
    div[data-testid="stCaptionContainer"] p,
    .notice {
        color: #cbd5e1 !important;
        font-size: 13px;
        padding: 6px 0 12px 0;
    }

    /* Chữ các tab điều hướng trên cùng */
    div[data-testid="stTabs"] button {
        font-weight: 600 !important;
        color: #cbd5e1 !important;
    }

    div[data-testid="stTabs"] button:hover {
        color: #ffffff !important;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #d8b4fe !important;
    }

    /* Ép nền tối cho CẢ vỏ ngoài lẫn ruột bên trong (base-input) của mọi ô nhập */
    div[data-baseweb="input"],
    div[data-baseweb="base-input"],
    div[data-baseweb="select"] > div {
        background-color: #1b1e2b !important;
        border-color: #3b4058 !important;
        color: #ffffff !important;
    }

    /* Chữ gõ vào ô nhập liệu & con trỏ nháy */
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"] input,
    div[data-baseweb="select"] input {
        background-color: transparent !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        caret-color: #ffffff !important;
    }

    /* Chữ placeholder ("Choose an option", "Nhập tên phim...") & gợi ý "Press Enter to apply" */
    div[data-baseweb="input"] input::placeholder,
    div[data-baseweb="base-input"] input::placeholder,
    div[data-baseweb="select"] input::placeholder,
    div[data-baseweb="select"] div[aria-hidden="true"] {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
        opacity: 1 !important;
    }

    div[data-testid="InputInstructions"] {
        color: #94a3b8 !important;
    }

    /* Dropdown danh sách thể loại khi bấm mở multiselect */
    ul[data-baseweb="menu"],
    div[data-baseweb="popover"] > div {
        background-color: #1b1e2b !important;
        border: 1px solid #3b4058 !important;
    }

    ul[data-baseweb="menu"] li {
        color: #f8fafc !important;
    }

    ul[data-baseweb="menu"] li:hover {
        background-color: #2c3146 !important;
    }

    /* Nút +/- của ô nhập số và nút Download CSV */
    button[data-testid="stNumberInputStepDown"],
    button[data-testid="stNumberInputStepUp"],
    div[data-testid="stDownloadButton"] button {
        background-color: #25293a !important;
        color: #ffffff !important;
        border: 1px solid #3b4058 !important;
    }

    button[data-testid="stNumberInputStepDown"] svg,
    button[data-testid="stNumberInputStepUp"] svg {
        fill: #ffffff !important;
    }

    [data-testid="stMetric"] {
        background-color: #1b1e2b;
        border: 1px solid #303447;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #cbd5e1 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }

    .movie-title {
        font-size: 15px;
        font-weight: 700;
        color: #ffffff;
        min-height: 42px;
        margin-top: 8px;
    }

    .movie-meta {
        font-size: 12px;
        color: #cbd5e1;
        min-height: 35px;
    }

    .movie-rating {
        font-size: 13px;
        color: #f4c95d;
        margin-top: 5px;
    }

    div[data-testid="stImage"] img {
        border-radius: 9px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. LOAD DATA
# ============================================================

@st.cache_data
def load_json(path_string):
    with open(path_string, "r", encoding="utf-8") as file:
        return json.load(file)


@st.cache_resource(show_spinner=False)
def load_als_factors():
    if not ALS_FACTORS_PATH.exists():
        return None
    raw = np.load(str(ALS_FACTORS_PATH))
    user_ids = raw["user_ids"]
    return {
        "user_index": {int(uid): idx for idx, uid in enumerate(user_ids)},
        "user_factors": raw["user_factors"],
        "item_ids": raw["item_ids"],
        "item_factors": raw["item_factors"],
    }


@st.cache_data
def load_assets():
    required_files = [
        MODEL_INFO_PATH,
        RECS_PATH,
        MOVIES_PATH,
        HISTORY_PATH
    ]

    missing_files = [
        str(path)
        for path in required_files
        if not path.exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Không tìm thấy các file dữ liệu:\n"
            + "\n".join(missing_files)
        )

    model_info = load_json(str(MODEL_INFO_PATH))
    recommendations = load_json(str(RECS_PATH))
    movies = load_json(str(MOVIES_PATH))
    history = load_json(str(HISTORY_PATH))

    return model_info, recommendations, movies, history


try:
    model_info, all_recs, movie_metadata, user_history = load_assets()
    als_factors = load_als_factors()
except Exception as error:
    st.error(f"Không thể tải dữ liệu: {error}")
    st.stop()


# ============================================================
# 4. TMDB POSTER (SAFE FALLBACK + V3/V4 KEY SUPPORT)
# ============================================================

def parse_clean_int(value, default=0):
    if value is None:
        return default
    try:
        if pd.isna(value):
            return default
        return int(float(value))
    except (ValueError, TypeError):
        return default


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_poster(tmdb_id_clean: int, api_key: str):
    if not api_key or tmdb_id_clean <= 0:
        return None

    try:
        if len(api_key) > 45:
            headers = {"Authorization": f"Bearer {api_key}", "accept": "application/json"}
            params = {}
        else:
            headers = {"accept": "application/json"}
            params = {"api_key": api_key}

        response = requests.get(
            f"{TMDB_DETAIL_URL}{tmdb_id_clean}",
            headers=headers,
            params=params,
            timeout=4
        )

        if response.status_code != 200:
            return None

        poster_path = response.json().get("poster_path")
        if poster_path:
            return f"{TMDB_IMAGE_BASE}{poster_path}"

    except Exception:
        return None

    return None


def render_image_full_width(image_source):
    try:
        st.image(image_source, use_container_width=True)
    except TypeError:
        st.image(image_source, use_column_width=True)


def show_poster(tmdb_id):
    tmdb_id_clean = parse_clean_int(tmdb_id, default=0)
    poster_url = fetch_poster(tmdb_id_clean, TMDB_API_KEY)

    if poster_url:
        render_image_full_width(poster_url)
    elif PLACEHOLDER_PATH.exists():
        render_image_full_width(str(PLACEHOLDER_PATH))
    else:
        st.markdown(
            """
            <div style="
                height: 240px;
                background: #242737;
                border: 1px solid #303447;
                border-radius: 9px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #a7a9b8;
                font-size: 13px;
                margin-bottom: 8px;
            ">
                No Poster
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def get_genres(value):
    if isinstance(value, list):
        return [
            str(item)
            for item in value
            if item and item != "(no genres listed)"
        ]

    if isinstance(value, str):
        return [
            item
            for item in value.split("|")
            if item and item != "(no genres listed)"
        ]

    return []


def format_rating(value):
    try:
        if value is None or pd.isna(value):
            return "N/A"
        return f"{float(value):.2f} / 5"
    except (TypeError, ValueError):
        return "N/A"


def get_movie_metadata(movie_id):
    if movie_id is None:
        return {}
    return movie_metadata.get(str(parse_clean_int(movie_id, 0)), {})


def enrich_movie_item(raw_item: dict) -> dict:
    item = dict(raw_item)
    mid = parse_clean_int(item.get("movieId"), 0)
    meta = get_movie_metadata(mid)

    item["movieId"] = mid
    item["title_clean"] = (
        item.get("title_clean")
        or item.get("title")
        or meta.get("title_clean")
        or meta.get("title")
        or f"Movie #{mid}"
    )
    item["release_year"] = (
        item.get("release_year")
        or item.get("year")
        or meta.get("release_year")
        or meta.get("year")
    )
    if not item.get("genres"):
        item["genres"] = meta.get("genres", "")
    if item.get("avg_rating") is None:
        item["avg_rating"] = meta.get("avg_rating")
    if not item.get("tmdbId"):
        item["tmdbId"] = meta.get("tmdbId", 0)

    return item


def show_movie_card(movie, show_prediction=False):
    movie = enrich_movie_item(movie)
    title = movie.get("title_clean") or "Unknown title"
    year = movie.get("release_year")
    genres = get_genres(movie.get("genres"))

    avg_rating = movie.get("avg_rating")
    pred_rating = movie.get("pred_rating")
    tmdb_id = movie.get("tmdbId")

    show_poster(tmdb_id)

    st.markdown(
        f'<div class="movie-title">{title}</div>',
        unsafe_allow_html=True
    )

    year_clean = parse_clean_int(year, 0)
    year_text = str(year_clean) if year_clean > 0 else "N/A"
    genre_text = ", ".join(genres) if genres else "Unknown"

    st.markdown(
        f'<div class="movie-meta">{year_text} · {genre_text}</div>',
        unsafe_allow_html=True
    )

    if show_prediction and pred_rating is not None:
        st.markdown(
            f'<div class="movie-rating">ALS prediction: '
            f'<b>{float(pred_rating):.2f} / 5</b></div>',
            unsafe_allow_html=True
        )

    if avg_rating is not None:
        st.caption(
            f"Average rating: {format_rating(avg_rating)}"
        )


def sort_user_ids(user_ids):
    return sorted(
        user_ids,
        key=lambda value: (
            0, int(value)
        ) if str(value).isdigit() else (
            1, str(value)
        )
    )


def map_star_bucket(rating_val):
    if pd.isna(rating_val):
        return 0
    r = float(rating_val)
    if r <= 1.0:
        return 1
    elif r <= 2.0:
        return 2
    elif r <= 3.0:
        return 3
    elif r <= 4.0:
        return 4
    return 5


@st.cache_data(show_spinner="Đang tìm lịch sử đánh giá từ dữ liệu cục bộ...")
def search_local_disk_history(user_id: int) -> list:
    parquet_files = [
        p for p in glob.glob(str(ROOT_DIR / "**" / "*.parquet"), recursive=True)
        if "movie" not in os.path.basename(p).lower()
    ]
    if parquet_files:
        matched = []
        for p in parquet_files:
            try:
                df_part = pd.read_parquet(p, filters=[("userId", "==", int(user_id))])
                if not df_part.empty and "rating" in df_part.columns:
                    matched.append(df_part)
            except Exception:
                try:
                    df_part = pd.read_parquet(p)
                    if "userId" in df_part.columns and "rating" in df_part.columns:
                        sub = df_part[df_part["userId"] == int(user_id)]
                        if not sub.empty:
                            matched.append(sub)
                except Exception:
                    continue
        if matched:
            df_u = pd.concat(matched, ignore_index=True)
            return [
                {
                    "movieId": int(r["movieId"]),
                    "rating": float(r["rating"]),
                    "timestamp": int(r["timestamp"]) if "timestamp" in r and pd.notna(r["timestamp"]) else None,
                }
                for _, r in df_u.iterrows()
            ]

    csv_files = glob.glob(str(ROOT_DIR / "**" / "ratings.csv"), recursive=True)
    if csv_files:
        matched_chunks = []
        for chunk in pd.read_csv(csv_files[0], chunksize=500_000):
            if "userId" in chunk.columns and "rating" in chunk.columns:
                sub = chunk[chunk["userId"] == int(user_id)]
                if not sub.empty:
                    matched_chunks.append(sub)
        if matched_chunks:
            df_u = pd.concat(matched_chunks, ignore_index=True)
            return [
                {
                    "movieId": int(r["movieId"]),
                    "rating": float(r["rating"]),
                    "timestamp": int(r["timestamp"]) if "timestamp" in r and pd.notna(r["timestamp"]) else None,
                }
                for _, r in df_u.iterrows()
            ]

    return []


def get_full_user_history(user_id: int) -> list:
    """Lấy lịch sử đánh giá từ user_history.json hoặc quét toàn bộ Parquet/CSV cục bộ."""
    uid_str = str(user_id)
    if uid_str in user_history and user_history[uid_str]:
        return [enrich_movie_item(row) for row in user_history[uid_str]]

    disk_rows = search_local_disk_history(int(user_id))
    if disk_rows:
        return [enrich_movie_item(row) for row in disk_rows]

    return []


def get_recommendations_universal(user_id: int, selected_genres: list, top_k: int = 10):
    """Tra cứu gợi ý cho MỌI User ID qua 3 tầng: JSON Cache -> Vector ALS -> Fallback theo thể loại."""
    uid_str = str(user_id)
    history = get_full_user_history(user_id)
    watched_ids = {parse_clean_int(h.get("movieId"), 0) for h in history}

    # TẦNG 1: Có sẵn trong serving_recs.json
    if uid_str in all_recs and all_recs[uid_str]:
        items = [enrich_movie_item(m) for m in all_recs[uid_str]]
        if selected_genres:
            items = [
                m for m in items
                if any(g in get_genres(m.get("genres")) for g in selected_genres)
            ]
        items = sorted(items, key=lambda m: float(m.get("pred_rating", 0)), reverse=True)[:top_k]
        return items, "ALS Pre-computed Serving Cache"

    # TẦNG 2: Suy luận trực tiếp từ ma trận vector ALS (toàn bộ 138k+ user nếu có als_factors.npz)
    if als_factors is not None and user_id in als_factors["user_index"]:
        u_idx = als_factors["user_index"][user_id]
        u_vec = als_factors["user_factors"][u_idx]
        scores = als_factors["item_factors"] @ u_vec
        ranked_idx = np.argsort(scores)[::-1]

        items = []
        for idx in ranked_idx:
            mid = int(als_factors["item_ids"][idx])
            if mid in watched_ids:
                continue
            item = enrich_movie_item({
                "movieId": mid,
                "pred_rating": float(np.clip(scores[idx], 0.5, 5.0))
            })
            if selected_genres and not any(g in get_genres(item.get("genres")) for g in selected_genres):
                continue
            items.append(item)
            if len(items) >= top_k:
                break
        return items, "ALS Real-Time Matrix Inference"

    # TẦNG 3: Fallback thông minh theo sở thích thể loại / điểm đánh giá cao từ movie_metadata.json
    fav_genres = {}
    for h in history:
        if float(h.get("rating", 0)) >= 4.0:
            for g in get_genres(h.get("genres")):
                fav_genres[g] = fav_genres.get(g, 0) + 1

    candidates = []
    for mid_str, meta in movie_metadata.items():
        mid = parse_clean_int(mid_str, 0)
        if mid <= 0 or mid in watched_ids:
            continue
        item_genres = get_genres(meta.get("genres"))
        if selected_genres and not any(g in item_genres for g in selected_genres):
            continue

        avg_r = float(meta.get("avg_rating") or 3.8)
        cnt_r = float(meta.get("rating_count") or 0)
        affinity = sum(fav_genres.get(g, 0) for g in item_genres)

        item = enrich_movie_item({
            "movieId": mid,
            "pred_rating": min(5.0, avg_r),
            "_sort_key": (affinity, avg_r, cnt_r),
        })
        candidates.append(item)

    candidates.sort(key=lambda x: x["_sort_key"], reverse=True)
    top_items = candidates[:top_k]
    for it in top_items:
        it.pop("_sort_key", None)

    return top_items, "Catalog & Genre Affinity Recommendation"


# ============================================================
# 6. HEADER
# ============================================================

st.markdown(
    '<div class="main-title">CineMatch</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="main-subtitle">'
    'Personalized Movie Recommendation System powered by '
    'ALS Collaborative Filtering'
    '</div>',
    unsafe_allow_html=True
)

all_genres = sorted({
    genre
    for meta in movie_metadata.values()
    for genre in get_genres(meta.get("genres"))
})


# ============================================================
# 7. CREATE THREE TABS
# ============================================================

tab_recommendations, tab_browse, tab_history = st.tabs([
    "Recommendations",
    "Browse Movies",
    "User Rating History"
])


# ============================================================
# TAB 1: RECOMMENDATIONS
# ============================================================

with tab_recommendations:

    st.markdown(
        '<div class="section-title">Đề xuất phim dành cho bạn</div>',
        unsafe_allow_html=True
    )

    sample_rec_users = sort_user_ids(list(all_recs.keys()))
    default_rec_uid = int(sample_rec_users[0]) if sample_rec_users and str(sample_rec_users[0]).isdigit() else 471

    col_uid, col_genre = st.columns([1, 1.5])
    with col_uid:
        selected_user = st.number_input(
            "Enter User ID (tra cứu mọi ID từ 1 trở lên)",
            min_value=1,
            max_value=999999,
            value=default_rec_uid,
            step=1,
            key="recommendation_user"
        )
    with col_genre:
        rec_genres = st.multiselect(
            "Filter by genre (tùy chọn)",
            options=all_genres,
            key="rec_genre_filter"
        )

    if sample_rec_users:
        st.caption(f"Gợi ý một số User ID có sẵn trong cache ALS: {', '.join(sample_rec_users[:8])}")

    top_movies, rec_source = get_recommendations_universal(
        int(selected_user),
        rec_genres,
        top_k=10
    )

    st.write(f"User ID: **{int(selected_user)}** · Top **{len(top_movies)}** recommended movies")
    st.markdown(f'<div class="notice">Nguồn gợi ý: {rec_source}</div>', unsafe_allow_html=True)

    if top_movies:
        for start in range(0, len(top_movies), 5):
            columns = st.columns(5)
            current_movies = top_movies[start:start + 5]
            for column, movie in zip(columns, current_movies):
                with column:
                    show_movie_card(movie, show_prediction=True)

        st.caption(
            "Điểm dự đoán được tính từ mô hình ALS Collaborative Filtering."
        )
    else:
        st.info("Không tìm thấy phim phù hợp với bộ lọc thể loại hiện tại.")


# ============================================================
# TAB 2: BROWSE MOVIES
# ============================================================

with tab_browse:

    st.markdown(
        '<div class="section-title">Khám phá kho phim</div>',
        unsafe_allow_html=True
    )

    movie_rows = []
    for movie_id, metadata in movie_metadata.items():
        row = metadata.copy()
        row["movieId"] = str(movie_id)
        if "title_clean" not in row:
            row["title_clean"] = row.get("title", f"Movie #{movie_id}")
        movie_rows.append(row)

    movies_df = pd.DataFrame(movie_rows)

    if movies_df.empty:
        st.warning("Không có dữ liệu phim.")
    else:
        b_col1, b_col2 = st.columns([1.5, 1])
        with b_col1:
            search_text = st.text_input(
                "Search movie",
                placeholder="Nhập tên phim hoặc Movie ID bạn muốn tìm..."
            )
        with b_col2:
            selected_genres = st.multiselect(
                "Filter by genre",
                options=all_genres
            )

        filtered_movies = movies_df.copy()

        if search_text.strip():
            q = search_text.strip()
            filtered_movies = filtered_movies[
                filtered_movies["title_clean"].astype(str).str.contains(q, case=False, na=False)
                | filtered_movies["movieId"].astype(str).eq(q)
            ]

        if selected_genres:
            filtered_movies = filtered_movies[
                filtered_movies["genres"].apply(
                    lambda value: any(
                        genre in get_genres(value)
                        for genre in selected_genres
                    )
                )
            ]

        if "avg_rating" in filtered_movies.columns:
            filtered_movies = filtered_movies.sort_values(
                by="avg_rating",
                ascending=False,
                na_position="last"
            )

        total_movies = len(filtered_movies)
        st.write(f"Found **{total_movies:,} movies**")

        page_size = 20
        total_pages = max(1, (total_movies + page_size - 1) // page_size)

        page = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key="browse_page"
        )

        start_index = (page - 1) * page_size
        page_movies = filtered_movies.iloc[start_index:start_index + page_size]

        for start in range(0, len(page_movies), 5):
            columns = st.columns(5)
            current_movies = page_movies.iloc[start:start + 5]
            for column, (_, movie) in zip(columns, current_movies.iterrows()):
                with column:
                    show_movie_card(movie.to_dict(), show_prediction=False)


# ============================================================
# TAB 3: USER RATING HISTORY
# ============================================================

with tab_history:

    st.markdown(
        '<div class="section-title">Lịch sử đánh giá phim</div>',
        unsafe_allow_html=True
    )

    history_users = sort_user_ids(list(user_history.keys()))
    default_hist_uid = int(history_users[0]) if history_users and str(history_users[0]).isdigit() else 471

    selected_history_user = st.number_input(
        "Enter User ID",
        min_value=1,
        max_value=999999,
        value=default_hist_uid,
        step=1,
        key="history_user"
    )

    if history_users:
        st.caption(f"Một số User ID có sẵn lịch sử trong JSON: {', '.join(history_users[:8])}")

    ratings = get_full_user_history(int(selected_history_user))

    if ratings:
        history_df = pd.DataFrame(ratings)
        history_df["rating"] = pd.to_numeric(history_df["rating"], errors="coerce")
        history_df["star_group"] = history_df["rating"].apply(map_star_bucket)

        total_ratings = len(history_df)
        average_rating = history_df["rating"].mean()

        metric1, metric2 = st.columns(2)
        metric1.metric("Total Ratings", f"{total_ratings:,}")
        metric2.metric(
            "Average Rating",
            f"{average_rating:.2f} / 5" if pd.notna(average_rating) else "N/A"
        )

        st.markdown(
            '<div class="section-title">Phân bố đánh giá theo số sao</div>',
            unsafe_allow_html=True
        )

        star_ranges = {
            1: "0.5 – 1.0 ★",
            2: "1.5 – 2.0 ★",
            3: "2.5 – 3.0 ★",
            4: "3.5 – 4.0 ★",
            5: "4.5 – 5.0 ★",
        }
        star_counts = {
            s: int((history_df["star_group"] == s).sum())
            for s in range(1, 6)
        }

        star_cols = st.columns(5)
        for s_idx, col in enumerate(star_cols, start=1):
            cnt = star_counts[s_idx]
            pct = (cnt / total_ratings * 100) if total_ratings > 0 else 0.0
            col.metric(
                f"{s_idx} ★ ({star_ranges[s_idx]})",
                f"{cnt:,} phim",
                f"{pct:.1f}%"
            )

        filter_options = [
            f"Tất cả ({total_ratings:,})",
            f"5 ★ ({star_counts[5]:,})",
            f"4 ★ ({star_counts[4]:,})",
            f"3 ★ ({star_counts[3]:,})",
            f"2 ★ ({star_counts[2]:,})",
            f"1 ★ ({star_counts[1]:,})",
        ]

        selected_star_filter = st.radio(
            "Chọn mức sao để xem danh sách phim tương ứng",
            options=filter_options,
            horizontal=True,
            key="history_star_filter"
        )

        if selected_star_filter.startswith("Tất cả"):
            filtered_hist_df = history_df.sort_values(
                by=["rating", "title_clean"],
                ascending=[False, True]
            )
            section_heading = f"Tất cả phim đã đánh giá ({len(filtered_hist_df):,} phim)"
        else:
            chosen_star = int(selected_star_filter.split(" ")[0])
            filtered_hist_df = history_df[history_df["star_group"] == chosen_star].sort_values(
                by=["rating", "title_clean"],
                ascending=[False, True]
            )
            section_heading = f"Danh sách phim đánh giá {chosen_star} ★ ({star_ranges[chosen_star]}) — {len(filtered_hist_df):,} phim"

        st.markdown(
            f'<div class="section-title">{section_heading}</div>',
            unsafe_allow_html=True
        )

        if filtered_hist_df.empty:
            st.info("Người dùng này không có phim nào ở mức sao vừa chọn.")
        else:
            hist_page_size = 25
            hist_total_pages = max(1, (len(filtered_hist_df) + hist_page_size - 1) // hist_page_size)

            if hist_total_pages > 1:
                hist_page = st.number_input(
                    "Trang danh sách phim",
                    min_value=1,
                    max_value=hist_total_pages,
                    value=1,
                    step=1,
                    key=f"hist_page_{selected_history_user}_{selected_star_filter}"
                )
            else:
                hist_page = 1

            h_start = (hist_page - 1) * hist_page_size
            display_df = filtered_hist_df.iloc[h_start:h_start + hist_page_size]

            for start in range(0, len(display_df), 5):
                columns = st.columns(5)
                current_ratings = display_df.iloc[start:start + 5]
                for column, (_, rating_row) in zip(columns, current_ratings.iterrows()):
                    movie_data = rating_row.to_dict()
                    with column:
                        show_movie_card(movie_data)
                        try:
                            rating_value = float(movie_data.get("rating", 0))
                        except (ValueError, TypeError):
                            rating_value = 0.0

                        st.markdown(
                            f'<div class="movie-rating">'
                            f'Your rating: <b>{rating_value:.1f} / 5</b>'
                            f'</div>',
                            unsafe_allow_html=True
                        )

        download_df = filtered_hist_df.copy()
        if "genres" in download_df.columns:
            download_df["genres"] = download_df["genres"].apply(
                lambda value: ", ".join(get_genres(value))
            )

        keep_cols = [c for c in ["movieId", "title_clean", "release_year", "genres", "rating", "timestamp"] if c in download_df.columns]
        download_df = download_df[keep_cols].rename(
            columns={
                "movieId": "Movie ID",
                "title_clean": "Movie Title",
                "release_year": "Release Year",
                "genres": "Genres",
                "rating": "User Rating",
                "timestamp": "Timestamp"
            }
        )

        csv_data = download_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download Filtered Rating History (CSV)",
            data=csv_data,
            file_name=f"user_{int(selected_history_user)}_history.csv",
            mime="text/csv"
        )
    else:
        st.info(
            f"User ID {int(selected_history_user)} chưa có lịch sử đánh giá trong gói dữ liệu hiện tại."
        )


# ============================================================
# 8. FOOTER
# ============================================================

st.divider()

st.caption(
    "CineMatch | Movie Recommendation System | "
    "ALS Collaborative Filtering"
)