# Hạ tầng Docker Compose

[compose.yaml](compose.yaml) định nghĩa project Docker `air-quality-lakehouse`. Collector gửi sự kiện vào Kafka. Spark đọc Kafka, ghi bảng Iceberg trên MinIO và tính cửa sổ cho Redis. Trino tra cùng REST catalog với Spark để đọc bảng Iceberg. Superset gửi SQL sang Trino và lưu cấu hình giao diện trong PostgreSQL.

## Tài liệu theo thư mục

| Thư mục | Nội dung |
| --- | --- |
| [MinIO](minio/README.md) | Image build từ source, bucket `warehouse`, volume và tài khoản chỉ đọc cho Trino. |
| [Spark](spark/README.md) | Image Python/Java, JAR đã pin, processor chạy nền, Spark job và checkpoint. |
| [Trino](trino/README.md) | Máy truy vấn SQL, cấu hình bộ nhớ, quyền truy cập và kiểm tra từ CLI. |
| [Catalog của Trino](trino/catalog/README.md) | Cách Trino tìm metadata Iceberg rồi đọc object từ MinIO. |
| [Superset](superset/README.md) | Image BI, quy trình khởi tạo, PostgreSQL metadata và quyền viewer. |
| [Kubernetes](k8s/README.md) | Cụm kind trên Windows, PVC, bootstrap và mở dashboard. |

Kafka, Redis, PostgreSQL, `catalog` và `catalog-init` được cấu hình trực tiếp trong Compose. Project không có Dockerfile riêng cho các dịch vụ này.

## Dịch vụ, profile và thứ tự khởi động

- Nhóm ingest gồm Kafka, MinIO, REST catalog và Redis. `catalog-init` chuẩn bị quyền của thư mục `/catalog` cho UID `1000`, rồi thoát. `Exited (0)` cho dịch vụ này là trạng thái hoàn tất bình thường.
- `collector` và `processor` thuộc profile `pipeline`. Collector chờ Kafka healthy. Processor chờ Kafka và MinIO healthy, sau đó kiểm HTTP catalog trước khi truy cập bucket.
- `spark` thuộc profile `jobs`. Đây là runtime cho job theo lần gọi như `process`, `train`, `predict`, smoke test hoặc integration test. Job và `processor` dùng chung image.
- Nhóm BI gồm MinIO, REST catalog, PostgreSQL, Trino và Superset. Superset chờ PostgreSQL healthy. Lệnh `start` có chọn Trino sẽ chuẩn bị tài khoản đọc MinIO trước khi mở BI.

Kafka dùng một node KRaft kiêm broker/controller, mặc định hai partition và lưu log 720 giờ. Redis giữ cửa sổ serving theo key, lưu AOF trong volume `redis_data` và có TTL mặc định 48 giờ. REST catalog dùng JdbcCatalog trên SQLite với WAL và `busy_timeout` 30 giây. PostgreSQL là cơ sở dữ liệu metadata của Superset.

## Mạng và cổng

Container gọi nhau bằng tên dịch vụ và cổng nội bộ. Cổng publish ra Windows chỉ bind trên `127.0.0.1`.

| Dịch vụ | Trong Compose | Từ Windows |
| --- | --- | --- |
| Kafka | `kafka:9092` | `localhost:19092` |
| MinIO | `minio:9000`, Console `9001` | `127.0.0.1:19000`, Console `19001` |
| REST catalog | `catalog:8181` | `127.0.0.1:18181` |
| Trino | `trino:8080` | `127.0.0.1:18080` |
| Superset | `superset:8088` | `127.0.0.1:18088` |
| Redis và PostgreSQL | `redis:6379`, `postgres:5432` | Chỉ dùng mạng Compose |

## Dữ liệu nằm ở đâu?

| Volume hoặc thư mục | Dữ liệu |
| --- | --- |
| `kafka_data` | Log Kafka còn trong kỳ retention. |
| `minio_data` và `catalog_data` | Object trong bucket `warehouse` và cơ sở dữ liệu SQLite đăng ký bảng. Cần giữ cả hai để tiếp tục mở đúng bảng. |
| `postgres_data` | User, quyền, kết nối, dataset, chart và dashboard Superset. |
| `redis_data` | AOF Redis của nhánh phục vụ nhanh. |
| `collector_state` | Tiến độ thu trang OpenAQ của Collector chạy trong container. |
| `data/` và `checkpoints/` | Archive OpenAQ trên máy host, checkpoint Spark và Parquet trung gian cho nhánh Redis. |
| `model_data` | Mô hình Spark MLlib và manifest. |

## Mở, kiểm tra và dừng

Chạy từ Git root theo [hướng dẫn cài đặt](../README.md#chuẩn-bị-môi-trường). Chọn nhóm ingest để thu/xử lý hoặc nhóm BI để đọc dữ liệu hiện có:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
# Hoặc bật nhóm BI khi đã có các bảng Gold.
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
```

`start` bổ sung credential còn trống trong `.env`. Dùng `--no-build` khi muốn dùng lại image đã build. Active services của hai lệnh có thể chạy cùng nhau nếu máy đủ RAM. Trên máy ít RAM, dừng `processor` trước khi chạy job Spark riêng hoặc chuyển sang BI.

```powershell
.venv/Scripts/python.exe -m air_quality.cli status
docker compose --env-file .env -f infra/compose.yaml --profile '*' config --quiet
curl.exe -fsS http://127.0.0.1:18181/v1/config
.venv/Scripts/python.exe -m air_quality.cli stop
```

`config --quiet` kiểm tra cú pháp và giá trị bắt buộc mà không in cấu hình đã nội suy. `stop` giữ volume và checkpoint cho lần chạy tiếp. Khi xử lý sự cố, tránh `down -v` hoặc `prune` vì các lệnh dọn dẹp có thể xóa trạng thái cần để phục hồi.

## Compose dùng để thử phục hồi

[compose.recovery.yaml](compose.recovery.yaml) là cấu hình bổ sung dành cho [script thử phục hồi](../scripts/recovery_exercise.py). Script tạo tên project ngẫu nhiên, chạy nhóm Kafka/MinIO/catalog với cổng publish đã gỡ, dùng topic và namespace riêng, cùng volume riêng cho checkpoint và báo cáo thử nghiệm. Nó chủ động gửi `SIGKILL` rồi khởi động lại dịch vụ thử và đo thời gian đến lần commit tiếp theo. Dùng `compose.yaml` cho vận hành bình thường. [Phạm vi và kết quả đã đo](../artifacts/reports/fault-tolerance.md).

[Kiến trúc hệ thống](../docs/architecture.md) · [Bảo mật local](../docs/security.md) · [Hướng dẫn chạy và xử lý lỗi](../README.md)
