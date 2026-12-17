# Hanoi Air Quality — Environmental Intelligence

Dashboard Superset 4.1.2 độc lập, dùng các dataset replay đã cấp cho aq_viewer. Cấu hình chart, layout, bộ lọc và màu nằm trong [script provision](../../scripts/intelligence.py), CSS ở [style.css](style.css). Dashboard gốc và YAML export cũ được giữ riêng.

## Tái lập

Từ Git root, dùng môi trường Python của dự án. Cần Superset và Trino đang phục vụ replay_mac01, model khớp synthetic-rehearsal-ml.json và dữ liệu phù hợp monitoring.json. Script đọc artifacts/local/dashboard-provision.json của dashboard nguồn để lấy ID dataset theo môi trường. Những file local và dữ liệu Iceberg không nằm trong Git. Trên máy mới cần phục hồi snapshot và provision dashboard nguồn trước. Không chạy lại training để thay thế số liệu cũ.

```bash
source .venv/bin/activate
python scripts/intelligence.py
python scripts/check_intelligence.py
```

Lệnh đầu đọc .env local và dùng API Superset để tạo dashboard theo slug hanoi-environmental-intelligence. Giữ artifacts/local/intelligence.json để cập nhật đúng ID chart ở lần sau. Lệnh kiểm tra cần Chrome và Playwright trong .venv. Chạy với viewer trong profile tạm, kiểm tra kết quả POST của từng chart, kích thước laptop và bộ lọc. Ảnh lưu ở output/playwright/intelligence.png. Không đưa .env, cookie hay archive riêng vào Git.

## Cách đọc

- Khoảng dữ liệu ở đầu trang là UTC. Bốn sensor thuộc hai trạm, dữ liệu sinh dùng cho diễn tập. Số sự kiện là Bronze của toàn lần chạy trong monitoring.json. Trạm, sensor và độ phủ là KPI theo bộ lọc. Độ phủ bằng số giá trị không null chia số ô giờ Gold.
- Thời gian tác động đến dashboard quan trắc và chất lượng. Trạm cũng lọc MAE và RMSE. Chất ô nhiễm giữ nguyên hai biểu đồ PM cố định để so sánh. Chọn một trạm và chất để xem 24 mốc trung bình theo giờ Việt Nam. Chọn một ngày để thu hẹp khoảng. Đường hằng ngày sử dụng period_end UTC.
- Backtest giữ hai khung theo trạm trong kỳ test. Đường navy là giá trị thực trong tập test, teal là RF. MAE và RMSE càng thấp càng tốt. Không có operational forecast hợp lệ trong replay. Nồng độ dùng µg/m³. Không quy đổi sang AQI.
- Mục chất lượng hiển thị mốc đo cuối trong dữ liệu lịch sử. Không so với đồng hồ hiện tại. Các bảng và chart telemetry không bị lọc theo sensor. Input đỉnh và backlog đỉnh tính từ ops_metrics lúc provision. Giá trị trống của nguồn không phải Kafka không được đổi thành 0.
- Ba thẻ cuối là các phép đo đã lưu trong monitoring.json, recovery-metrics.json và scalability-benchmark.json. Thời gian recovery tính tới commit kế tiếp. Benchmark đo Kafka → Spark parse và chuẩn hóa. Không suy ra latency end-to-end.

Dữ liệu Markdown là ảnh chụp tại lúc provision. Với bộ replay khác cần xác minh lại nguồn, model và artifact trước khi thay cấu hình. Xem [demo](../../docs/demo.md).
