# Catalog Iceberg trong Trino

[iceberg.properties](iceberg.properties) tạo catalog tên `iceberg` ở phía Trino. Ví dụ `iceberg.live.hourly` gồm catalog `iceberg`, schema `live` và bảng `hourly`. Spark đặt tên catalog là `lake`, nên `lake.live.hourly` ở Spark và `iceberg.live.hourly` ở Trino trỏ tới cùng bảng khi hai bên dùng chung REST catalog.

## Cách Trino đọc một bảng

| Cấu hình trong `iceberg.properties` | Vai trò |
| --- | --- |
| `connector.name=iceberg` | Chọn connector Iceberg cho catalog này. |
| `iceberg.catalog.type=rest` và `iceberg.rest-catalog.uri` | Tra tên bảng và metadata qua REST catalog ở `http://catalog:8181`. |
| `iceberg.rest-catalog.warehouse` | Dùng warehouse `s3://warehouse/`, cùng warehouse với Spark. |
| `fs.native-s3.enabled`, `s3.endpoint` và `s3.path-style-access` | Đọc các tệp qua S3 API cục bộ tại `http://minio:9000`. |
| `iceberg.rest-catalog.vended-credentials-enabled=false` | Trino lấy credential đọc từ biến môi trường ở container. CLI `start` provision tài khoản này trong MinIO. |
| `iceberg.rest-catalog.view-endpoints-enabled=false` | Giữ chế độ bảng do backend REST 1.6.0 và Trino 476 không tương thích ở endpoint view. Dataset SQL của Superset vẫn dùng các bảng Iceberg. |

Compose gắn thư mục này vào `/etc/trino/catalog` ở chế độ chỉ đọc. Bộ nạp catalog của Trino 476 đọc các tệp `.properties`. [Mã bộ nạp catalog của Trino 476](https://github.com/trinodb/trino/blob/476/core/trino-main/src/main/java/io/trino/connector/StaticCatalogManager.java).

Nếu đã thấy schema nhưng `SELECT` báo lỗi đọc object, kiểm đường kết nối MinIO và policy tài khoản đọc. Nếu có schema nhưng chưa có bảng `hourly`, kiểm job Spark đã ghi dữ liệu vào đúng namespace. [Lệnh kiểm tra Trino](../README.md#kết-nối-và-kiểm-tra) · [Cấu hình MinIO](../../minio/README.md).
