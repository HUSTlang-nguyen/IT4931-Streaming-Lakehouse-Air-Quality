# Air Quality Lakehouse

Giám sát PM2.5/PM10 tại hai trạm ở Hà Nội bằng Kafka, Spark, Iceberg, Redis và Superset.

## Chạy dashboard

Trong PowerShell tại thư mục project, khi đã cài môi trường và có dữ liệu live:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Mở **[Environmental Intelligence](http://localhost:18088/superset/dashboard/hanoi-environmental-intelligence-live/)**.

Đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env`.

**Máy mới hoặc chưa có dữ liệu:** làm theo [hướng dẫn cài đặt và tạo demo](docs/reproducibility.md).

## Tài liệu

- [Cài đặt, tái lập và xử lý lỗi](docs/reproducibility.md)
- [Kiến trúc hệ thống](docs/architecture.md)
- [Báo cáo bài tập lớn](docs/final-report.md)
- [Các bài lab](labs/README.md)
