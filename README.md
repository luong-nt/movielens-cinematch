# 🎬 CineMatch — MovieLens 20M Recommender System

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Apache Spark](https://img.shields.io/badge/Apache%20Spark-PySpark%20%7C%20MLlib-E25A1C?style=flat&logo=apachespark&logoColor=white)](https://spark.apache.org/)
[![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Medallion%20Architecture-00ADD8?style=flat)](https://delta.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Interactive%20App-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)

Hệ thống gợi ý phim cá nhân hóa quy mô lớn trên tập dữ liệu **MovieLens 20M** (~20 triệu lượt đánh giá), xây dựng theo kiến trúc **Data Lakehouse (Medallion: Bronze – Silver – Gold)** kết hợp thuật toán **Alternating Least Squares (ALS)** của Apache Spark MLlib và giao diện web tương tác **Streamlit**.

---

## 📦 Nguồn dữ liệu (Dataset)

- **Bộ dữ liệu:** MovieLens 20M (`ml-20m`) — công bố bởi **GroupLens Research (University of Minnesota)**.
- **Trang chủ & Liên kết tải dữ liệu:** https://grouplens.org/datasets/movielens/20m/
- **Tệp nén trực tiếp:** `ml-20m.zip` (gồm `ratings.csv`, `movies.csv`, `tags.csv`, `links.csv`, `genome-scores.csv`, `genome-tags.csv`).
- **Thư mục lưu trữ trong dự án:** `data/raw/` (giải nén toàn bộ 6 tệp `.csv` vào thư mục này trước khi chạy notebook `01_bronze_ingestion.ipynb`).

---

## ✨ Key Results

| Metric | Value |
| :--- | :--- |
| Dataset size | 20,000,263 ratings (19,964,833 in Gold layer) |
| Unique users | 138,493 |
| Movies indexed | 27,278 catalog (15,451 in Gold layer) |
| ALS RMSE | **0.7857** |
| ALS MSE | **0.6173** |
| ALS MAE | **0.6074** |
| Baseline RMSE (global mean) | 1.0517 |
| RMSE improvement vs baseline | **25.29%** |
| Best rank | 20 |
| Best regParam | 0.05 |
| Best maxIter | 15 |
| Users served | 30,000 |

---

## 📌 1. Tổng quan & Quy mô dữ liệu (MovieLens 20M)

- **Nguồn dữ liệu:** GroupLens Research (University of Minnesota) — bộ dữ liệu `ml-20m` ([Tải trực tiếp tại GroupLens](https://grouplens.org/datasets/movielens/20m/)).
- **Dữ liệu nguyên bản (Raw / Bronze / Silver):**
  - **20.000.263** lượt đánh giá (`ratings.csv`, thang điểm `0.5` – `5.0` sao)
  - **138.493** người dùng duy nhất (mỗi người dùng có tối thiểu 20 lượt đánh giá)
  - **27.278** bộ phim trong danh mục (`movies.csv`), gồm **26.744** phim có phát sinh lượt đánh giá và **534** phim chỉ có dữ liệu gắn thẻ
  - **465.564** lượt gắn thẻ từ khóa (`tags.csv`) từ **7.801** người dùng trên **19.545** bộ phim
  - **Độ thưa ma trận thô (Sparsity):** `99,46%` (mật độ lấp đầy `0,54%`)
- **Dữ liệu huấn luyện tầng Gold (sau lọc nhiễu đuôi dài `user >= 15`, `movie >= 10`):**
  - **19.964.833** lượt đánh giá (giữ lại `99,82%` dữ liệu gốc)
  - **138.493** người dùng duy nhất (`100%`)
  - **15.451** bộ phim tiêu biểu (loại bỏ `11.293` phim ít tương tác, nâng mật độ ma trận gấp **1,73 lần** lên `0,93%`, giảm độ thưa còn `99,07%`)
- **Phân chia thực nghiệm (`80% / 20%`, `seed = 42`):**
  - **Tập huấn luyện (Train):** `15.972.885` bản ghi
  - **Tập kiểm thử (Test):** `3.991.948` bản ghi

---

## 🏗️ 2. Kiến trúc hệ thống (4 tầng Medallion & Serving)

    ┌─────────────────────────────────────────────────────────────────────────┐
    │                        RAW DATA (MovieLens 20M)                         │
    │     ratings.csv · movies.csv · tags.csv · links.csv · genome_*.csv      │
    └────────────────────────────────────┬────────────────────────────────────┘
                                         │ Explicit StructType + Audit Metadata
                                         ▼
    ┌─────────────────────────────────────────────────────────────────────────┐
    │ 1. BRONZE LAYER (data/delta/bronze/)                                    │
    │    Lưu nguyên trạng 6 bảng Delta (+ ingest_time, source_file, batch_id) │
    └────────────────────────────────────┬────────────────────────────────────┘
                                         │ Type Casting, Dedup, Regex, Genres
                                         ▼
    ┌─────────────────────────────────────────────────────────────────────────┐
    │ 2. SILVER LAYER (data/delta/silver/)                                    │
    │    ratings_clean · movies_clean (27.278 phim) · links_clean             │
    └────────────────────────────────────┬────────────────────────────────────┘
                                         │ Long-tail Filter + Feature Engineering
                                         ▼
    ┌─────────────────────────────────────────────────────────────────────────┐
    │ 3. GOLD LAYER (data/delta/gold/)                                        │
    │    gold_train_features_ml (19.964.833 ratings · 15.451 movies)          │
    └────────────────────────────────────┬────────────────────────────────────┘
                                         │ 80/20 Split → 3-Fold CV → ALSModel
                                         ▼
    ┌─────────────────────────────────────────────────────────────────────────┐
    │ 4. SERVING & WEB APP (app/)                                             │
    │    app/model/ + app/assets/*.json ──► Streamlit UI (app/app.py)         │
    └─────────────────────────────────────────────────────────────────────────┘

---

## 📂 3. Cấu trúc thư mục & Pipeline Notebooks

    movielens-cinematch/
    ├── notebooks/
    │   ├── 01_bronze_ingestion.ipynb       # Nạp 6 tệp CSV thô vào bảng Delta tầng Bronze
    │   ├── 02_silver_cleaning.ipynb        # Chuẩn hóa kiểu dữ liệu, khử trùng lặp, tách năm/thể loại
    │   ├── 03_eda_analysis.ipynb           # Phân tích khám phá dữ liệu (EDA) & trực quan hóa
    │   ├── 04_gold_features.ipynb          # Lọc nhiễu đuôi dài & tạo đặc trưng huấn luyện tầng Gold
    │   └── 05_als_training_eval.ipynb      # Tinh chỉnh 3-fold CV, huấn luyện ALS & xuất tạo tác Serving
    ├── data/
    │   └── delta/
    │       ├── bronze/                     # Bảng Delta dữ liệu thô nguyên bản
    │       ├── silver/                     # Bảng Delta đã làm sạch & chuẩn hóa
    │       └── gold/                       # Kho đặc trưng huấn luyện (gold_train_features_ml)
    ├── app/
    │   ├── app.py                          # Ứng dụng web gợi ý phim tương tác (Streamlit)
    │   ├── model/                          # Mô hình ALSModel tối ưu đã lưu
    │   └── assets/
    │       ├── model_info.json             # Thông số cấu hình & chỉ số đánh giá mô hình
    │       ├── movie_metadata.json         # Siêu dữ liệu toàn bộ danh mục 27.278 bộ phim
    │       ├── serving_recs.json           # Danh sách Top-10 gợi ý đã cắt ngưỡng [0.5, 5.0]
    │       └── user_history.json           # Lịch sử đánh giá của người dùng phục vụ tra cứu
    ├── requirements.txt
    └── README.md

| Giai đoạn | Notebook | Nhiệm vụ chính |
| :--- | :--- | :--- |
| **Ingestion** | `01_bronze_ingestion.ipynb` | Đọc dữ liệu thô với Explicit `StructType`, gắn siêu dữ liệu kiểm toán và ghi xuống định dạng Delta Lake. |
| **Cleaning** | `02_silver_cleaning.ipynb` | Khử trùng lặp theo `(userId, movieId)`, trích xuất năm phát hành bằng Regex và tách mảng thể loại `genres`. |
| **Analysis** | `03_eda_analysis.ipynb` | Phân tích phân phối điểm sao, quy luật đuôi dài (Long-tail) và xu hướng theo thể loại/thập kỷ. |
| **Feature Eng.** | `04_gold_features.ipynb` | Lọc ngưỡng tối thiểu (`user >= 15`, `movie >= 10`), tổng hợp đặc trưng hành vi và xuất bảng `gold_train_features_ml`. |
| **Modeling** | `05_als_training_eval.ipynb` | Chia `80/20`, chạy Grid Search 3-fold CV trên 8 tổ hợp tham số ALS, đánh giá Test và xuất tạo tác JSON/Model. |

---

## ⚙️ 4. Môi trường thực nghiệm & Cài đặt

### Cấu hình hệ thống
- **Phần cứng & HĐH:** Windows 11 (64-bit), CPU đa nhân (12 luồng), RAM 16 GB
- **Tài nguyên Spark:** Chế độ `local[*]`, `spark.driver.memory = 8g`
- **Công nghệ cốt lõi:** Python 3.13, Apache Spark (PySpark), Spark MLlib, Delta Lake, Java JDK 21, Streamlit

### Hướng dẫn chạy dự án
    # 1. Tạo và kích hoạt môi trường ảo
    python -m venv venv
    .\venv\Scripts\activate

    # 2. Cài đặt thư viện
    pip install -r requirements.txt

    # 3. Tải dữ liệu MovieLens 20M tại https://grouplens.org/datasets/movielens/20m/ và giải nén vào thư mục data/raw/
    #    Sau đó chạy tuần tự các notebook trong thư mục notebooks/ (từ 01 đến 05) để tạo Lakehouse & huấn luyện mô hình

    # 4. Khởi chạy giao diện web Streamlit
    streamlit run app/app.py

---

## 📊 5. Kết quả thực nghiệm & Đánh giá mô hình ALS

### Thiết lập huấn luyện
- **Tham số cố định:** `nonnegative=True`, `coldStartStrategy="drop"`.
- **Tinh chỉnh siêu tham số:** `ParamGridBuilder` + `CrossValidator` (`numFolds=3`, `parallelism=2`) trên **8 tổ hợp** (`rank ∈ {15, 20}`, `regParam ∈ {0.05, 0.10}`, `maxIter ∈ {10, 15}`) — tổng cộng **24 lượt huấn luyện CV** và **1 lượt refit** trên toàn bộ tập Train.

### Kết quả 3-Fold Cross-Validation (8 cấu hình)

| Tổ hợp | `rank` | `regParam` | `maxIter` | RMSE trung bình (3-fold CV) | Ghi chú |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Cấu hình 01 | 15 | 0.05 | 10 | 0.8097 | Hội tụ chưa tối đa ở 10 vòng lặp |
| Cấu hình 02 | 15 | 0.05 | 15 | 0.8021 | Tốt nhất trong nhóm `rank = 15` |
| Cấu hình 03 | 15 | 0.10 | 10 | 0.8195 | Sai số cao nhất do phạt chặt và ít vòng lặp |
| Cấu hình 04 | 15 | 0.10 | 15 | 0.8130 | Hệ số phạt lớn làm giảm độ phân hóa |
| Cấu hình 05 | 20 | 0.05 | 10 | 0.8089 | Không gian ẩn mở rộng nhưng chưa đủ vòng hội tụ |
| **Cấu hình 06** | **20** | **0.05** | **15** | **0.8006** | **Cấu hình tối ưu được lựa chọn** |
| Cấu hình 07 | 20 | 0.10 | 10 | 0.8177 | Hệ số phạt `0.10` kìm hãm không gian 20 chiều |
| Cấu hình 08 | 20 | 0.10 | 15 | 0.8116 | Cải thiện so với 10 vòng nhưng kém `regParam = 0.05` |

### Đánh giá độc lập trên tập kiểm thử (3.991.948 bản ghi)

| Mô hình | Cấu hình | RMSE | MSE | MAE | Cải thiện RMSE | Thời gian Train |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline (Global Mean)** | Điểm trung bình toàn cục | 1.0517 | 1.1061 | 0.8408 | — | — |
| **ALS tối ưu (Cấu hình 06)** | `rank=20, regParam=0.05, maxIter=15` | **0.7857** | **0.6173** | **0.6074** | **-25,29% (25,3%)** | **204,57 giây (~3,4 phút)** |
```[cite: 5]