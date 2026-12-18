# Demo tái lập

## Demo Kappa trên Mac ARM64

Chạy từ Git root. Host dùng Python 3.13, Spark chạy trong container. Không công khai .env hoặc output của docker compose config đầy đủ. Máy 8 GiB nên chạy Spark và BI theo hai lượt. Docker VM đo được khoảng 3,82 GiB. Build từ đầu cần mạng, dung lượng tạm và thời gian tải PySpark, Go modules, Maven và images.

### 1. Khởi tạo một lần

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
source .venv/bin/activate
dc() { docker compose --env-file .env -f infra/compose.yaml "$@"; }
air-quality start --services kafka minio catalog redis
dc build spark
dc --profile '*' config --quiet
python -m pytest tests/unit -q
```

Nếu đã có .venv chỉ cần activate và định nghĩa lại hàm dc. Lệnh start chỉ sinh các credential còn thiếu. Không cần key OpenAQ cho hai đường replay dưới đây. Nếu BI đang chạy, dừng riêng BI của dự án trước khi chạy JVM nặng bằng `dc stop trino superset postgres`.

### 2. Replay OpenAQ và xem Redis

```bash
python scripts/replay_sample.py
dc exec -T redis redis-cli --scan --pattern 'aq:v1:replay_sample_*' | head
key=$(dc exec -T redis redis-cli --scan --pattern 'aq:v1:replay_sample_*' | head -1)
dc exec -T redis redis-cli HGETALL "$key"
dc exec -T redis redis-cli TTL "$key"
dc exec -T redis redis-cli INFO memory | grep -E 'used_memory_human|maxmemory_human'
```

Script dùng đúng bốn mẫu OpenAQ đã lưu tháng 10 và đường Collector.replay_archives. Mỗi lần sinh topic/namespace riêng. Đọc nhãn replay trên key. Mẫu quá nhỏ để train hoặc đo trạng thái late event, dùng bài lab dưới đây.

### 3. Diễn tập đầy đủ bằng dữ liệu sinh

```bash
dc run --rm --no-deps spark python -m air_quality.observability.scalability --rehearsal --records 1200
```

Lấy trường run gồm 12 ký tự hex của JSON vừa in, nhập khi được hỏi. Không tái sử dụng checkpoint với topic khác.

```bash
printf 'Run ID: '
read -r run
ns="replay_demo_${run}"
air-quality process --namespace "$ns" --topic "air-quality.replay.synthetic.$run" --checkpoint "checkpoints/spark/$ns"
air-quality train --namespace "$ns"
dc run --rm --no-deps -e AQ_REHEARSAL="$ns" spark python -m pytest tests/integration/test_reconciliation.py --run-integration -q -p no:cacheprovider
```

Các sensor giữ ID và thông tin hai trạm để chạy chung logic, số đo được sinh với seed 42. Không dùng metric từ đây đánh giá chất lượng dự báo thật. Dữ liệu replay của lần nghiệm thu trên Mac nằm tại `replay_mac01`. Có thể đặt `ns=replay_mac01` nếu dùng lại bảng đã tạo trên máy này. Các key sẽ hết hạn sau 48 giờ. Để tạo mới hãy dùng run ID mới và namespace mới.

### 4. BI và demo trên lớp

```bash
dc stop kafka
air-quality start --services trino postgres superset
air-quality query "SELECT query_name, batch_id, input_rows, batch_duration_ms, state_rows_total FROM iceberg.$ns.ops_metrics"
air-quality dashboard --namespace "$ns"
python scripts/verify_dashboard.py
AQ_REHEARSAL="$ns" python scripts/verify_access.py
```

Mở URL Chất lượng không khí Hà Nội được CLI in, có namespace trong slug. Xem PM2.5, PM10, độ phủ, backtest và telemetry nếu có bảng tương ứng. Tài khoản aq_viewer dùng AQ_VIEWER_PASSWORD trong .env. Dữ liệu cũ không có forecast operational mới. Không mô tả việc đổi profile trên laptop là demo mọi daemon đồng thời. Chỉ dùng giao diện này; alias `--style intelligence` cũng cập nhật bản cũ. Quy trình máy mới đầy đủ ở [hướng dẫn tái lập](reproducibility.md).

### 5. Kiểm thử độc lập

```bash
dc stop superset postgres trino
air-quality start --services redis kafka minio catalog --no-build
dc run --rm --no-deps spark python -m pytest tests/integration --run-integration -q -p no:cacheprovider
python scripts/run_scalability.py
```

Suite mặc định bỏ qua live và bước đối soát cần AQ_REHEARSAL. Benchmark tạo bảy topic có retention 24 giờ. Mỗi lần thử dùng namespace, checkpoint và topic riêng. Dừng khi thiếu RAM hoặc ổ đĩa. Script recovery dùng Compose project ngẫu nhiên riêng, không mở cổng, có SIGKILL. Chỉ chạy khi không có job khác và đã dành đủ RAM. Dừng stack thử nghiệm hiện tại trước khi chạy `python scripts/recovery_exercise.py`. Script không xóa volume.

### 6. Khi có key OpenAQ

Điền key trực tiếp trong .env. Bật collector và processor cùng Kafka, MinIO, catalog, Redis. Dùng [hướng dẫn chuyển trạm](station-migration.md) hoặc mục thu lịch sử bên dưới cho backfill. Theo dõi `artifacts/local/processor-heartbeat.json`, trạng thái hai query phục vụ và `ops_metrics`. Không phát replay vào live. Tránh train nếu chưa đủ lịch sử. Chỉ gọi predict khi đã train lại schema mới và có dữ liệu gần thời điểm phát hành.

## Quy trình lịch sử trên máy đã có dữ liệu

## Chuẩn bị

Docker Linux engine khoảng8GiB, cổng project không xung đột. Cài package host theo README, `.env` local có OpenAQ key. `start` sinh password ngẫu nhiên còn trống; không hiển thị key/password lên slide. Không down-v/prune.

## Luồng demo 8–10 phút khi lịch sử/model đã có

1. CLI `status`, mở Superset local. Giải thích hai trạm, PM2.5/PM10, UTC+7 và khoảng trống/null.
2. CLI `query 'SELECT * FROM iceberg.live.freshness'`; chỉ ra timestamp khác nhau của từng sensor/resource. Không tuyên bố tất cả sensor mới vì trạm mới.
3. Xem `source-coverage.json` và `lakehouse-history-reconciliation.json`:202.041 unique lịch sử và snapshot IDs. Bảng hiện tại live tăng bình thường, không ép count về số lịch sử.
4. Đọc lab03, hai hàm merge_silver/refresh_gold. Test correction/late riêng namespace, không đưa fixture vào live. `restart-persistence.json` cho counts trước/sau/resume bằng nhau và duplicate0.
5. Dashboard backtest so actual/RF/persistence, bảng MAE/RMSE. RF chưa thắng baseline nhất quán. Model snapshot/config/splits trong ml-evaluation.json.
6. Operational forecast: xem issued_at/target_time/mode. Dự báo phát hành bằng CLI predict khi source-hour mới. Nếu input stale, trình bày suppression thay vì đổi issue về quá khứ.
7. Benchmark report:28→7 files, pruning tháng7, exceptAll0, time travel count bằng nhau. Client timing không giảm; nêu scale nhỏ và caches.
8. Dẫn sáu đoạn code trong presentation-guide và nhật ký/context để giải thích agent đã làm gì, cách khôi phục sau compaction.

## Thu lịch sử từ máy mới

```powershell
.venv/Scripts/python.exe -m air_quality.cli start
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector
.venv/Scripts/python.exe -m air_quality.cli backfill --run-name demo-history-180d
.venv/Scripts/python.exe -m air_quality.cli start --services collector --no-build
```

Bounds được cố định trong checkpoint của run-name. Không dùng số lịch sử tháng4–10/2026 làm kỳ vọng cho run mới ở ngày khác. API có rate limit và gaps, tải lịch sử có thể dài hơn buổi demo. Với source JSONL đã có, drain giữ mode backfill, không cần gọi API lại (Lab03).

Dừng processor trước Spark train/test/benchmark riêng để vừa RAM, rồi `start --services processor --no-build` resume. Collector có thể tiếp tục ghi Kafka. Test offline không cần API; `test --live` mới gọi OpenAQ thật.

## Replay lịch sử

`replay --topic air-quality.replay.demo` chỉ đọc archive public local và ghi mode replay. `process --namespace replay_demo --topic air-quality.replay.demo --checkpoint checkpoints/spark/replay_demo` xử lý tách biệt. Khi demo nhiều lần, MERGE bảo vệ khóa logic; không trộn replay/live hoặc gọi replay là sensor đang đo mới.

Native dashboard export YAML ở dashboards/export. ZIP ignored được tạo khi provision; Lab05 có import helper. Cần đúng database URI/cổng nội bộ ở stack mới. Model binaries, source archives, catalog/MinIO volumes nằm local, không có trong Git; Git chứa code/config/fixture nhỏ/báo cáo tái lập.

## Bảo vệ trong 10 phút trên máy đã nghiệm thu

1. Phút 0–2, mở [dashboard replay](http://localhost:18088/superset/dashboard/air-quality-hanoi-replay-mac01/) bằng aq_viewer. Lấy mật khẩu từ .env trước khi chia sẻ màn hình. Nêu ngay 1.200 số đo là dữ liệu sinh, bốn mẫu OpenAQ là lần replay khác.
2. Phút 2–4, chỉ sơ đồ trong architecture.md. Dùng `air-quality query "SELECT sensor_id,value FROM iceberg.replay_sample_84152666a0.hourly WHERE has_data"` để xem mẫu công khai. Trình bày vì sao Silver nhận correction cũ và Redis giới hạn state.
3. Phút 4–6, xem Pipeline Health và `artifacts/reports/streaming-progress.json`. Dùng SCAN và HGETALL ở mục 2 với pattern `aq:v1:replay_mac01:window:*`. Nếu TTL đã hết, dùng bằng chứng lưu sẵn hoặc tạo run mới trước buổi demo. Kafka đang dừng ở lượt BI, không gọi đây là ingest trực tiếp.
4. Phút 6–8, so sánh hai trạm, RF và persistence. Chart operational phải trống khi chỉ có backtest. Giải thích cửa sổ (t−24h,t] và kiểm tra availability. Không dùng RF trên dữ liệu sinh để kết luận về độ chính xác thật.
5. Phút 8–10, mở spark-skills.md, scalability-benchmark.md, fault-tolerance.md. Nêu giới hạn local và một lần đo. Không kill dịch vụ hay chạy benchmark trong khi bảo vệ.

Kiểm tra render Intelligence tùy chọn với Chrome, Playwright Python trong .venv và viewer đã cấp quyền theo state: `python scripts/check_intelligence.py --namespace "$ns"`. Ảnh mới lưu theo namespace; dùng URL CLI in ở bước 4. Ảnh `output/playwright/kappa-verified.png` là bằng chứng cũ cho dashboard cơ bản, không phải ảnh kiểm bản Intelligence tái lập mới. Không cần khởi động lại dịch vụ đã healthy.

## Dashboard mới để bảo vệ · Environmental Intelligence

Ảnh và URL không có hậu tố namespace bên dưới ghi lại lần nghiệm thu Mac 16/12/2026. Từ bản tái lập mới, dùng `air-quality dashboard --namespace "$ns"`; không cần snapshot replay_mac01. Script kiểm ảnh là `python scripts/check_intelligence.py --namespace "$ns"`. Các số mẫu/model/benchmark cũ chỉ áp dụng lần nghiệm thu đó, không phải điều kiện của dashboard mới.

Mở [Hanoi Air Quality — Environmental Intelligence](http://localhost:18088/superset/dashboard/hanoi-environmental-intelligence/) bằng aq_viewer. Dashboard cũ vẫn ở đường dẫn replay_mac01 bên trên. Không cần chạy Spark khi BI đang phục vụ snapshot.

1. Giới thiệu Replay Mode và phạm vi UTC. Số event Bronze cố định theo lần thử. Các KPI còn lại phản ánh bộ lọc.
2. Chọn ĐHBK, pm25, Apply filters. Kiểm tra còn một sensor. Hai đường PM theo ngày vẫn giữ từng chất riêng. Xem biến động trung bình theo giờ VN. Thử Advanced từ 2026-01-02 đến 2026-01-05, đầu bao gồm và cuối loại trừ, sau đó Clear all và Apply.
3. So sánh thực tế với Random Forest ở 44 mốc mỗi trạm. Nêu rõ tính chất dữ liệu sinh và việc chưa phát hành dự báo operational. So MAE, RMSE với Persistence.
4. Đối chiếu số giờ hợp lệ, thiếu và mốc cuối. Giải thích backlog chỉ có nghĩa với Kafka. Tách số đo micro-batch khỏi các thử nghiệm Redis, recovery và scaling lưu ở cuối trang.

Xem [cấu hình và hướng dẫn tái lập](../dashboards/intelligence/README.md). Ảnh thật toàn trang ở output/playwright/intelligence.png.
