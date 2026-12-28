# Runtime Spark và các chế độ chạy

Thư mục này build image `air-quality-runtime:3.5.6` dùng bởi `spark`, `processor` và `collector`. Trong Docker Compose, `processor` chạy Spark Structured Streaming liên tục, còn `spark` chạy job có điểm kết thúc. `collector` dùng cùng image để chạy CLI Python lấy dữ liệu OpenAQ.

## Các tệp trong thư mục

| Tệp | Vai trò |
| --- | --- |
| [Dockerfile](Dockerfile) | Dùng Python 3.11.13, cài OpenJDK 17, PySpark và package `air_quality`. `JAVA_HOME` trỏ tới Java đã cài theo kiến trúc container. |
| [download_jars.py](download_jars.py) | Tải JAR Iceberg 1.9.2, Spark Kafka 3.5.6 và các dependency Java đã pin. Kiểm SHA-256 từ lock trước khi đặt JAR vào thư mục PySpark. |
| [Lock Python](../../requirements/runtime-py311.lock) và [lock JAR](../../requirements/java-artifacts.lock.json) | Bản pin dependency cho image. JAR tải lúc build, nên job dùng lại JAR trong image khi chạy. |

Link cấu hình thực thi nằm ở [SparkSession](../../src/air_quality/processing/session.py) và [điểm vào Spark jobs](../../src/air_quality/processing/jobs.py). Mặc định, Spark dùng `local[2]` trên cùng máy. Container `spark` và `processor` có giới hạn 2 CPU và 2.800 MiB mỗi container.

## Luồng xử lý và nơi lưu

1. Spark đọc sự kiện qua `kafka:9092`. Nhánh lịch sử dùng micro-batch để cập nhật Bronze, Silver và Gold. Spark tra REST catalog ở `catalog:8181` và truy cập bucket qua `minio:9000`.
2. Nhánh serving tách riêng. Query dedup dùng watermark, ghi Parquet trung gian rồi query cửa sổ đọc phần đệm và ghi Redis. Mỗi query có checkpoint riêng.
3. `checkpoints/` trên host được gắn vào `/app/checkpoints`. `process --namespace live` mặc định dùng `checkpoints/spark/live`, cùng checkpoint với `processor` live. Khi chạy replay, dùng namespace, topic và checkpoint riêng. Dừng `processor` live trước khi chạy job Spark xử lý cùng namespace/checkpoint.
4. `model_data` gắn vào `/app/models` cho model và manifest. Các bảng dự báo và đánh giá lưu trong Iceberg. `artifacts/` giữ heartbeat và báo cáo của job.

## Build và kiểm tra

Từ Git root sau khi chuẩn bị `.env`, khởi động nhóm ingest để CLI sinh credential còn thiếu rồi build image:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
docker compose --env-file .env -f infra/compose.yaml --profile jobs build spark
```

Để kiểm phiên bản đang cài trong image mà không chạy pipeline:

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile jobs run --rm --no-deps spark java -version
docker compose --env-file .env -f infra/compose.yaml --profile jobs run --rm --no-deps spark python -c "import pyspark; print(pyspark.__version__)"
```

Kết quả mong đợi là Java 17 và PySpark 3.5.6. Phép kiểm `air_quality.cli smoke` ghi và đọc bảng riêng `lake.validation.smoke` để kiểm Spark, catalog và MinIO. Dành RAM cho JVM của job bằng cách dừng `processor` trước khi chạy smoke, train hoặc integration test. [Bằng chứng smoke](../../artifacts/reports/spark-smoke.json) · [Khôi phục lỗi build Java](../../artifacts/reports/java-runtime-build-recovery.md) · [Quy trình thu và xử lý](../../README.md#thu-và-xử-lý-dữ-liệu-thật).
