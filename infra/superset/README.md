# Superset và PostgreSQL metadata

Superset hiển thị **Chất lượng không khí Hà Nội**. Dataset của dashboard gửi SQL đến `trino:8080`. Trino đọc bảng Gold và các bảng kết quả ML hoặc telemetry có sẵn trong Iceberg. PostgreSQL lưu tài khoản, quyền, kết nối, dataset, chart và bố cục dashboard trong volume `postgres_data`.

## Các tệp trong thư mục

| Tệp | Vai trò |
| --- | --- |
| [Dockerfile](Dockerfile) | Dùng image Superset 4.1.2 đã pin digest, thêm driver PostgreSQL và Trino, sao chép cấu hình vào image rồi chạy dưới user `superset`. |
| [superset_config.py](superset_config.py) | Kết nối metadata DB tới `postgres:5432/superset` và đọc secret key từ môi trường. CSRF được bật cho ứng dụng. |
| [boot.py](boot.py) | Migrate metadata DB, tạo admin nếu username chưa tồn tại, đồng bộ quyền, rồi chạy Gunicorn trên `8088` với một worker và bốn thread. |
| [analyst.py](analyst.py) | Tạo hoặc lấy role `AirQualityViewer`, cấp quyền theo ID dataset thuộc kết nối `Air Quality Lakehouse` và tạo `aq_viewer` nếu chưa có. Script được [verify_dashboard.py](../../scripts/verify_dashboard.py) chạy trong container sau khi provision. |

Compose chờ PostgreSQL healthy trước khi khởi động Superset. Trang web từ Windows đi qua `127.0.0.1:18088`. Admin đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env`. Quy trình boot tái sử dụng tài khoản đang có trong PostgreSQL, nên chỉnh password trong `.env` không tự cập nhật tài khoản đã tồn tại.

## Khởi động và tạo dashboard

Từ Git root, bật nhóm BI. Nếu image đã được build, có thể thêm `--no-build` vào lệnh `start`. Sau khi Trino đọc được các bảng Gold của namespace, dùng `dashboard` để tạo hoặc cập nhật Superset:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
curl.exe -fsS http://127.0.0.1:18088/health
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Mở [dashboard live](http://127.0.0.1:18088/superset/dashboard/air-quality-hanoi/). Với dữ liệu replay, thay `live` bằng đúng namespace và mở URL lệnh in ra. Để demo bằng tài khoản chỉ xem, chạy `.venv/Scripts/python.exe scripts/verify_dashboard.py` sau khi tạo dashboard rồi đăng nhập `aq_viewer` với `AQ_VIEWER_PASSWORD` trong `.env`.

## Đọc dấu hiệu lỗi

- `/health` trả HTTP 200 xác nhận web Superset đã sẵn sàng. Muốn kiểm đường dữ liệu, mở chart hoặc truy vấn Gold qua Trino.
- Nếu chart báo thiếu bảng, chạy `SHOW TABLES FROM iceberg.live` qua CLI trước. Nếu bảng có nhưng Superset báo HTTP 422 lúc tạo dataset, kiểm quyền metadata Trino theo [báo cáo khôi phục](../../artifacts/reports/superset-metadata-permission-recovery.md).
- Nếu daemon chạy nhưng trình duyệt chưa vào được, xem `air_quality.cli status` và [hướng dẫn mở lại](../../README.md#mở-lại-dashboard). Dữ liệu ứng dụng vẫn phụ thuộc volume `postgres_data` khi khởi động lại.
