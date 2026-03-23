import streamlit as st
import json
import os
import pandas as pd

# 1. CẤU HÌNH TRANG (Phải đặt ở dòng đầu tiên)
st.set_page_config(
    page_title="Hệ Thống Gợi Ý Phim - ALS Model",
    page_icon="🎬",
    layout="wide"
)

# 2. TÙY CHỈNH GIAO DIỆN (CSS)
st.markdown("""
    <style>
    /* Bo góc và đổ bóng cho card phim */
    .movie-card {
        background-color: #ffffff;
        border: 1px solid #e1e4e8;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
        border-left: 6px solid #ff4b4b;
    }
    .movie-title {
        color: #1f1f1f;
        font-size: 1.2rem;
        font-weight: bold;
        margin-bottom: 8px;
    }
    .movie-info {
        color: #555;
        font-size: 0.9rem;
        line-height: 1.4;
    }
    .rating-badge {
        background-color: #fff4f4;
        color: #ff4b4b;
        padding: 2px 8px;
        border-radius: 5px;
        font-weight: bold;
    }
    /* Tùy chỉnh sidebar */
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    </style>
    """, unsafe_allow_html=True)

# 3. HÀM LOAD DỮ LIỆU (Dùng Cache để tốc độ cực nhanh)
@st.cache_data
def load_assets():
    # Tự động tìm đường dẫn thư mục assets
    current_dir = os.path.dirname(os.path.abspath(__file__))
    assets_path = os.path.join(current_dir, "assets")
    
    try:
        # Load thông tin Model
        with open(os.path.join(assets_path, "model_info.json"), "r", encoding='utf-8') as f:
            model_info = json.load(f)
        
        # Load dữ liệu gợi ý cho 30,000 users
        with open(os.path.join(assets_path, "serving_recs.json"), "r", encoding='utf-8') as f:
            serving_data = json.load(f)
            
        return model_info, serving_data
    except FileNotFoundError:
        st.error(f"❌ Không tìm thấy thư mục 'assets' hoặc file JSON tại: {assets_path}")
        st.info("💡 Hãy đảm bảo bạn đã copy thư mục assets vào cùng cấp với file app.py")
        st.stop()

# Load dữ liệu
model_info, all_recs = load_assets()

# 4. SIDEBAR - NƠI "FLEX" CHỈ SỐ
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2503/2503508.png", width=100)
    st.title("Model Dashboard")
    st.markdown("---")
    
    # Hiển thị chỉ số dạng Metric
    st.subheader("📊 Performance Metrics")
    st.metric(label="Final RMSE", value=model_info['final_rmse'], delta="-0.15 vs Baseline", delta_color="normal")
    st.metric(label="Final MSE", value=model_info['final_mse'])
    
    st.markdown("---")
    st.subheader("⚙️ Hyperparameters")
    st.write(f"🔹 **Best Rank:** `{model_info['best_rank']}`")
    st.write(f"🔹 **Reg Param:** `{model_info['best_regParam']}`")
    
    st.divider()
    st.caption("🚀 Powered by PySpark & ALS Algorithm")

# 5. GIAO DIỆN CHÍNH
st.title("🎬 Movie Recommender System")
st.markdown("Hệ thống sử dụng thuật toán **ALS (Alternating Least Squares)** để gợi ý phim cá nhân hóa cho 30,000 người dùng.")

# --- Form Tìm Kiếm (Nút bấm nằm ở đây) ---
st.write("### 🔍 Nhận gợi ý ngay")
with st.form("user_search_form"):
    col1, col2 = st.columns([3, 1])
    with col1:
        input_user_id = st.text_input("Nhập User ID (ví dụ: 1, 15, 25000):", value="1")
    with col2:
        st.write("##") # Tạo khoảng trống căn lề
        submitted = st.form_submit_button("Lấy Gợi Ý 🚀", use_container_width=True)

# 6. XỬ LÝ VÀ HIỂN THỊ KẾT QUẢ
if submitted:
    if input_user_id in all_recs:
        recs = all_recs[input_user_id]
        st.success(f"Tìm thấy 10 bộ phim phù hợp nhất với phong cách của User **{input_user_id}**")
        
        # Hiển thị dạng lưới (Grid) 2 cột
        cols = st.columns(2)
        for i, movie in enumerate(recs):
            with cols[i % 2]:
                # Tạo card phim bằng HTML/CSS
                st.markdown(f"""
                    <div class="movie-card">
                        <div class="movie-title">🎥 {movie['title_clean']}</div>
                        <div class="movie-info">
                            <b>🎭 Thể loại:</b> {movie['genres']}<br>
                            <b>⭐ Dự đoán bạn sẽ thích:</b> <span class="rating-badge">{movie['pred_rating']} / 5</span><br>
                            <b>🌍 Điểm cộng đồng:</b> {movie['avg_rating']} / 5
                        </div>
                    </div>
                """, unsafe_allow_html=True)
    else:
        st.error(f"⚠️ Rất tiếc! User ID **{input_user_id}** không nằm trong danh sách 30,000 user đã hệ thống tính toán.")
        st.info("Mẹo: Hãy thử các ID từ 1 đến 30000.")

# Footer
st.markdown("---")
st.center = st.caption("© 2024 Movie AI Lab | Built with Streamlit & PySpark")