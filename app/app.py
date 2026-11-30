from concurrent.futures import ThreadPoolExecutor
import json
import os
import urllib.request
import streamlit as st

st.set_page_config(
    page_title="CineMatch - Movie Recommendation System",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==============================================================================
# CSS GIAO DIỆN CINEMATCH (DARK NAVY THEME + POSTER CARDS)
# ==============================================================================
st.markdown("""
<style>
    .stApp {
        background-color: #121026;
        color: #f8fafc;
    }
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1380px;
    }
    header[data-testid="stHeader"] {
        background-color: transparent;
    }

    .brand-title {
        font-size: 38px;
        font-weight: 800;
        background: linear-gradient(90deg, #ff6b9d 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2px;
        letter-spacing: -0.5px;
    }
    .brand-sub {
        font-size: 13.5px;
        color: #94a3b8;
        margin-bottom: 20px;
    }

    .stTabs [data-baseweb="tab-list"] {
        background-color: #1c1a38;
        padding: 6px 10px;
        border-radius: 10px;
        border: 1px solid #2d2a54;
        gap: 8px;
        margin-bottom: 18px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        font-weight: 600;
        font-size: 13.5px;
        border-radius: 7px;
        padding: 8px 18px;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2b2754 !important;
        color: #ffffff !important;
        border-bottom: 2px solid #f472b6 !important;
    }

    div[data-testid="stNumberInput"] input,
    div[data-testid="stTextInput"] input,
    div[data-baseweb="select"] > div {
        background-color: #1c1a38 !important;
        color: #ffffff !important;
        border: 1px solid #353166 !important;
        border-radius: 8px !important;
    }
    label {
        color: #94a3b8 !important;
        font-size: 11px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }

    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #f472b6 0%, #fb7185 100%);
        color: #ffffff;
        font-weight: 700;
        font-size: 13.5px;
        border: none;
        border-radius: 8px;
        padding: 0.55rem 1rem;
        margin-top: 4px;
        transition: opacity 0.2s;
    }
    .stButton > button:hover {
        opacity: 0.9;
        color: #ffffff;
    }

    .status-bar {
        background-color: #1c1a38;
        border: 1px solid #2d2a54;
        border-radius: 8px;
        padding: 10px 16px;
        font-size: 13.5px;
        font-weight: 600;
        color: #e2e8f0;
        margin-top: 14px;
        margin-bottom: 18px;
    }

    .cm-card {
        background-color: #1c1a38;
        border: 1px solid #2d2a54;
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 18px;
        transition: transform 0.18s ease, border-color 0.18s ease;
    }
    .cm-card:hover {
        transform: translateY(-3px);
        border-color: #f472b6;
    }
    .poster-box {
        width: 100%;
        height: 290px;
        background-color: #242146;
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
    }
    .poster-box img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .no-poster-text {
        color: #64748b;
        font-size: 14px;
        font-weight: 600;
    }
    .cm-body {
        padding: 12px 14px 14px 14px;
    }
    .cm-title {
        font-size: 14px;
        font-weight: 700;
        color: #ffffff;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-bottom: 3px;
    }
    .cm-sub {
        font-size: 11.5px;
        color: #94a3b8;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-bottom: 9px;
    }
    .badge-row {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-bottom: 9px;
        flex-wrap: wrap;
    }
    .badge-pred {
        background: linear-gradient(90deg, #ec4899 0%, #f472b6 100%);
        color: #ffffff;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
    }
    .badge-rated {
        background: linear-gradient(90deg, #d97706 0%, #f59e0b 100%);
        color: #ffffff;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 9px;
        border-radius: 999px;
    }
    .badge-avg {
        background-color: #2b2754;
        color: #cbd5e1;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
    }
    .genre-row {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
    }
    .genre-chip {
        background-color: #26224a;
        color: #a5b4fc;
        border: 1px solid #373269;
        font-size: 10.5px;
        padding: 1px 8px;
        border-radius: 999px;
    }
</style>
""", unsafe_allow_html=True)

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "8265bd1679663a7ea12ac168da84d2e8")


