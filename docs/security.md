# Bảo mật local

CLI start sinh khóa thiếu trong .env, giữ giá trị sẵn có, chmod 0600 trên macOS. Khi chọn trino, CLI chạy MinIO Client trong container tạm của project, tạo user đọc và gắn policy từ infra/minio/trino-readonly-policy.json. Không cấp root cho Trino. Không in toàn bộ compose config. S3 reader có quyền đọc cả warehouse, còn danh sách bảng truy vấn do infra/trino/rules.json giới hạn.

- S3 reader thực tế list/head thành công, thử PutObject vào prefix access-test với key ngẫu nhiên bị AccessDenied. Xem scripts/verify_access.py, nhánh verify_s3 cần chạy trong runtime Docker với TRINO_S3_USER và TRINO_S3_PASSWORD truyền qua môi trường.
- Trino analyst và airquality đọc được 1.200 hàng hourly của replay_mac01. Đọc Bronze và EXPLAIN INSERT đều bị từ chối. Chạy `AQ_REHEARSAL=replay_mac01 python scripts/verify_access.py` ở host khi BI hoạt động.
- Superset/SQLAlchemy cần đọc `system.metadata.table_comments` khi kiểm tra dataset. Rule chỉ cấp SELECT trên đúng bảng metadata này cho airquality và analyst; các bảng system khác vẫn theo default deny. Nếu API tạo dataset báo không tìm thấy daily dù Trino đọc được dữ liệu, kiểm log Superset tìm `PERMISSION_DENIED` trước khi kết luận mất bảng. [Bằng chứng sửa lỗi HTTP 422](../artifacts/reports/superset-metadata-permission-recovery.md).
- Sau provision, `python scripts/verify_dashboard.py` cấp Gamma và role AirQualityViewer trên các dataset project cho aq_viewer. Dashboard và 9 metadata chart trả 200, POST tạo database rỗng trả 403. Script cấp quyền cộng dồn cho dataset đã chọn, không tự thu hồi quyền cũ.
- Cổng host bind 127.0.0.1, Redis và PostgreSQL không publish. Redis chỉ dùng mạng nội bộ, không ACL riêng. Kafka PLAINTEXT, Trino dựa vào user client khai báo, REST catalog chưa có xác thực mạnh, không có TLS hoặc audit tập trung. Chỉ dùng demo local trên máy tin cậy.

Xem [bằng chứng](../artifacts/reports/security-tests.json). Không chia sẻ .env, logs thô, cookies, volume hoặc binary model.
