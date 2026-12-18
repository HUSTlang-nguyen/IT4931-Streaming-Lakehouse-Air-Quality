# Cài đặt và tái lập Air Quality Lakehouse

[Quay lại README](../README.md).

Python/PySpark phân tích PM2.5, PM10 tại Lưu Quang Vũ và Công viên Nhân Chính, Hà Nội; các báo cáo cũ vẫn dùng ĐHBK đúng kỳ đo. Hai điểm quan trắc không đại diện toàn thành phố.

OpenAQ → Collector → Kafka → Spark → Iceberg/MinIO → Trino → Superset. Spark còn có nhánh cửa sổ/state/checkpoint phục vụ Redis và Random Forest so với persistence. Xem [kiến trúc](architecture.md), [báo cáo IT4931](final-report.md), [ma trận yêu cầu](course-requirements-audit.md).

## Dashboard nào được tạo?

Lệnh `dashboard` cập nhật **Chất lượng không khí Hà Nội**, giữ dashboard cũ theo slug và ID trên máy. Chỉ dùng một giao diện. `--style basic` và alias cũ `--style intelligence` đều gọi bản này; không tạo lại Environmental Intelligence.

- `dashboard --namespace live`: [dashboard chính](http://localhost:18088/superset/dashboard/air-quality-hanoi/).
- `dashboard --namespace replay_demo_<run>`: bản diễn tập tách dữ liệu, mở URL CLI in.
- Khi cập nhật live, CLI sao lưu rồi bỏ đúng dashboard `hanoi-environmental-intelligence-live` nếu còn tồn tại. Giữ charts/datasets và dashboard khác; backup nằm trong `artifacts/local/retired-intelligence-*`.

Từ 18/12/2026, trạm thu mới là **Lưu Quang Vũ + Công viên Nhân Chính**. ĐHBK được giữ trong registry lịch sử, không đổi nhãn số đo cũ. [Cách chuyển trạm và thu dữ liệu](station-migration.md).

Merge/pull chỉ chuyển code và cấu hình. Dữ liệu Iceberg/MinIO, metadata Superset/PostgreSQL, model, checkpoint và `.env` nằm trên máy đã chạy, không nằm trong Git. Chọn một trong hai quy trình dưới đây.

## Chuẩn bị Windows / PowerShell

Cần Git, Python host 3.11+ và Docker Desktop Linux engine khoảng 8 GiB RAM. Spark/Java chạy trong container. Chạy mọi lệnh từ Git root. Lần build đầu tải PySpark, Maven, Go và các image nên có thể lâu.

Nếu chưa có repo, dùng `git clone https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality.git`, rồi `cd IT4931-Streaming-Lakehouse-Air-Quality` trước các bước dưới đây.

```powershell
git switch main
git pull --ff-only origin main
if (!(Test-Path .venv/Scripts/python.exe)) { python -m venv .venv }
.venv/Scripts/python.exe -m pip install -e ".[dev]"
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Giữ các thay đổi local trước khi pull; nếu Git báo xung đột thì xử lý trước khi tiếp tục. Không ghi đè `.env` đang dùng: CLI start chỉ sinh credential còn thiếu. Xem password bằng editor local, không dán secret vào chat hoặc Git.

## A. Máy đã có dữ liệu live: mở dashboard

Quy trình này không chạy lại ingest hoặc train. Nếu processor đang chạy trên máy ít RAM, dừng riêng nó trước khi mở BI; checkpoint được giữ.

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop processor
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli query "SHOW TABLES FROM iceberg.live"
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Cần các bảng Gold `hourly`, `daily`, `freshness`. Biểu đồ quan trắc xem 7 ngày gần nhất; bảng độ phủ xem toàn kỳ đã thu. Chưa có bảng ML/telemetry thì bỏ panel tương ứng. Banner ghi rõ trạm chưa có số đo hợp lệ trong kỳ đã xử lý. Khi đã train hoặc có telemetry, chạy lại cùng lệnh dashboard để thêm biểu đồ tương ứng. Không nạp số RF, Redis, recovery hoặc benchmark của máy khác vào dữ liệu live.

Đăng nhập Superset bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env`. Nếu schema/bảng chưa tồn tại, dùng quy trình B để diễn tập hoặc thu dữ liệu thật theo [Lab 02](../labs/02-collector.md) và [Lab 03](../labs/03-lakehouse.md). Xem mục dữ liệu thật bên dưới.

## B. Máy mới: tái lập demo đầy đủ không cần OpenAQ key

Bộ demo sinh 1.200 event có seed, tách topic/namespace khỏi live. Nó cho phép học toàn pipeline, ML và giao diện, nhưng metric demo không chứng minh chất lượng dự báo trên quan trắc thật. Các bước tạo dữ liệu và train đều do người dùng chủ động chạy.

### 1. Mở nhóm ingest và build Spark

CLI start khởi tạo credential còn thiếu trước. Dừng nhóm BI trước khi build/chạy Spark để dành RAM:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop processor collector trino superset postgres
docker compose --env-file .env -f infra/compose.yaml build spark
```

### 2. Sinh replay, xử lý và train

Lệnh generator in JSON chứa `run` và `topic`. Mỗi lần chạy tạo run mới; không tái sử dụng checkpoint với topic khác.

```powershell
$replayJson = docker compose --env-file .env -f infra/compose.yaml run --rm --no-deps spark python -m air_quality.observability.scalability --rehearsal --records 1200
if ($LASTEXITCODE -ne 0) { throw "Khong tao duoc replay; dung tai day." }
$replay = $replayJson | ConvertFrom-Json
$ns = "replay_demo_$($replay.run)"
Write-Output "Namespace: $ns"

.venv/Scripts/python.exe -m air_quality.cli process --namespace $ns --topic $replay.topic --checkpoint "checkpoints/spark/$ns"
if ($LASTEXITCODE -ne 0) { throw "Process chua xong; khong chay train/dashboard." }
.venv/Scripts/python.exe -m air_quality.cli train --namespace $ns
if ($LASTEXITCODE -ne 0) { throw "Train chua xong; xem log truoc khi tiep tuc." }
```

Ghi lại `$ns`. Model và dự báo backtest được lưu theo namespace; không cần phục hồi model của mangosteen03 và không ép trùng metric cũ. Bước replay không tạo forecast operational. Muốn bỏ qua ML, dừng sau process; dashboard vẫn có quan trắc, chất lượng và telemetry.

### 3. Chuyển sang BI và tạo dashboard

```powershell
docker compose --env-file .env -f infra/compose.yaml stop kafka
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace $ns
```

Mở URL CLI vừa in, có đuôi `air-quality-hanoi-replay-demo-<run>/`. Giao diện ghi rõ REPLAY. Các thẻ SIGKILL/benchmark trong ảnh Mac là bằng chứng của một lần thử riêng; dashboard tái lập không lấy chúng làm số liệu của máy mới.

### 4. Cấp quyền viewer và kiểm tra tùy chọn

Admin có thể mở dashboard ngay. Để dùng tài khoản chỉ đọc `aq_viewer`, chạy:

```powershell
.venv/Scripts/python.exe scripts/verify_dashboard.py
```

Mật khẩu viewer là `AQ_VIEWER_PASSWORD` trong `.env`. State `artifacts/local/dashboard-provision.json` của lần provision gần nhất chứa ID của máy đang chạy, do lệnh dashboard tự tạo; xóa/mất file thì tạo lại dashboard để khôi phục mapping, không nhân bản chart.

Nếu muốn kiểm ảnh render, cần Google Chrome và thêm Playwright vào venv. Đây là công cụ kiểm tra tùy chọn:

```powershell
.venv/Scripts/python.exe -m pip install playwright
.venv/Scripts/python.exe scripts/check_browser.py
```

Ảnh kiểm nằm trong `output/playwright/`. Công cụ đọc state của lần provision gần nhất, không ép số chart hoặc số dòng của snapshot Mac. Tạo lại dashboard đúng namespace trước khi kiểm.

## Mở lại sau khi đóng PowerShell hoặc khởi động máy

Không tạo replay/train lại nếu dữ liệu và volumes vẫn còn. Thay giá trị mẫu bằng namespace đã ghi ở bước B:

```powershell
$ns = "replay_demo_<run_id_da_luu>"
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace $ns
```

Quên namespace thì dùng `query "SHOW SCHEMAS FROM iceberg"`, hoặc xem `artifacts/local/dashboard-provision.json` của lần provision gần nhất. Model binary nằm ở volume `model_data`, dữ liệu ở các volumes MinIO/catalog và metadata dashboard ở PostgreSQL. `stop` giữ dữ liệu; không dùng `down -v` hoặc xóa volume để xử lý lỗi giao diện.

## Thu dữ liệu thật và vận hành

Điền `OPENAQ_API_KEY` trực tiếp trong `.env`. Đường thu thật cần collector/processor cùng Kafka, MinIO, catalog và Redis. Máy 8 GiB nên dừng nhóm BI trước khi mở nhóm ingest:

```powershell
docker compose --env-file .env -f infra/compose.yaml stop trino superset postgres
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis collector processor
.venv/Scripts/python.exe -m air_quality.cli status
```

Collector lấy dữ liệu live/đối soát theo cấu hình; lần đầu có thể cần thời gian. Thu lịch sử 180 ngày theo [demo nguồn thật](demo.md#thu-lịch-sử-từ-máy-mới). Không chạy hai Collector nặng cùng key. Dừng processor trước train/test Spark riêng, sau đó resume bằng `start --services processor --no-build`. Khi có đủ lịch sử, dùng `train --namespace live`, rồi chuyển sang BI và chạy lại dashboard. `predict` là job theo lần gọi, không có scheduler nền; nguồn stale thì không ép tạo forecast.

Gold dùng mean nguồn `/hours`, không bình quân raw timestamp 5 phút vì khoảng đo gốc chưa được giải thích đầy đủ. Thiếu giữ null; lưu UTC, hiển thị giờ Việt Nam. RF dự báo PM2.5 t+1 giờ theo trạm, so persistence trên cùng mẫu. Không có AQI hoặc khuyến cáo sức khỏe.

## Xử lý lỗi thường gặp

| Hiện tượng | Kiểm tra/cách xử lý |
| --- | --- |
| Chưa có schema/hourly hoặc bảng rỗng | Hoàn tất ingest/replay và process; build/merge code không tạo dữ liệu |
| Chưa có ML/telemetry | Dashboard vẫn tạo; chạy train/process cùng namespace khi cần, rồi tạo lại dashboard |
| Java APT không tìm thấy 17.0.20.1 | Checkout cũ; main đã sửa sang 17.0.21.1 trong PR #4. [Bằng chứng](../artifacts/reports/java-runtime-build-recovery.md) |
| Superset 422 nói thiếu daily dù Trino đọc được | Kiểm quyền metadata `system.metadata.table_comments`; sau cập nhật rule, restart riêng Trino và chờ healthy. [Bằng chứng](../artifacts/reports/superset-metadata-permission-recovery.md) |
| `pull access denied for air-quality-runtime` | Compose có thể chuyển sang build local; đọc lỗi ERROR cuối Dockerfile, không kết luận từ dòng pull đầu |
| Vẫn mở Environmental Intelligence | Chạy lại dashboard live rồi mở URL `air-quality-hanoi/`; bản dư được backup và bỏ |
| File state mất | Chạy lại lệnh dashboard cùng namespace; tên ổn định giúp khôi phục ID trên Superset |

## Kiểm tra code và tài liệu

```powershell
.venv/Scripts/python.exe -m pytest tests/unit -q
.venv/Scripts/python.exe scripts/verify_repository.py
```

Unit/API giả lập không thay bằng chứng runtime. Tính tái lập ở đây là chạy cùng quy trình trên dữ liệu của namespace đã chọn, không cam kết số đo nguồn, metric RF hoặc tốc độ bằng lần nghiệm thu cũ.

- [Lịch sử giao diện Intelligence](../dashboards/intelligence/README.md) · [Demo macOS và bằng chứng lịch sử](demo.md)
- [Labs](../labs/README.md) · [ML](../labs/06-forecasting.md) · [Bảo mật local](security.md)
- [Context hiện tại](IMPLEMENTATION_CONTEXT.md) · [Kế hoạch](../IMPLEMENTATION_PLAN.md) · [Nhật ký](AGENT_WORK_LOG.md)
- [Chỉ mục báo cáo](../artifacts/README.md) · [Code walkthrough](code-walkthrough.md) · [Goal prompt](../GOAL_PROMPT.md)

## GitHub

[Repository](https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality). PR #4 đã đưa Kappa/Redis và giao diện vào main; các bước provision và dữ liệu local vẫn phải chạy trên máy sử dụng. Chỉ theo dõi code, config, lock, fixture và báo cáo nhỏ sạch secret; không commit `.env`, raw data, models, checkpoint, volumes hoặc export phát sinh riêng trên máy.
