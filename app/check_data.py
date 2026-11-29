from pyspark.sql import SparkSession
from pyspark.sql.functions import col, countDistinct, min, max, avg

# 1. Khởi tạo SparkSession
spark = SparkSession.builder \
    .appName("MovieLens20M_Inspection") \
    .master("local[*]") \
    .getOrCreate()

# Tắt log INFO/WARN để output trên Terminal sạch đẹp khi chụp ảnh
spark.sparkContext.setLogLevel("ERROR")

# 2. Đường dẫn tới thư mục chứa các file CSV bạn đã giải nén (sửa lại cho đúng đường dẫn trên máy bạn)
DATA_DIR = r"C:\Users\User\Downloads\ml-20m\ml-20m"

ratings = spark.read.csv(f"{DATA_DIR}/ratings.csv", header=True, inferSchema=True)
movies  = spark.read.csv(f"{DATA_DIR}/movies.csv",  header=True, inferSchema=True)
tags    = spark.read.csv(f"{DATA_DIR}/tags.csv",    header=True, inferSchema=True)

# ==============================================================================
# PHẦN 1: CHỤP MÀN HÌNH LÀM HÌNH 2.2 (SCHEMA & DỮ LIỆU MẪU)
# ==============================================================================
print("\n" + "="*60)
print("1. SCHEMA & DU LIEU MAU - BANG RATINGS")
print("="*60)
ratings.printSchema()
ratings.show(5, truncate=False)

print("\n" + "="*60)
print("2. SCHEMA & DU LIEU MAU - BANG MOVIES")
print("="*60)
movies.printSchema()
movies.show(5, truncate=False)

print("\n" + "="*60)
print("3. SCHEMA & DU LIEU MAU - BANG TAGS")
print("="*60)
tags.printSchema()
tags.show(5, truncate=False)

# ==============================================================================
# PHẦN 2: CHỤP MÀN HÌNH LÀM HÌNH 2.3 (THỐNG KÊ SỐ LƯỢNG BẢN GHI THÔ)
# ==============================================================================
print("\n" + "="*60)
print("4. THONG KE SO LUONG BAN GHI THO (MOVIELENS 20M)")
print("="*60)

n_ratings = ratings.count()
n_movies  = movies.count()
n_tags    = tags.count()

n_users_rating  = ratings.select(countDistinct("userId")).collect()[0][0]
n_movies_rating = ratings.select(countDistinct("movieId")).collect()[0][0]
n_users_tag     = tags.select(countDistinct("userId")).collect()[0][0]
n_movies_tag    = tags.select(countDistinct("movieId")).collect()[0][0]

sparsity = (1.0 - (n_ratings / (n_users_rating * n_movies_rating))) * 100

print(f"- Tong so dong bang Ratings      : {n_ratings:,}")
print(f"- Tong so dong bang Movies       : {n_movies:,}")
print(f"- Tong so dong bang Tags         : {n_tags:,}")
print(f"- So nguoi dung duy nhat (Rating): {n_users_rating:,}")
print(f"- So phim duoc danh gia (Rating) : {n_movies_rating:,}")
print(f"- So nguoi dung gan the (Tags)   : {n_users_tag:,}")
print(f"- So phim duoc gan the (Tags)    : {n_movies_tag:,}")
print(f"- Do thua ma tran User-Item      : {sparsity:.4f}%")

spark.stop()