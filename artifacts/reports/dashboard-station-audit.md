# Rà lỗi giao diện và dữ liệu ĐHBK — 18/12/2026

Nền main `8ba2c77`. Kiểm tra chỉ đọc Trino, các bản thu/metadata local và tab Superset người dùng đang mở. Không khởi động, chạy lại pipeline, gọi thu nguồn mới hoặc provision lại dashboard trong lượt này.

## ĐHBK thiếu số đo trong dữ liệu đang có

Gold hourly hiện có khoảng 10/12/2026 08:00–17/12/2026 07:00 UTC, 168 ô giờ/sensor:

| Trạm | Sensor PM2.5/PM10 | Ô giờ | Có giá trị | Cờ ở ô thiếu |
| --- | --- | --- | --- | --- |
| Công viên Nhân Chính | 13502151 / 13502153 | 336 | 336 | Không có |
| ĐHBK | 13502154 / 13502152 | 336 | 0 | missing |

Freshness chỉ có các chuỗi của Nhân Chính. Bản thu live lưu tại máy, as_of 17/12/2026 08:03:08 UTC, trả 0 hàng cho cả measurements/hours của hai sensor ĐHBK trong khoảng 16–17/12. Cache metadata nguồn của location ĐHBK ghi datetimeLast là 19/11/2026 00:15 UTC, trong khi Nhân Chính là 17/12/2026 07:35 UTC. Đây là bằng chứng của lần thu đã lưu, không phải kiểm tra tình trạng nguồn tại thời điểm tương lai.

Không có dữ liệu ĐHBK hợp lệ bị chart lọc mất trong Gold hiện tại. Registry vẫn tạo các ô null cho ĐHBK nên DISTINCT location_id/sensor_id trước sửa trả 2 trạm/4 sensor dù chỉ một trạm có số đo. Không điền 0, nới quality rules hoặc đưa rehearsal vào live để tạo đường còn thiếu.

Nếu muốn so hai trạm trên dữ liệu lịch sử, người dùng chọn kỳ nguồn có dữ liệu và dùng backfill theo Lab 02/03, rồi process cùng namespace. Thu lịch sử không tự tạo số đo ĐHBK trong khoảng tháng 12 mà nguồn trả rỗng. Các lệnh thu dữ liệu vẫn do người dùng chủ động chạy.

## Lỗi và bản sửa

- KPI đổi thành “Trạm có dữ liệu” và “Cảm biến có dữ liệu”, đếm DISTINCT chỉ trên value khác null. Chú thích số trạm/sensor theo dõi vẫn giữ registry. Công thức mới được query trực tiếp: 1 trạm, 2 sensor có số đo.
- Thống kê availability theo trạm và cảnh báo rõ trạm có 0 giờ hợp lệ trên toàn kỳ namespace tại lần tạo dashboard. Bảng giờ thiếu có thêm tên trạm; giữ nguyên null.
- Chart giữ tên nội bộ để upsert đúng ID, thêm sliceNameOverride cho tiêu đề hiển thị ngắn. [Superset 4.1.2 ChartHolder](https://raw.githubusercontent.com/apache/superset/4.1.2/superset-frontend/src/dashboard/components/gridComponents/ChartHolder.tsx) hỗ trợ trường này.
- Bật markerEnabled/markerSize đúng cấu hình ECharts cho line chart để điểm đơn lẻ có thể nhìn thấy. show_markers không phải trường được transformProps của plugin này sử dụng. [Nguồn transformProps 4.1.2](https://raw.githubusercontent.com/apache/superset/4.1.2/superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts).
- Tăng chỗ cho banner/KPI và dùng font banner responsive. Đo DOM trước sửa ở viewport 1736×983 cho thấy nội dung banner nằm trong holder, không chứng minh clipping ở viewport đó; ảnh người dùng có thể liên quan cuộn dưới thanh tiêu đề. Kiểm browser bổ sung đo clipping để tránh kết luận chỉ từ ảnh.

## Kiểm chứng và giới hạn

- Read-only query mới trả ĐHBK valid=0/slots=336/last_valid=null và Nhân Chính valid=336/slots=336. Công thức KPI trực tiếp trả 1 và 2.
- Unit suite sau sửa: 43 passed; có case trạm toàn null, tiêu đề override, giữ tên định danh cũ, marker và giữ gap null. Kiểm syntax/TOML/links/secret/diff bằng verify_repository.
- Công cụ check_intelligence bổ sung kiểm tiêu đề hiển thị, clipping banner và thông báo thiếu trạm; không yêu cầu mọi trạm có số đo hoặc điền dữ liệu giả.
- Chưa apply/provision UI mới hoặc chạy công cụ browser sau sửa theo yêu cầu người dùng tự chạy lệnh. Không dùng unit/API giả lập thay ảnh render thực. Sau cập nhật code, người dùng chạy `python -m air_quality.cli dashboard --namespace live` và tải lại tab; CLI in URL/state mới.
