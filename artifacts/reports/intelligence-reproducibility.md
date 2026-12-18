# Environmental Intelligence tái lập theo namespace — 18/12/2026

## Phạm vi và thay đổi

Nền `main` là `6702df1`. Người dùng yêu cầu đưa giao diện của nhánh Kappa vào quy trình dùng được trên máy khác và cập nhật README; người dùng yêu cầu tự chạy các lệnh dịch vụ/dashboard. Các export local đã sửa trước lượt này được giữ nguyên.

- `dashboard` mặc định dùng Intelligence, `--namespace live|replay_<tên>` chọn nguồn; `--style basic` giữ đường cũ.
- Logic từ scripts/intelligence.py chuyển vào src/air_quality/intelligence.py. Script cũ là wrapper CLI. Không còn yêu cầu replay_mac01, model ID, monitoring.json hay file dashboard-provision.json của máy Mac.
- Đọc bảng và điều kiện dữ liệu trước khi ghi Superset. Thiếu hourly/rỗng báo bước cần chạy; thiếu ML/telemetry là trạng thái có giải thích. Backtest chọn model và issued_at mới nhất, metric cùng model; operational có bảng riêng khi có dữ liệu.
- Dataset/chart/dashboard có tên riêng theo namespace, tìm lại bằng API khi mất state; không chia sẻ object với dashboard cơ bản hoặc dashboard Mac cũ. State output ở artifacts/local/intelligence/<namespace>.json.
- Số ô giờ Gold gồm cả giờ thiếu, không được gán nhãn event Bronze. Số liệu hồi phục/benchmark/Redis của Mac không được dùng làm số liệu máy mới.
- README có đường live đã có và đường keyless replay mới: chuẩn bị credential → core/build → sinh run riêng → process → train tùy chọn → BI → dashboard/viewer. Không ghi đè .env hoặc xóa volumes.

## Kiểm tra offline

- `python -m pytest tests/unit -q`: 41 passed, gồm 12 case mới cho validate namespace, thiếu/rỗng source, không có ML/telemetry, operational không backtest, lỗi quyền query, lặp lại không có cache ID, tách namespace và chặn chart/dataset sai nguồn.
- Test layout/idempotency dùng API Superset giả lập và metadata fixture; không gửi HTTP hoặc chạy Docker.
- CLI dashboard, wrapper intelligence, verify_dashboard và check_intelligence chạy được `--help` trên Windows; công cụ browser không cần Playwright chỉ để xem help.
- `verify_repository.py` kiểm syntax/TOML/links/secret/diff trước commit. Source fingerprint ghi trong nhật ký nếu cần đối chiếu.

## Giới hạn kiểm chứng

Theo yêu cầu người dùng, lượt này không khởi động/dừng/restart container, không tạo dashboard trên Superset, không sinh replay hoặc train, và không chạy browser. Chưa nghiệm thu luồng fresh-machine hoặc UI thật của bản sửa. README và công cụ kiểm cung cấp lệnh để người dùng thực hiện và đọc output URL/state của máy đang chạy.

Các kết quả Mac 16/12 và Windows 17/12 vẫn là bằng chứng lịch sử cho các phiên bản trước. Không thay thế chúng bằng unit tests hoặc suy ra metric nguồn thật từ rehearsal.
