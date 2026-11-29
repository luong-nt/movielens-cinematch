
"""
CINEMATCH - DASHBOARD DATA

Mục đích:
- Đọc dữ liệu đánh giá phim từ Silver Layer.
- Tính toán các chỉ số tổng quan cho Dashboard.
- Lưu kết quả thống kê thành file JSON để ứng dụng
  Streamlit có thể sử dụng lại mà không phải tính toán liên tục.

Nguồn dữ liệu:
data/lakehouse/silver/ratings_clean
"""

import json
from pathlib import Path
from collections import Counter

import pandas as pd
import pyarrow.dataset as ds


# ============================================================
# 1. KHAI BÁO ĐƯỜNG DẪN
# ============================================================

# Xác định thư mục gốc của dự án CineMatch.
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Đường dẫn đến dữ liệu đánh giá đã làm sạch ở Silver Layer.
RATINGS_PATH = (
    PROJECT_DIR
    / "data"
    / "lakehouse"
    / "silver"
    / "ratings_clean"
)

# Đường dẫn lưu kết quả thống kê.
OUTPUT_PATH = (
    PROJECT_DIR
    / "app"
    / "assets"
    / "dashboard_stats.json"
)


# ============================================================
# 2. HÀM TÍNH TOÁN THỐNG KÊ
# ============================================================

def calculate_rating_stats():
    """
    Đọc dữ liệu Parquet theo từng batch để hạn chế
    sử dụng RAM khi xử lý tập dữ liệu lớn.

    Các chỉ số được tính:
    - Tổng số lượt đánh giá.
    - Số người dùng duy nhất.
    - Số phim được đánh giá.
    - Điểm đánh giá trung bình.
    - Phân phối điểm đánh giá.
    - Số lượt đánh giá theo tháng.
    """

    # Kiểm tra thư mục dữ liệu đầu vào.
    if not RATINGS_PATH.exists():
        raise FileNotFoundError(
            f"Không tìm thấy dữ liệu: {RATINGS_PATH}"
        )

    # Đọc cấu trúc Parquet, không nạp toàn bộ dữ liệu vào RAM.
    dataset = ds.dataset(
        str(RATINGS_PATH),
        format="parquet"
    )

    # Kiểm tra các cột cần thiết.
    required_columns = {
        "userId",
        "movieId",
        "rating",
        "timestamp"
    }

    actual_columns = set(dataset.schema.names)

    if not required_columns.issubset(actual_columns):
        raise ValueError(
            f"Thiếu cột dữ liệu. Schema hiện tại: {actual_columns}"
        )

    # Chỉ đọc 4 cột cần thiết cho Dashboard.
    scanner = dataset.scanner(
        columns=[
            "userId",
            "movieId",
            "rating",
            "timestamp"
        ],
        batch_size=250_000
    )

    # Các biến lưu kết quả thống kê.
    total_ratings = 0
    rating_sum = 0.0

    unique_users = set()
    unique_movies = set()

    rating_distribution = Counter()
    monthly_ratings = Counter()

    # ========================================================
    # 3. XỬ LÝ DỮ LIỆU THEO TỪNG BATCH
    # ========================================================

    for batch in scanner.to_batches():

        # Chuyển batch hiện tại thành DataFrame.
        df = batch.to_pandas()

        # Loại bỏ các dòng thiếu dữ liệu cần thiết.
        df = df.dropna(
            subset=[
                "userId",
                "movieId",
                "rating",
                "timestamp"
            ]
        )

        # Cập nhật tổng số lượt đánh giá.
        total_ratings += len(df)

        # Tính tổng điểm để tính trung bình chính xác.
        rating_sum += df["rating"].sum()

        # Thu thập ID người dùng và phim duy nhất.
        unique_users.update(df["userId"].unique())
        unique_movies.update(df["movieId"].unique())

        # Đếm số lượt đánh giá theo từng mức điểm.
        rating_distribution.update(
            df["rating"].value_counts().to_dict()
        )

        # Chuyển Unix timestamp thành tháng/năm.
        dates = pd.to_datetime(
            df["timestamp"],
            unit="s",
            utc=True
        )

        # Đếm số lượt đánh giá theo từng tháng.
        months = dates.dt.strftime("%Y-%m")

        monthly_ratings.update(
            months.value_counts().to_dict()
        )

    # ========================================================
    # 4. TỔNG HỢP KẾT QUẢ
    # ========================================================

    average_rating = (
        rating_sum / total_ratings
        if total_ratings > 0
        else 0
    )

    # Chuẩn hóa dữ liệu thành kiểu có thể lưu JSON.
    stats = {
        "total_ratings": total_ratings,
        "unique_users": len(unique_users),
        "unique_movies": len(unique_movies),
        "average_rating": round(average_rating, 4),

        "rating_distribution": {
            str(float(key)): int(value)
            for key, value in sorted(
                rating_distribution.items()
            )
        },

        "monthly_ratings": {
            str(key): int(value)
            for key, value in sorted(
                monthly_ratings.items()
            )
        }
    }

    return stats


# ============================================================
# 5. LƯU KẾT QUẢ THỐNG KÊ
# ============================================================

def save_dashboard_stats():
    """
    Gọi hàm tính toán thống kê và lưu kết quả thành JSON.
    """

    print("Bat dau tinh toan Dashboard...")

    stats = calculate_rating_stats()

    # Tạo thư mục assets nếu chưa tồn tại.
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Lưu kết quả dưới dạng JSON.
    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            stats,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nHoan thanh thong ke!")
    print(f"Tong luot danh gia: {stats['total_ratings']:,}")
    print(f"So nguoi dung: {stats['unique_users']:,}")
    print(f"So phim: {stats['unique_movies']:,}")
    print(f"Diem trung binh: {stats['average_rating']}")
    print(f"File ket qua: {OUTPUT_PATH}")


# ============================================================
# 6. ĐIỂM BẮT ĐẦU CHẠY CHƯƠNG TRÌNH
# ============================================================

if __name__ == "__main__":
    save_dashboard_stats()
