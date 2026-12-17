# Superset HTTP 422 khi tạo dataset daily — 17/12/2026

## Nguyên nhân

Source trước sửa: main `a091e57`. Superset POST `/api/v1/dataset/` báo bảng `iceberg.live.daily` không tìm thấy. Kiểm tra trực tiếp bằng Trino cho thấy bảng tồn tại và có 32 hàng.

Log Superset và phép gọi SQLAlchemy `inspect(engine).get_table_comment('daily', schema='live')` cùng báo `PERMISSION_DENIED: Cannot select from table system.metadata.table_comments`. Superset thực hiện reflection để kiểm tra bảng và lấy comment. Rule đọc Gold hiện tại đủ cho query dữ liệu nhưng thiếu quyền đọc metadata này; Superset trả thông báo không tìm thấy bảng gây hiểu nhầm.

Đây là lỗi cấu hình quyền Trino trong repository, không phải lỗi trình duyệt, cài Python hoặc mất bảng daily. Processor đã xử lý dữ liệu rồi dừng; lần sửa này giữ nguyên trạng thái ingest.

## Bản sửa

Thêm một rule trước default deny trong `infra/trino/rules.json`: user `airquality|analyst`, catalog `system`, schema `metadata`, table `table_comments`, privileges `[SELECT]`. Khởi động lại riêng Trino để nạp rule. Giữ các giới hạn đọc Gold, chặn Bronze và catalog read-only.

```powershell
docker compose --env-file .env -f infra/compose.yaml restart trino
.venv/Scripts/python.exe -m air_quality.cli dashboard
.venv/Scripts/python.exe scripts/verify_dashboard.py
```

## Kết quả thực tế

- Reflection comment của daily trả `{'text': None}` thành công; bảng chưa có comment là trạng thái hợp lệ.
- Dashboard tạo thành công tại `/superset/dashboard/air-quality-hanoi/`, ID 1; 6 chart và 4 dataset (hourly_local, daily, freshness_status, health).
- Viewer đọc dashboard và metadata cả 6 chart HTTP 200; thử tạo database rỗng HTTP 403.
- API dữ liệu được kiểm tra bằng viewer, lấy trường/cột/metric/filter từ params của từng chart. Cả 6 yêu cầu HTTP 200, số hàng lần lượt 336, 336, 4, 4, 32, 12. Đây là kiểm tra API dữ liệu, chưa phải kiểm ảnh render trong browser.
- Cả user airquality và analyst đọc được comment daily; đọc `iceberg.live.bronze` và `system.runtime.queries` vẫn bị Access Denied.
- Unit tests: 29 passed (0,41s). Kiểm repository: 190 file, syntax/TOML/links/secret/diff pass; xem STEP-026.

Không có model_metrics/forecast_actual trong namespace live ở mốc này nên dashboard chỉ có phần quan trắc và Pipeline Health. Không dùng dữ liệu sinh để thay vào live, không chạy lại train, không thay đổi volumes. Bản export Windows được giữ riêng ở `artifacts/local/dashboard-generated-windows`, giữ nguyên export đã version control của nhóm.
