from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CheckRatingsSilver")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .getOrCreate()
)

path = "data/lakehouse/silver/ratings_clean"

ratings = spark.read.format("delta").load(path)

print("\n=== CAU TRUC BANG RATINGS_CLEAN ===")
ratings.printSchema()

print("\n=== 5 DONG DU LIEU MAU ===")
ratings.show(5, truncate=False)

print("\n=== TONG SO BAN GHI ===")
print(ratings.count())

spark.stop()