def get_first_val(d, keys, default=None):
    if not isinstance(d, dict):
        return default
    for k in keys:
        if k in d and d[k] is not None and d[k] != "":
            return d[k]
    return default


def parse_genres(raw_g):
    if isinstance(raw_g, list):
        return [str(g).strip() for g in raw_g if str(g).strip() and str(g) != "(no genres listed)"]
    if isinstance(raw_g, str):
        return [g.strip() for g in raw_g.split("|") if g.strip() and g != "(no genres listed)"]
    return []


def extract_movie_fields(mid_str, movie_meta, rec_obj=None):
    meta = movie_meta.get(str(mid_str), {})
    rec = rec_obj or {}

    title = (
        get_first_val(rec, ["title_clean", "title", "movie_title", "name"])
        or get_first_val(meta, ["title_clean", "title", "movie_title", "name"])
        or f"Movie #{mid_str}"
    )
    year = get_first_val(rec, ["release_year", "year"]) or get_first_val(meta, ["release_year", "year"])
    raw_genres = (
        get_first_val(rec, ["genres_array", "genres"])
        or get_first_val(meta, ["genres_array", "genres"])
        or []
    )
    genres = parse_genres(raw_genres)

    pred_score = get_first_val(rec, ["predicted_rating", "pred_rating", "prediction", "score", "rating"], 0.0)
    avg_rating = get_first_val(meta, ["avg_rating", "mean_rating", "rating_avg"], 0.0)
    vote_count = get_first_val(meta, ["vote_count", "rating_count", "count"], 0)
    tmdb_id = get_first_val(rec, ["tmdbId", "tmdb_id"]) or get_first_val(meta, ["tmdbId", "tmdb_id"])

    return {
        "title": str(title),
        "year": year,
        "genres": genres,
        "pred_score": float(pred_score),
        "avg_rating": float(avg_rating),
        "vote_count": int(vote_count),
        "tmdb_id": tmdb_id,
    }


# Dùng cache_resource để giữ dict trong RAM qua tham chiếu (không nhân bản bộ nhớ)
@st.cache_resource(show_spinner="Loading CineMatch data...")
def load_assets():
    with open(os.path.join(ASSETS_DIR, "model_info.json"), "r", encoding="utf-8") as f:
        model_info = json.load(f)
    with open(os.path.join(ASSETS_DIR, "movie_metadata.json"), "r", encoding="utf-8") as f:
        movie_meta = json.load(f)
    with open(os.path.join(ASSETS_DIR, "serving_recs.json"), "r", encoding="utf-8") as f:
        serving_recs = json.load(f)

    history_path = os.path.join(ASSETS_DIR, "user_history.json")
    user_history = {}
    if os.path.exists(history_path):
        with open(history_path, "r", encoding="utf-8") as f:
            user_history = json.load(f)

    all_genres_set = set()
    prebuilt_catalog = []
    for mid, info in movie_meta.items():
        genres = parse_genres(get_first_val(info, ["genres_array", "genres"], []))
        all_genres_set.update(genres)

        extracted = extract_movie_fields(mid, movie_meta)
        if extracted["vote_count"] >= 50:
            extracted["movieId"] = int(mid)
            yr = extracted["year"]
            extracted["year_num"] = int(yr) if yr and str(yr).isdigit() else 0
            prebuilt_catalog.append(extracted)

    return model_info, movie_meta, serving_recs, user_history, sorted(all_genres_set), prebuilt_catalog


model_info, movie_meta, serving_recs, user_history, ALL_GENRES, PREBUILT_CATALOG = load_assets()


def _fetch_single_poster(tmdb_id):
    try:
        tid = int(float(tmdb_id))
        if tid <= 0:
            return tmdb_id, None
    except Exception:
        return tmdb_id, None

    url = f"https://api.themoviedb.org/3/movie/{tid}?api_key={TMDB_API_KEY}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            poster_path = data.get("poster_path")
            if poster_path:
                return tmdb_id, f"https://image.tmdb.org/t/p/w500{poster_path}"
    except Exception:
        pass
    return tmdb_id, None


