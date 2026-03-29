import streamlit as st
import json
import os
import base64
import requests
 
# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CineMatch — Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)
 
# ── TMDB Config ───────────────────────────────────────────────────────────────
TMDB_API_KEY    = os.environ.get("TMDB_API_KEY", "")
TMDB_IMG_BASE   = "https://image.tmdb.org/t/p/w500"
TMDB_DETAIL_URL = "https://api.themoviedb.org/3/movie/{tmdb_id}?api_key={key}"
 
# Load local placeholder as base64 so it works in st.markdown HTML
_placeholder_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "placeholder.jpg")
if os.path.exists(_placeholder_path):
    with open(_placeholder_path, "rb") as _f:
        _b64 = base64.b64encode(_f.read()).decode()
    PLACEHOLDER_IMG = f"data:image/jpeg;base64,{_b64}"
else:
    PLACEHOLDER_IMG = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='330'%3E%3Crect width='220' height='330' fill='%231a1035'/%3E%3Ctext x='110' y='175' text-anchor='middle' fill='%23a090c0' font-size='14'%3ENo Poster%3C/text%3E%3C/svg%3E"
 
# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');
/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; }
html, body, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
    font-family: 'DM Sans', sans-serif;
}
/* ── Hide Streamlit chrome & sidebar ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stSidebar"] { display: none !important; }
button[kind="header"] { display: none !important; }
/* ── Main content text ── */
[data-testid="stMainBlockContainer"] { padding-top: 2rem; }
h1, h2, h3, p, label, div { color: #f0eeff; }
/* ── Hero title ── */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    background: linear-gradient(90deg, #f093fb 0%, #f5576c 40%, #fda085 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    margin-bottom: 0.25rem;
}
.hero-sub {
    font-family: 'DM Sans', sans-serif;
    font-size: 1rem;
    color: rgba(210, 200, 240, 0.7);
    font-weight: 300;
    margin-bottom: 1.5rem;
}
/* ── Search & Input ── */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background: #1e1640 !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important;
    color: #f0eeff !important;
    -webkit-text-fill-color: #f0eeff !important;
    caret-color: #f093fb !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 0.6rem 1rem !important;
    transition: border 0.2s;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
    border: 1px solid rgba(240,147,251,0.6) !important;
    box-shadow: 0 0 0 3px rgba(240,147,251,0.15) !important;
    color: #f0eeff !important;
    -webkit-text-fill-color: #f0eeff !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder {
    color: rgba(200,180,240,0.45) !important;
    -webkit-text-fill-color: rgba(200,180,240,0.45) !important;
}
/* ── Selectbox / Multiselect ── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #1e1640 !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important;
    color: #f0eeff !important;
}
/* Dropdown popup menu */
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
ul[data-baseweb="menu"] {
    background: #1e1640 !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 12px !important;
}
/* Dropdown options */
[role="option"],
li[role="option"],
[data-baseweb="menu"] li,
[data-baseweb="menu"] ul li {
    background: #1e1640 !important;
    color: #e2d9f3 !important;
}
/* Dropdown option hover */
[role="option"]:hover,
li[role="option"]:hover,
[data-baseweb="menu"] li:hover {
    background: rgba(240,147,251,0.15) !important;
    color: #f0eeff !important;
}
/* Search box inside dropdown */
[data-baseweb="popover"] input,
[data-baseweb="menu"] input {
    background: rgba(255,255,255,0.08) !important;
    color: #f0eeff !important;
    -webkit-text-fill-color: #f0eeff !important;
    border-bottom: 1px solid rgba(255,255,255,0.1) !important;
}
/* Selected option highlight */
[aria-selected="true"] {
    background: rgba(240,147,251,0.2) !important;
    color: #f0eeff !important;
}
/* ── Buttons ── */
[data-testid="stFormSubmitButton"] button,
.stButton button {
    background: linear-gradient(90deg, #f093fb, #f5576c) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 1.8rem !important;
    letter-spacing: 0.04em;
    transition: opacity 0.2s, transform 0.1s;
}
[data-testid="stFormSubmitButton"] button:hover,
.stButton button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px);
}
/* ── Movie Card ── */
.movie-card {
    background: linear-gradient(145deg, rgba(255,255,255,0.07), rgba(255,255,255,0.03));
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 0;
    overflow: hidden;
    transition: transform 0.2s, box-shadow 0.2s;
    height: 100%;
}
.movie-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(240,147,251,0.2);
    border-color: rgba(240,147,251,0.3);
}
.movie-card img {
    width: 100%;
    height: 280px;
    object-fit: cover;
    display: block;
}
.movie-card-body {
    padding: 14px 16px 16px;
}
.movie-card-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.95rem;
    font-weight: 700;
    color: #f0eeff;
    margin-bottom: 6px;
    line-height: 1.3;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.movie-card-meta {
    font-size: 0.78rem;
    color: rgba(210,200,240,0.65);
    margin-bottom: 8px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.rating-row {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
}
.badge-pred {
    background: linear-gradient(90deg, #f093fb, #f5576c);
    color: white;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 20px;
    font-family: 'Syne', sans-serif;
}
.badge-avg {
    background: rgba(255,255,255,0.12);
    color: rgba(240,230,255,0.85);
    font-size: 0.75rem;
    font-weight: 500;
    padding: 3px 9px;
    border-radius: 20px;
}
.badge-genre {
    background: rgba(240,147,251,0.12);
    color: rgba(240,147,251,0.9);
    font-size: 0.7rem;
    padding: 2px 7px;
    border-radius: 20px;
    border: 1px solid rgba(240,147,251,0.2);
    display: inline-block;
    margin: 2px 2px 0 0;
}
/* ── Section divider ── */
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: rgba(240,147,251,0.7);
    margin-bottom: 0.5rem;
}
/* ── Info / Warning boxes ── */
.info-box {
    background: rgba(240,147,251,0.1);
    border: 1px solid rgba(240,147,251,0.25);
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 0.9rem;
    color: rgba(240,220,255,0.9);
}
.warn-box {
    background: rgba(245,87,108,0.1);
    border: 1px solid rgba(245,87,108,0.3);
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 0.9rem;
    color: rgba(255,200,200,0.9);
}
/* ── Tabs ── */
[data-testid="stTabs"] [role="tablist"] {
    background: rgba(255,255,255,0.05);
    border-radius: 12px;
    padding: 4px;
    border: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stTabs"] [role="tab"] {
    color: rgba(210,200,240,0.7) !important;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    border-radius: 8px;
    padding: 6px 16px;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: linear-gradient(90deg, #f093fb33, #f5576c33) !important;
    color: #f0eeff !important;
    border-bottom: 2px solid #f093fb !important;
}
/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.03); }
::-webkit-scrollbar-thumb { background: rgba(240,147,251,0.3); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)
 
 
# ── Helper Functions ───────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_assets():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    assets_path = os.path.join(current_dir, "assets")
    try:
        with open(os.path.join(assets_path, "model_info.json"), encoding="utf-8") as f:
            model_info = json.load(f)
        with open(os.path.join(assets_path, "serving_recs.json"), encoding="utf-8") as f:
            serving_data = json.load(f)
        with open(os.path.join(assets_path, "movie_metadata.json"), encoding="utf-8") as f:
            movie_metadata = json.load(f)
        return model_info, serving_data, movie_metadata
    except FileNotFoundError as e:
        st.error(f"Asset file not found: {e}")
        st.stop()
 
 
