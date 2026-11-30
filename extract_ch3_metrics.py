import os
import sys
import tempfile

# 1. Tu dong nap bien moi truong Hadoop & Python ngay trong script
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] = r"C:\hadoop\bin;" + os.environ.get("PATH", "")
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, FloatType, LongType, StringType
from pyspark.sql.functions import col, desc, collect_list, slice as spark_slice, expr
from pyspark.ml.recommendation import ALS

# 2. Giam ap luc RAM & Paging File tren Windows (tranh loi DOS error 1455)
spark = (
    SparkSession.builder
    .appName("Top10_User471")
    .master("local[2]")
    .config("spark.driver.memory", "4g")
    .config("spark.sql.shuffle.partitions", "16")
    .config("spark.default.parallelism", "4")
    .config("spark.memory.fraction", "0.6")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("ERROR")

checkpoint_dir = os.path.join(tempfile.gettempdir(), "spark_als_checkpoints")
spark.sparkContext.setCheckpointDir(checkpoint_dir)

DATA_DIR = r"C:\Users\User\Downloads\ml-20m\ml-20m"

# 3. Khai bao Schema cung (tranh inferSchema doc file 20M dong 2 lan)
ratings_schema = StructType([
    StructField("userId", IntegerType(), True),
    StructField("movieId", IntegerType(), True),
    StructField("rating", FloatType(), True),
    StructField("timestamp", LongType(), True),
])
movies_schema = StructType([
    StructField("movieId", IntegerType(), True),
    StructField("title", StringType(), True),
    StructField("genres", StringType(), True),
])
tags_schema = StructType([
    StructField("userId", IntegerType(), True),
    StructField("movieId", IntegerType(), True),
    StructField("tag", StringType(), True),
    StructField("timestamp", LongType(), True),
])

ratings_raw = spark.read.csv(f"{DATA_DIR}/ratings.csv", header=True, schema=ratings_schema)
movies_raw = spark.read.csv(f"{DATA_DIR}/movies.csv", header=True, schema=movies_schema)
tags_raw = spark.read.csv(f"{DATA_DIR}/tags.csv", header=True, schema=tags_schema)

ratings_silver = (
    ratings_raw.dropna(subset=["userId", "movieId", "rating"])
    .filter((col("rating") >= 0.5) & (col("rating") <= 5.0))
    .dropDuplicates(["userId", "movieId"])
)
valid_users = ratings_silver.groupBy("userId").count().filter(col("count") >= 20).select("userId")
valid_movies = ratings_silver.groupBy("movieId").count().filter(col("count") >= 50).select("movieId")
ratings_gold = ratings_silver.join(valid_users, "userId").join(valid_movies, "movieId")

train_df, _ = ratings_gold.randomSplit([0.8, 0.2], seed=42)
train_df = train_df.cache()

# 4. Giu nguyen tham so ALS goc, them checkpointInterval=5 de tranh tran bo nho JVM
als = ALS(
    userCol="userId",
    itemCol="movieId",
    ratingCol="rating",
    rank=50,
    regParam=0.05,
    maxIter=15,
    checkpointInterval=5,
    coldStartStrategy="drop",
    seed=42,
)
model = als.fit(train_df)

# Tinh diem du doan cho userId = 471 bang Spark SQL thuan (khong dung Python Worker)
TARGET_USER = 471
user_vec = model.userFactors.filter(col("id") == TARGET_USER).collect()[0]["features"]
user_vec_literal = ", ".join([str(float(x)) for x in user_vec])

watched_movies = train_df.filter(col("userId") == TARGET_USER).select(col("movieId").alias("id"))
candidate_items = model.itemFactors.join(watched_movies, on="id", how="left_anti")

top10_df = (
    candidate_items
    .withColumn("u_vec", expr(f"array({user_vec_literal})"))
    .withColumn("pred_score", expr("aggregate(zip_with(u_vec, features, (x, y) -> x * y), 0D, (acc, x) -> acc + x)"))
    .select(col("id").alias("movieId"), "pred_score")
    .orderBy(desc("pred_score"))
    .limit(10)
)

top_tags = (
    tags_raw.groupBy("movieId", "tag").count()
    .orderBy(desc("count"))
    .groupBy("movieId")
    .agg(spark_slice(collect_list("tag"), 1, 3).alias("top_tags"))
)

results = (
    top10_df.join(movies_raw, "movieId")
    .join(top_tags, "movieId", "left")
    .orderBy(desc("pred_score"))
    .collect()
)

print(f"\n=== TOP-10 PHIM GOI Y CHO USER_ID = {TARGET_USER} ===")
for idx, r in enumerate(results, 1):
    tags_str = ", ".join(r["top_tags"]) if r["top_tags"] else "N/A"
    print(f"| {idx} | *{r['title']}* | `{r['genres']}` | `{r['pred_score']:.4f}` | {tags_str} |")

train_df.unpersist()
spark.stop()