@st.cache_data(show_spinner=False, ttl=86400)
def fetch_posters_batch(tmdb_ids_tuple):
    unique_ids = [tid for tid in dict.fromkeys(tmdb_ids_tuple) if tid is not None]
    if not unique_ids:
        return {}
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = executor.map(_fetch_single_poster, unique_ids)
    return dict(results)


def render_movie_card(title, year, genres, primary_badge_text, primary_badge_class, avg_rating, poster_url=None):
    sub_genres = " / ".join(genres[:3]) if genres else "General"
    year_str = str(int(year)) if year and str(year).isdigit() else (str(year) if year else "N/A")

    if poster_url:
        poster_html = f'<img src="{poster_url}" alt="{title}" loading="lazy">'
    else:
        poster_html = '<span class="no-poster-text">No Poster</span>'

    chips_html = "".join([f'<span class="genre-chip">{g}</span>' for g in genres[:3]])

    st.markdown(f"""
    <div class="cm-card">
        <div class="poster-box">{poster_html}</div>
        <div class="cm-body">
            <div class="cm-title" title="{title}">{title}</div>
            <div class="cm-sub">{year_str} · {sub_genres}</div>
            <div class="badge-row">
                <span class="{primary_badge_class}">{primary_badge_text}</span>
                <span class="badge-avg">{avg_rating:.1f} avg</span>
            </div>
            <div class="genre-row">{chips_html}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# HEADER CINEMATCH
# ==============================================================================
st.markdown('<div class="brand-title">CineMatch</div>', unsafe_allow_html=True)
st.markdown('<div class="brand-sub">Personalized movie recommendations powered by ALS collaborative filtering on 20M ratings</div>', unsafe_allow_html=True)

# ==============================================================================
# 3 TABS CHÍNH
# ==============================================================================
tab_recs, tab_browse, tab_history = st.tabs([
    "My Recommendations",
    "Browse Movies",
    "Rating History"
])

# ------------------------------------------------------------------------------
# TAB 1: MY RECOMMENDATIONS
# ------------------------------------------------------------------------------
with tab_recs:
    col_left, col_right = st.columns([1.15, 1.85], gap="medium")

    with col_left:
        user_id_input = st.number_input(
            "YOUR USER ID",
            min_value=1,
            max_value=138493,
            value=471,
            step=1,
            key="rec_user_id"
        )
        st.button("Get Recommendations", key="btn_get_recs")

    with col_right:
        selected_rec_genres = st.multiselect(
            "FILTER BY GENRE",
            options=ALL_GENRES,
            default=[],
            placeholder="Choose genres to filter recommendations...",
            key="rec_genre_filter"
        )

    user_key = str(int(user_id_input))
    raw_recs = serving_recs.get(user_key, [])

    if not raw_recs:
        st.warning(f"User ID {user_key} chưa có trong danh sách phục vụ sẵn. Hãy thử ID khác, ví dụ: 471.")
    else:
        filtered_cards = []
        for rec in raw_recs:
            mid_val = get_first_val(rec, ["movieId", "movie_id", "id"])
            info = extract_movie_fields(mid_val, movie_meta, rec)
            if selected_rec_genres and not any(g in info["genres"] for g in selected_rec_genres):
                continue
            filtered_cards.append(info)

        display_recs = filtered_cards[:20]
        poster_map = fetch_posters_batch(tuple(c["tmdb_id"] for c in display_recs))
        st.markdown(f'<div class="status-bar">Top {len(display_recs)} picks for User {user_key}</div>', unsafe_allow_html=True)

        cols_per_row = 5
        for i in range(0, len(display_recs), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, info in enumerate(display_recs[i:i + cols_per_row]):
                with cols[j]:
                    render_movie_card(
                        title=info["title"],
                        year=info["year"],
                        genres=info["genres"],
                        primary_badge_text=f"{info['pred_score']:.2f} predicted",
                        primary_badge_class="badge-pred",
                        avg_rating=info["avg_rating"],
                        poster_url=poster_map.get(info["tmdb_id"])
                    )

# ------------------------------------------------------------------------------
# TAB 2: BROWSE MOVIES
# ------------------------------------------------------------------------------
with tab_browse:
    b1, b2, b3 = st.columns([1.6, 1.4, 1.0], gap="medium")
    with b1:
        search_kw = st.text_input("SEARCH MOVIE TITLE", placeholder="Type movie name (e.g. Braveheart, Matrix, Toy Story)...")
    with b2:
        browse_genres = st.multiselect("FILTER BY GENRE", options=ALL_GENRES, default=[], key="browse_genre_filter")
    with b3:
        sort_option = st.selectbox("SORT BY", options=["Highest Rated", "Most Popular", "Newest"])

    kw_lower = search_kw.strip().lower()
    catalog = [
        m for m in PREBUILT_CATALOG
        if (not kw_lower or kw_lower in m["title"].lower())
        and (not browse_genres or any(g in m["genres"] for g in browse_genres))
    ]

    if sort_option == "Highest Rated":
        catalog.sort(key=lambda x: (x["avg_rating"], x["vote_count"]), reverse=True)
    elif sort_option == "Most Popular":
        catalog.sort(key=lambda x: (x["vote_count"], x["avg_rating"]), reverse=True)
    else:
        catalog.sort(key=lambda x: (x["year_num"], x["vote_count"]), reverse=True)

    display_catalog = catalog[:20]
    poster_map_browse = fetch_posters_batch(tuple(m["tmdb_id"] for m in display_catalog))
    st.markdown(f'<div class="status-bar">Showing top {len(display_catalog)} of {len(catalog):,} movies in catalog</div>', unsafe_allow_html=True)

    cols_per_row = 5
    for i in range(0, len(display_catalog), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, m in enumerate(display_catalog[i:i + cols_per_row]):
            with cols[j]:
                render_movie_card(
                    title=m["title"],
                    year=m["year"],
                    genres=m["genres"],
                    primary_badge_text=f"{m['vote_count']:,} votes",
                    primary_badge_class="badge-avg",
                    avg_rating=m["avg_rating"],
                    poster_url=poster_map_browse.get(m["tmdb_id"])
                )

# ------------------------------------------------------------------------------
# TAB 3: RATING HISTORY
# ------------------------------------------------------------------------------
with tab_history:
    h1, h2 = st.columns([1.15, 1.85], gap="medium")
    with h1:
        hist_user_id = st.number_input(
            "USER ID",
            min_value=1,
            max_value=138493,
            value=471,
            step=1,
            key="hist_user_id"
        )
    with h2:
        min_star_filter = st.selectbox(
            "MINIMUM USER RATING",
            options=[0.5, 1.0, 2.0, 3.0, 4.0, 4.5, 5.0],
            index=4
        )

    h_key = str(int(hist_user_id))
    hist_items = user_history.get(h_key, [])

    if not hist_items:
        st.warning(f"Chưa có dữ liệu lịch sử đánh giá cho User ID {h_key}.")
    else:
        filtered_hist = [x for x in hist_items if float(x.get("rating", 0)) >= min_star_filter]
        filtered_hist.sort(key=lambda x: float(x.get("rating", 0)), reverse=True)
        display_hist = filtered_hist[:20]

        hist_cards = []
        for item in display_hist:
            mid_val = get_first_val(item, ["movieId", "movie_id"])
            info = extract_movie_fields(mid_val, movie_meta, item)
            info["u_rating"] = float(item.get("rating", 0.0))
            hist_cards.append(info)

        poster_map_hist = fetch_posters_batch(tuple(c["tmdb_id"] for c in hist_cards))
        st.markdown(
            f'<div class="status-bar">Showing top {len(hist_cards)} of {len(filtered_hist)} movies rated by User {h_key} (>= {min_star_filter:.1f} stars)</div>',
            unsafe_allow_html=True
        )

        cols_per_row = 5
        for i in range(0, len(hist_cards), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, info in enumerate(hist_cards[i:i + cols_per_row]):
                with cols[j]:
                    render_movie_card(
                        title=info["title"],
                        year=info["year"],
                        genres=info["genres"],
                        primary_badge_text=f"{info['u_rating']:.1f} ★ rated",
                        primary_badge_class="badge-rated",
                        avg_rating=info["avg_rating"],
                        poster_url=poster_map_hist.get(info["tmdb_id"])
                    )