@st.cache_data(show_spinner=False, ttl=3600)
def fetch_poster(tmdb_id: int) -> str:
    if not TMDB_API_KEY or not tmdb_id or tmdb_id == 0:
        return PLACEHOLDER_IMG
    try:
        url = TMDB_DETAIL_URL.format(tmdb_id=tmdb_id, key=TMDB_API_KEY)
        resp = requests.get(url, timeout=4)
        data = resp.json()
        poster = data.get("poster_path")
        return f"{TMDB_IMG_BASE}{poster}" if poster else PLACEHOLDER_IMG
    except Exception:
        return PLACEHOLDER_IMG
 
 
def render_movie_card(movie: dict, show_pred: bool = True):
    tmdb_id   = movie.get("tmdbId") or 0
    poster    = fetch_poster(int(tmdb_id))
    title     = movie.get("title_clean") or "Unknown"
    genres    = movie.get("genres") or "—"
    year      = movie.get("release_year") or ""
    pred      = movie.get("pred_rating")
    avg_r     = movie.get("avg_rating")
 
    genre_tags = "".join(
        f'<span class="badge-genre">{g.strip()}</span>'
        for g in genres.split("|")[:3]
    )
    pred_badge = f'<span class="badge-pred">{pred:.2f} predicted</span>' if show_pred and pred else ""
    avg_badge  = f'<span class="badge-avg">{avg_r:.1f} avg</span>' if avg_r else ""
 
    st.markdown(f"""
    <div class="movie-card">
        <img src="{poster}" alt="{title}" onerror="this.src='{PLACEHOLDER_IMG}'"/>
        <div class="movie-card-body">
            <div class="movie-card-title" title="{title}">{title}</div>
            <div class="movie-card-meta">{year} &nbsp;·&nbsp; {genres[:40]}{"…" if len(genres) > 40 else ""}</div>
            <div class="rating-row">{pred_badge}{avg_badge}</div>
            <div style="margin-top:8px">{genre_tags}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 
 
# ── Load Data ─────────────────────────────────────────────────────────────────
model_info, all_recs, movie_metadata = load_assets()
 
# Collect all unique genres from metadata
all_genres = sorted(set(
    g.strip()
    for meta in movie_metadata.values()
    for g in (meta.get("genres") or "").split("|")
    if g.strip() and g.strip() != "(no genres listed)" and g.strip() != "Other"
))
 
 
# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-title">CineMatch</div>
<div class="hero-sub">Personalized movie recommendations powered by ALS collaborative filtering on 33M ratings</div>
""", unsafe_allow_html=True)
 
