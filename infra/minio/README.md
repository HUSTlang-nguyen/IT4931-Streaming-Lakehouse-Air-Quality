# MinIO và kho object của Iceberg

MinIO cung cấp S3 API cục bộ cho bucket `warehouse`. Spark và REST catalog ghi tệp dữ liệu, metadata Iceberg vào bucket. Trino đọc cùng các object sau khi xác định bảng qua REST catalog. Compose gắn `minio_data` vào `/data`, còn SQLite lưu đăng ký bảng nằm trong `catalog_data` của dịch vụ catalog. Khi chuyển máy hoặc phục hồi, cần giữ hai phần này nhất quán.

## Các tệp trong thư mục

| Tệp | Vai trò |
| --- | --- |
| [Dockerfile](Dockerfile) | Build MinIO server và MinIO Client (`mc`) trong stage Go 1.24.9. Stage cuối giữ binary, LICENSE và Python cho healthcheck. Server chạy với UID `10001`. |
| [provision_access.py](provision_access.py) | Tạo tài khoản đọc S3 cho Trino nếu tài khoản chưa có, rồi gắn policy `aq-reader-v1`. CLI `start` chạy script trong container tạm khi chọn Trino. |
| [trino-readonly-policy.json](trino-readonly-policy.json) | Cho tài khoản đọc vị trí bucket, liệt kê bucket và đọc object trong `warehouse`. Quyền lọc theo bảng SQL nằm ở [luật của Trino](../trino/rules.json). |

Image server được build từ source của release [RELEASE.2025-10-15T17-29-55Z](https://github.com/minio/minio/releases/tag/RELEASE.2025-10-15T17-29-55Z), commit `9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a`. `mc` pin riêng ở `cf909e1063a9`. Lượt khảo sát cũ gặp lỗi 401 ở các image thử trên registry nên nhóm dùng build từ commit. Nếu `minio --version` in `DEVELOPMENT.GOGET`, xem commit pin trong Dockerfile để xác định source. Go chạy trong stage build nên máy host chỉ cần Docker. [Báo cáo build](../../artifacts/reports/minio-source-build.md).

## Kết nối và phân quyền

- Spark, REST catalog và Trino gọi `http://minio:9000` qua mạng Compose. Trên Windows, API là `http://127.0.0.1:19000` và Console là `http://127.0.0.1:19001`.
- CLI nạp `MINIO_ROOT_USER` và `MINIO_ROOT_PASSWORD` từ `.env` cho dịch vụ và các bước khởi tạo. Spark tạo bucket khi job đầu tiên cần ghi và bucket chưa tồn tại.
- Trino dùng `TRINO_S3_USER` và `TRINO_S3_PASSWORD`. Script dùng quyền admin MinIO để cấp policy rồi để Trino đọc bằng tài khoản riêng. Nếu các volume đã tồn tại, giữ credential đang dùng trong `.env`.

## Khởi chạy và kiểm tra

Từ Git root, chạy `start --services minio` khi chỉ cần kiểm MinIO. Khi dùng Trino, chạy lệnh mở nhóm BI trong [README chính](../../README.md#mở-lại-dashboard) để CLI cấp quyền đọc trước.

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio
curl.exe -fsS -o NUL -w 'MinIO HTTP %{http_code}\n' http://127.0.0.1:19000/minio/health/live
```

Health endpoint trả HTTP 200 khi MinIO sẵn sàng. Sau khi đã có bảng Gold, xác minh đường đọc đầy đủ bằng một truy vấn Trino trên `iceberg.live.hourly`. Nếu Trino báo `AccessDenied`, kiểm tài khoản đọc đã được provision và giữ file `.env` khớp với volume. [Kiểm chứng quyền S3](../../docs/security.md) · [Kiểm chứng Spark ghi và Trino đọc](../../artifacts/reports/spark-smoke.json).
