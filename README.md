# CineMatch — Movie Recommendation System (Apache Spark, Delta Lake & ALS)

Hệ thống gợi ý phim cá nhân hóa quy mô lớn trên tập dữ liệu **MovieLens 20M**, xây dựng theo kiến trúc **Data Lakehouse (Medallion: Bronze – Silver – Gold)** kết hợp **Apache Spark MLlib (Alternating Least Squares)** và ứng dụng web tương tác **Streamlit**.

---

## 1. Tổng quan & Quy mô dữ liệu (MovieLens 20M)

* **Nguồn dữ liệu:** GroupLens Research (University of Minnesota) — bộ dữ liệu `ml-20m`.
* **Quy mô dữ liệu thô (Raw / Bronze / Silver):**
  * **20.000.263** lượt đánh giá (`ratings.csv`, thang điểm `0.5` – `5.0` sao)
  * **138.493** người dùng duy nhất (mỗi người dùng có tối thiểu 20 lượt đánh giá)
  * **27.278** bộ phim trong danh mục (`movies.csv`), trong đó **26.744** phim có phát sinh lượt đánh giá và **534** phim chỉ có dữ liệu gắn thẻ
  * **465.564** lượt gắn thẻ từ khóa (`tags.csv`) từ **7.801** người dùng trên **19.545** bộ phim
  * **Độ thưa ma trận thô (Sparsity):** `99,46%` (mật độ lấp đầy `0,54%`)
* **Quy mô sau lọc nhiễu đuôi dài tại tầng Gold (`min_user_ratings = 15`, `min_movie_ratings = 10`):**
  * **19.964.833** lượt đánh giá (giữ lại `99,82%` dữ liệu gốc)
  * **138.493** người dùng duy nhất (`100%`)
  * **15.451** bộ phim tiêu biểu (loại bỏ `11.293` phim ít tương tác, nâng mật độ ma trận gấp **1,73 lần** lên `0,93%`, giảm độ thưa còn `99,07%`)
* **Phân chia tập thực nghiệm (`80% / 20%`, `seed = 42`):**
  * **Tập huấn luyện (Train):** `15.972.885` bản ghi
  * **Tập kiểm thử (Test):** `3.991.948` bản ghi

---

## 2. Kiến trúc hệ thống (4 tầng chức năng)

    [Raw CSV (MovieLens 20M)]
              │
              ▼  (Explicit StructType Schema + Audit Metadata)
    ┌─────────────────────────┐
    │  1. BRONZE LAYER        │  Lưu nguyên trạng 6 bảng Delta (+ ingest_time, source_file, batch_id)
    └─────────┬───────────────┘
              │  (Type Casting, Deduplication Window, Regex Title/Year, Genres Array)
              ▼
    ┌─────────────────────────┐
    │  2. SILVER LAYER        │  ratings_clean, movies_clean (27.278 phim), links_clean
    └─────────┬───────────────┘
              │  (Long-tail Filter: user >= 15, movie >= 10 + Behavioral Features)
              ▼
    ┌─────────────────────────┐
    │  3. GOLD LAYER          │  gold_train_features_ml (19.964.833 ratings, 15.451 movies)
    └─────────┬───────────────┘
              │  (80/20 Split → 3-Fold Cross-Validation Grid Search → Spark MLlib ALS)
              ▼
    ┌─────────────────────────┐
    │  4. SERVING & WEB APP   │  app/model/ + app/assets/*.json → Streamlit UI (app/app.py)
    └─────────────────────────┘

---

## 3. Cấu trúc thư mục dự án

    movielens-cinematch/
    ├── notebooks/
    │   ├── 01_bronze_ingestion.ipynb       # Nạp dữ liệu thô CSV vào bảng Delta tầng Bronze
    │   ├── 02_silver_cleaning.ipynb        # Làm sạch, khử trùng lặp, chuẩn hóa tầng Silver
    │   ├── 03_eda_analysis.ipynb           # Phân tích khám phá dữ liệu (EDA)
    │   ├── 04_gold_features.ipynb          # Lọc nhiễu đuôi dài & tạo đặc trưng tầng Gold
    │   └── 05_als_training_eval.ipynb      # Tinh chỉnh 3-fold CV, huấn luyện ALS & xuất tạo tác
    ├── data/
    │   └── delta/
    │       ├── bronze/                     # Bảng Delta dữ liệu thô nguyên bản
    │       ├── silver/                     # Bảng Delta đã làm sạch & chuẩn hóa
    │       └── gold/                       # Kho đặc trưng huấn luyện (gold_train_features_ml)
    ├── app/
    │   ├── app.py                          # Giao diện web gợi ý phim tương tác (Streamlit)
    │   ├── model/                          # Mô hình ALSModel tối ưu đã lưu
    │   └── assets/
    │       ├── model_info.json             # Thông số cấu hình & chỉ số đánh giá mô hình
    │       ├── movie_metadata.json         # Siêu dữ liệu toàn bộ danh mục 27.278 bộ phim
    │       ├── serving_recs.json           # Danh sách Top-10 gợi ý đã cắt ngưỡng [0.5, 5.0]
    │       └── user_history.json           # Lịch sử đánh giá của người dùng phục vụ tra cứu
    ├── requirements.txt
    └── README.md

---

## 4. Môi trường thực nghiệm & Cài đặt

### Thông số môi trường
* **Hệ điều hành & Phần cứng:** Windows 11 (64-bit), CPU đa nhân (12 luồng), RAM 16 GB
* **Tài nguyên Spark:** Chế độ `local[*]`, `spark.driver.memory = 8g`
* **Nền tảng phần mềm:** Python 3.13, Apache Spark (PySpark), Spark MLlib, Delta Lake, Java JDK 21, Streamlit

### Hướng dẫn cài đặt và chạy
    # 1. Tạo và kích hoạt môi trường ảo
    python -m venv venv
    .\venv\Scripts\activate

    # 2. Cài đặt các thư viện phụ thuộc
    pip install -r requirements.txt

    # 3. Chạy tuần tự các notebook trong thư mục notebooks/ (từ 01 đến 05) để khởi tạo Lakehouse & huấn luyện mô hình

    # 4. Khởi chạy ứng dụng web Streamlit
    streamlit run app/app.py

---

## 5. Kết quả thực nghiệm & Đánh giá mô hình ALS

### Thiết lập huấn luyện
* **Ràng buộc & Xử lý Cold-Start:** `nonnegative=True`, `coldStartStrategy="drop"`.
* **Tinh chỉnh siêu tham số:** `ParamGridBuilder` + `CrossValidator` (`numFolds=3`, `parallelism=2`) trên **8 tổ hợp** (`rank ∈ {15, 20}`, `regParam ∈ {0.05, 0.10}`, `maxIter ∈ {10, 15}`) — tổng cộng **24 lượt huấn luyện CV** và **1 lượt refit** trên toàn bộ tập Train.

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