if not TMDB_API_KEY:
    st.warning("TMDB_API_KEY not set — posters unavailable.")
 
 
# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_recs, tab_search = st.tabs(["My Recommendations", "Browse Movies"])
 
 
# ════════════════════════════════════════════════════════
# TAB 1 — RECOMMENDATIONS
# ════════════════════════════════════════════════════════
with tab_recs:
    col_input, col_filter = st.columns([2, 3])
 
    with col_input:
        st.markdown('<div class="section-label">Your User ID</div>', unsafe_allow_html=True)
        with st.form("rec_form"):
            user_id_input = st.text_input(
                label="User ID",
                value="1",
                placeholder="e.g. 1, 512, 25000",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("Get Recommendations", use_container_width=True)
 
    with col_filter:
        st.markdown('<div class="section-label">Filter by Genre</div>', unsafe_allow_html=True)
        selected_genres = st.multiselect(
            label="Genre filter",
            options=all_genres,
            default=[],
            placeholder="All genres",
            label_visibility="collapsed",
        )
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    if submitted:
        uid = str(user_id_input).strip()
        if uid not in all_recs:
            st.markdown(f"""
            <div class="warn-box">
                User ID <strong>{uid}</strong> is not in the precomputed set (1 – {len(all_recs):,}).
                Try a different ID.
            </div>
            """, unsafe_allow_html=True)
        else:
            recs = all_recs[uid]
 
            # Apply genre filter
            if selected_genres:
                recs = [
                    r for r in recs
                    if any(g in (r.get("genres") or "") for g in selected_genres)
                ]
 
            if not recs:
                st.markdown("""
                <div class="info-box">
                    No recommendations match the selected genre(s).
                    Try removing some filters.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="info-box">
                    Top <strong>{len(recs)}</strong> picks for User <strong>{uid}</strong>
                    {f" · filtered by <strong>{', '.join(selected_genres)}</strong>" if selected_genres else ""}
                </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
 
                cols_per_row = 5
                for row_start in range(0, len(recs), cols_per_row):
                    row_movies = recs[row_start : row_start + cols_per_row]
                    cols = st.columns(cols_per_row)
                    for col, movie in zip(cols, row_movies):
                        with col:
                            render_movie_card(movie, show_pred=True)
                    st.markdown("<br>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="info-box" style="text-align:center; padding: 2rem;">
            Enter a User ID above and click <strong>Get Recommendations</strong> to get started.
        </div>
        """, unsafe_allow_html=True)
 
 
# ════════════════════════════════════════════════════════
# TAB 2 — BROWSE / SEARCH
# ════════════════════════════════════════════════════════
with tab_search:
    col_s1, col_s2 = st.columns([3, 2])
 
    with col_s1:
        st.markdown('<div class="section-label">Search by Title</div>', unsafe_allow_html=True)
        search_query = st.text_input(
            label="Search",
            placeholder="e.g. Toy Story, Inception, The Dark Knight...",
            label_visibility="collapsed",
        )
 
    with col_s2:
        st.markdown('<div class="section-label">Filter by Genre</div>', unsafe_allow_html=True)
        browse_genre = st.selectbox(
            label="Browse genre",
            options=["All genres"] + all_genres,
            label_visibility="collapsed",
        )
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # Build filtered movie list
    filtered_movies = []
    for mid, meta in movie_metadata.items():
        title  = (meta.get("title_clean") or "").lower()
        genres = meta.get("genres") or ""
        votes  = meta.get("vote_count") or 0
 
        if search_query and search_query.lower() not in title:
            continue
        if browse_genre != "All genres" and browse_genre not in genres:
            continue
        if votes < 1:
            continue
 
        filtered_movies.append((mid, meta))
 
    filtered_movies.sort(
        key=lambda x: (x[1].get("avg_rating") or 0) * min(x[1].get("vote_count", 0) / 100, 1),
        reverse=True
    )
 
    total_found = len(filtered_movies)
 
    if search_query or browse_genre != "All genres":
        search_label = f"matching <strong>&ldquo;{search_query}&rdquo;</strong>" if search_query else ""
        genre_label  = f"in <strong>{browse_genre}</strong>" if browse_genre != "All genres" else ""
        st.markdown(f"""
        <div class="info-box">
            Found <strong>{total_found:,}</strong> movies {search_label} {genre_label}
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
 
        display_movies = filtered_movies[:20]
        cols_per_row = 5
        for row_start in range(0, len(display_movies), cols_per_row):
            row_movies = display_movies[row_start : row_start + cols_per_row]
            cols = st.columns(cols_per_row)
            for col, (mid, meta) in zip(cols, row_movies):
                with col:
                    render_movie_card(meta, show_pred=False)
            st.markdown("<br>", unsafe_allow_html=True)
 
        if total_found > 20:
            st.markdown(f"""
            <div style="text-align:center; opacity:0.5; font-size:0.85rem; padding:1rem 0;">
                Showing top 20 of {total_found:,} results. Refine your search to see more.
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="section-label">Top Rated Movies</div>', unsafe_allow_html=True)
        top_movies = sorted(
            [(mid, meta) for mid, meta in movie_metadata.items() if (meta.get("vote_count") or 0) >= 500],
            key=lambda x: x[1].get("avg_rating") or 0,
            reverse=True
        )[:10]
 
        cols_per_row = 5
        for row_start in range(0, len(top_movies), cols_per_row):
            row_movies = top_movies[row_start : row_start + cols_per_row]
            cols = st.columns(cols_per_row)
            for col, (mid, meta) in zip(cols, row_movies):
                with col:
                    render_movie_card(meta, show_pred=False)
            st.markdown("<br>", unsafe_allow_html=True)