Đây là sơ đồ kiến trúc phân tán khép kín của hệ thống gồm 5 tầng:
Tầng Ingestion sử dụng Python Collector với rate-limiter SQLite bền vững, ghi file raw xuống đĩa trước khi gửi mạng.
Tầng Message Queue sử dụng Apache Kafka 3.9.1 với 2 partitions, retention 720 giờ.
Tầng Compute là Apache Spark 3.5.6 Structured Streaming chạy trong Docker Python 3.11, biến đổi vi-lô an toàn.
Tầng Lưu trữ cốt lõi là Apache Iceberg 1.9.2 kết hợp MinIO S3 và Iceberg REST Catalog chạy SQLite WAL mode, tách biệt hoàn toàn giữa lưu trữ và tính toán.
Cuối cùng, Trino 476 đóng vai trò Query Engine truy vấn trực tiếp Parquet files trên MinIO mà không cần nạp vào relational database, phục vụ cho Dashboard 8 biểu đồ Superset và mô hình Spark MLlib.