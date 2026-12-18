# Environmental Intelligence — dashboard tái lập theo namespace

Layout và CSS giữ phong cách dashboard nhóm đã kiểm tra trên Mac. Logic hiện ở [src/air_quality/intelligence.py](../../src/air_quality/intelligence.py); [scripts/intelligence.py](../../scripts/intelligence.py) chỉ gọi lại CLI. Mỗi namespace có dashboard/chart/dataset riêng, tìm theo tên trên Superset để chạy lại không phụ thuộc file ID local.

## Dùng dữ liệu đang có

Superset, Trino, MinIO và catalog cần đang chạy. Từ Git root trên Windows:

```powershell
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

URL live: http://localhost:18088/superset/dashboard/hanoi-environmental-intelligence-live/

Replay: thay live bằng namespace đã tạo, ví dụ `replay_demo_<run>`; dùng URL CLI in ra. Cùng namespace thì cập nhật dashboard, khác namespace thì tạo dashboard riêng. Giao diện cơ bản cũ còn ở `dashboard --style basic --namespace live`. Dashboard Mac cũ ở slug không có hậu tố namespace được giữ riêng.

## Dữ liệu và điều kiện

- Bắt buộc có schema và bảng hourly với hàng/mốc giờ. Chưa có thì CLI báo bước cần chạy trước khi ghi object Superset.
- Thời gian, số ô giờ, độ phủ và trạm lấy từ bảng hourly của namespace. Số ô giờ Gold bao gồm giờ thiếu; không gọi số đó là số event Bronze.
- KPI trạm/sensor chỉ đếm đối tượng có số đo hợp lệ. Registry có thể vẫn đủ 2 trạm/4 sensor trong khi một trạm toàn null; trường hợp đó có cảnh báo và tên trạm trong bảng giờ thiếu. Mất dữ liệu nguồn không được thay bằng 0 hoặc dữ liệu sinh. [Ví dụ điều tra ĐHBK](../../artifacts/reports/dashboard-station-audit.md).
- Có forecast_actual/backtest thì chọn model và issued_at mới nhất, lấy cùng cohort cho bounds/chart. Có model_metrics tương ứng thì thêm MAE/RMSE. Có operational thì thêm bảng dự báo đã phát hành. Thiếu ML thì ghi rõ trạng thái và vẫn có quan trắc.
- Có ops_metrics thì thêm telemetry. Giá trị backlog không có nghĩa với nguồn không phải Kafka vẫn giữ null/N/A.
- Namespace live ghi LIVE; namespace replay ghi REPLAY. Replay có thể từ archive công khai hoặc dữ liệu sinh, cần nêu nguồn khi bảo vệ.
- Không đọc monitoring.json/model ID/benchmark/recovery của snapshot Mac làm số liệu cho máy đang chạy. Những báo cáo trong [artifacts/reports](../../artifacts/README.md) là bằng chứng lịch sử độc lập.

Không cần tải model binary để chỉ xem forecast đã lưu trong Iceberg. Model binary cần khi train/predict, do pipeline quản lý riêng.

## Máy mới và kiểm tra

Làm theo [hướng dẫn tái lập, quy trình B](../../docs/reproducibility.md#b-máy-mới-tái-lập-demo-đầy-đủ-không-cần-openaq-key): khởi tạo → sinh replay riêng → process → train tùy chọn → mở BI → tạo dashboard. Không có dữ liệu/volumes trong Git và không tự có dashboard khi chỉ pull code.

Sau khi tạo dashboard, state nằm ở `artifacts/local/intelligence/<namespace>.json`. Đây là đầu ra để công cụ viewer/check đọc, không phải dependency tạo dashboard. Có thể tạo lại khi mất file.

```powershell
.venv/Scripts/python.exe scripts/verify_dashboard.py --state artifacts/local/intelligence/live.json
# Tùy chọn, sau khi cài Playwright vào .venv và có Chrome:
.venv/Scripts/python.exe scripts/check_intelligence.py --namespace live
```

Viewer là aq_viewer với AQ_VIEWER_PASSWORD trong .env. Ảnh mới theo namespace nằm ở output/playwright/intelligence-<namespace>.png. Script kiểm không ép số dòng, ngày tháng hoặc 17 chart của bộ replay_mac01. Kiểm API/browser thực tế chỉ thực hiện khi người dùng chủ động chạy các lệnh này.

## Cách đọc

Bộ lọc thời gian áp dụng phần quan trắc và chất lượng. Trạm còn lọc MAE/RMSE; hai biểu đồ PM cố định giữ từng chất để so sánh. Forecast backtest có khoảng test riêng để không lẫn với operational. Telemetry không bị lọc theo sensor. KPI ô giờ Gold là toàn namespace tại lúc tạo dashboard; chạy lại dashboard để cập nhật phần Markdown đó sau ingest mới.

Đơn vị PM là µg/m³. Không chuyển thành AQI hoặc diễn giải hai trạm thành toàn Hà Nội. RF cần so persistence trên cùng tập test; metric diễn tập không chứng minh accuracy nguồn thật.
