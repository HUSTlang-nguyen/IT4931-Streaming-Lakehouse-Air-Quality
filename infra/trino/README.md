# Trino và đường truy vấn SQL

Trino 476 nhận SQL từ Superset và CLI. Connector Iceberg tra REST catalog để tìm bảng rồi đọc các object của bảng trên MinIO qua S3 API. Spark và Trino truy cập cùng warehouse, nên Superset có thể truy vấn dữ liệu Spark đã commit.

## Các tệp trong thư mục

| Tệp | Vai trò |
| --- | --- |
| [config.properties](config.properties) | Chạy coordinator và cho phép cùng node thực thi query. HTTP nội bộ ở `8080`. Giới hạn bộ nhớ query và giới hạn mỗi node đều là `512MB`. |
| [jvm.config](jvm.config) | JVM dùng heap tối đa `1G`, G1GC và thoát khi hết bộ nhớ. Đây là giới hạn heap, còn Compose giới hạn cả container ở 1.600 MiB. |
| [access-control.properties](access-control.properties) | Bật kiểm soát truy cập dạng file và trỏ tới `/etc/trino/rules.json`. |
| [rules.json](rules.json) | Tài khoản `airquality` và `analyst` có quyền đọc các bảng phục vụ trong `live` hoặc `replay_*` theo danh sách cho phép. `airquality` còn đọc được bảng kiểm chứng `validation.smoke` và các schema `experiment_*`. |
| [catalog/](catalog/README.md) | Cấu hình connector Iceberg, địa chỉ REST catalog, MinIO và credential S3. |

Khi đọc dashboard, Trino dùng `TRINO_S3_USER` và `TRINO_S3_PASSWORD` để đọc object. `rules.json` kiểm quyền ở lớp SQL. Ví dụ user được cấp `SELECT` trên `hourly` nhưng `Bronze` nằm ngoài danh sách bảng được phép đọc. Tên user do client khai báo trong stack demo local. [Kiểm chứng bảo mật](../../docs/security.md).

## Kết nối và kiểm tra

Superset gọi `trino:8080` trong mạng Compose. CLI chạy trên Windows gọi `127.0.0.1:18080`. Bật nhóm BI qua `air_quality.cli start --services minio catalog postgres trino superset` để CLI chuẩn bị tài khoản đọc MinIO trước.

```powershell
.venv/Scripts/python.exe -m air_quality.cli query "SHOW SCHEMAS FROM iceberg"
.venv/Scripts/python.exe -m air_quality.cli query "SHOW TABLES FROM iceberg.live"
.venv/Scripts/python.exe -m air_quality.cli query "SELECT sensor_id, count(value) AS valid_hours FROM iceberg.live.hourly GROUP BY sensor_id ORDER BY sensor_id"
```

Lệnh đầu kiểm kết nối và danh sách schema, lệnh thứ hai kiểm các bảng đã tạo, lệnh cuối kiểm Trino thực sự đọc dữ liệu Gold. Khi dùng replay, thay `live` bằng namespace đã ghi. Nếu query thấy bảng nhưng Superset báo lỗi khi tạo dataset, kiểm quyền `SELECT` trên `system.metadata.table_comments`, do Superset đọc thêm metadata lúc kiểm tra schema. [Báo cáo lỗi metadata đã xử lý](../../artifacts/reports/superset-metadata-permission-recovery.md).
