# Chuyển trạm và giữ một dashboard — 18/12/2026

Trạm đang thu là **Lưu Quang Vũ + Công viên Nhân Chính**. Trạm [Số 46, phố Lưu Quang Vũ trên OpenAQ](https://explore.openaq.org/locations/2161292) cùng provider Hanoi Air Quality Monitoring Network, có PM2.5/PM10. Hai điểm đo không đại diện toàn Hà Nội.

| Vai trò | Location ID | PM2.5 sensor | PM10 sensor |
| --- | --- | --- | --- |
| Đang thu: Lưu Quang Vũ | 2161292 | 7772032 | 7772048 |
| Đang thu: Công viên Nhân Chính | 4946812 | 13502151 | 13502153 |
| Lịch sử: ĐHBK | 4946813 | 13502154 | 13502152 |

Collector chỉ thu bốn sensor đang theo dõi. Normalize vẫn nhận sensor ĐHBK trong archive/replay. Gold refresh giữ các sensor lịch sử đã có trong Silver, không đổi nhãn sang trạm mới. Dashboard live lọc registry hiện hành; dữ liệu ĐHBK vẫn truy vấn được trong lakehouse. Replay có thể dùng cả registry lịch sử.

## Mức dữ liệu đã kiểm tra

Đã đọc API `/hours` trong khoảng 21/06/2026 08:00–18/12/2026 08:00 UTC: PM2.5 có 1.565 giờ hợp lệ/4.320 (36,23%); PM10 có 1.373 (31,78%). Số đo cuối trả về là 18/12 02:00 UTC. Chênh lệch lớn nhất giữa hai giờ hợp lệ liên tiếp lần lượt 149 và 270 giờ. [Kết quả kiểm nguồn](../artifacts/reports/replacement-station-coverage.json).

Đây là kiểm nguồn chỉ đọc, chưa ingest/huấn luyện. Số ứng viên có lag/label chưa bao gồm toàn bộ điều kiện rolling features; chỉ train thực mới xác nhận đủ mẫu theo các tập thời gian. Không điền gap bằng 0 hoặc dữ liệu sinh. Độ trễ nguồn có thể khiến `predict` từ chối phát hành dự báo mới.

## Người dùng chủ động thu và xử lý

Các lệnh dưới thay đổi dữ liệu live, có thể chạy lâu. Dừng writer nền trước; không chạy hai processor hoặc hai Collector cùng key. Không xóa checkpoint/volume. Từ Git root trong PowerShell, đã có `.env`/API key và runtime theo [hướng dẫn tái lập](reproducibility.md):

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector processor trino superset postgres
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
.venv/Scripts/python.exe -m air_quality.cli backfill --sensor 7772032 --sensor 7772048 --resource hours --run-name luu-quang-vu-180d
if ($LASTEXITCODE -ne 0) { throw "Backfill chua xong; chay lai cung run-name de resume." }
.venv/Scripts/python.exe -m air_quality.cli process --namespace live
if ($LASTEXITCODE -ne 0) { throw "Process chua xong; xem log truoc khi train/dashboard." }
```

Backfill dùng 180 ngày mặc định; run-name cố định để resume cùng khoảng. Chỉ thu hai sensor mới, giữ dữ liệu Nhân Chính đang có. Nếu Nhân Chính cũng cần lịch sử cho ML, dùng một run-name khác và hai sensor 13502151/13502153. `process` dùng checkpoint live hiện hữu và merge idempotent, giữ lịch sử Silver/Gold. Nếu Kafka đã hết retention trước checkpoint, xử lý lỗi offset riêng; không xóa checkpoint để bỏ qua lỗi.

Để thu tiếp theo registry mới, khởi động lại Collector/processor khi đã hoàn tất các job riêng:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services collector processor --no-build
```

Muốn train, dừng processor trước và đảm bảo mỗi trạm có đủ mẫu train ≥100, validation/test ≥30 sau kiểm features. Chạy `train --namespace live`, sau đó mới `predict --namespace live` khi nguồn đủ mới. Registry sensor nằm trong hash phiên bản model; model ĐHBK cũ không được dùng cho Lưu Quang Vũ. Báo cáo/metrics cũ giữ nguyên provenance.

## Mở dashboard

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop processor collector
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Mở [Chất lượng không khí Hà Nội](http://localhost:18088/superset/dashboard/air-quality-hanoi/). Chỉ chạy lại bước này để áp dụng giao diện; không tự tạo dữ liệu mới. Trạm chưa có số đo hợp lệ được ghi rõ trong banner.

Dashboard Intelligence live được export native trước khi xóa; backup tại `artifacts/local/retired-intelligence-*`. Import ZIP qua Superset nếu cần khôi phục. Các chart/dataset của nó không bị xóa để tránh ảnh hưởng tài nguyên dùng chung. CLI/wrapper cũ đều trỏ về dashboard chính; chạy lại không tạo bản Intelligence mới.
