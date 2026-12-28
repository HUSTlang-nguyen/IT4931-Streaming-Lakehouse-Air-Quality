# Context triển khai hiện tại

Mốc bàn giao STEP-043, 29/12/2026, nền `8929cf6`. [README](../README.md) và tài liệu hạ tầng gồm cấu hình Docker Compose, quy trình cài mới/chạy lại Kubernetes và [kịch bản demo](../infra/k8s/DEMO.md). Báo cáo PDF cập nhật và bộ tệp thuyết trình local nằm trong phạm vi đồng bộ với `main`.

Mốc báo cáo STEP-042, 28/12/2026, nền `8929cf6`. [Bản báo cáo LaTeX xuất PDF](bao-ve/IT4931-Bao-cao.pdf) có 14 trang, 3 ảnh demo và mục 11 bài học theo hướng dẫn của giảng viên, cùng kết luận. [Bằng chứng ảnh mới](../artifacts/reports/k8s-runtime-audit.json) lưu trạng thái Kubernetes, truy vấn Trino và mẫu Redis ngày 28/12. Gói nguồn đã được giải nén, build và kiểm bố cục.

Mốc báo cáo STEP-041, 28/12/2026, nền `8929cf6`. [Bản PDF báo cáo](bao-ve/IT4931-Bao-cao.pdf) cập nhật triển khai Kubernetes và hai quy trình khởi chạy, giữ kỳ và bộ trạm của các thực nghiệm lịch sử. [Đối soát ngày 28/12](../artifacts/reports/k8s-runtime-audit.json) ghi 380 giá trị giờ tại Nhân Chính, 6/6 yêu cầu dữ liệu biểu đồ HTTP 200 và kiểm tra chạy lại node kind giữ 7 PVC, checkpoint Spark và số giá trị giờ.

Mốc Kubernetes STEP-040, 27/12/2026, nhánh `feat/architecture-comments-report` nền `a64e91d`. Cụm kind `it4931` trên Windows chạy 9 Deployment, 2 Job đã Complete và 7 PVC Bound. Trino đọc được 334 giá trị giờ hợp lệ ở Nhân Chính. Kết quả giữ nguyên sau khi thay Pod Processor, checkpoint giữ nguyên và kiểm tra khóa Gold trùng trả 0. [Dashboard K8s](http://127.0.0.1:18089/superset/dashboard/air-quality-hanoi/) trả 6/6 yêu cầu dữ liệu biểu đồ HTTP 200. Cụm dùng dữ liệu riêng, chỉ truy cập dashboard qua loopback và chạy Spark `local[2]`. Stack Compose đã dừng để nhường tài nguyên, volume vẫn còn. Xem [cách khởi chạy và kiểm tra Kubernetes](../infra/k8s/README.md).

Mốc tài liệu STEP-039, nền `a64e91d`: `infra/README.md` lập chỉ mục tài liệu MinIO, Spark, Superset, Trino và catalog của Trino. Có mô tả theo tệp, kiểm chứng vận hành và ranh giới dữ liệu theo từng dịch vụ.

Mốc tài liệu STEP-038, nền `a64e91d`: README giải thích các đường chạy dashboard có dữ liệu, máy mới thu dữ liệu thật, demo replay và vận hành live. Các bước kiểm Trino/Superset đã chạy chỉ đọc trên stack đang hoạt động. Bằng chứng khởi động toàn tuyến tham chiếu STEP-033.

Mốc bàn giao STEP-037: báo cáo và slide bảo vệ PDF có đường dẫn trong README, nhánh `feat/architecture-comments-report` từ `f8e9956`. Bằng chứng runtime tham chiếu STEP-033.

Mốc chú thích STEP-036, 18/12/2026, nền `f8e9956`: code minh họa kiến trúc có thêm comment tiếng Anh, đoạn trích thuyết trình đồng bộ với source. 45 unit test đạt và AST/cấu hình thực thi trùng bản nền.

Mốc trình chiếu STEP-035, 18/12/2026, nền `f8e9956`: bản mở rộng gồm 23 slide HUST 4:3, có slide PM2.5/PM10, các slide kiến trúc chi tiết và lời dẫn cho từng trang. Báo cáo LaTeX và bằng chứng runtime vẫn tham chiếu STEP-034 và STEP-033.

Mốc tài liệu STEP-034, 18/12/2026: bộ bảo vệ `IT4931-Bao-ve` đã xuất từ worktree detached `f8e9956`, khớp main trên remote. Báo cáo và slide cập nhật registry, nhánh Redis, trạng thái Windows live và phạm vi từng phép thử. Trino chỉ đọc xác nhận lại số liệu STEP-033. Đây là mốc tài liệu, trạng thái runtime tham chiếu STEP-033.

Mốc runtime local STEP-033, 18/12/2026, `main` tại `f8e9956`: Collector/processor đã chạy lại theo registry Lưu Quang Vũ và Nhân Chính, cả 9 dịch vụ đang hoạt động. Trino Gold xác nhận 18 giá trị giờ hợp lệ mỗi sensor Lưu Quang Vũ, 170 mỗi sensor Nhân Chính. [Dashboard chính](http://localhost:18088/superset/dashboard/air-quality-hanoi/) đã cập nhật và Chrome viewer kiểm 6/6 API dữ liệu HTTP 200. Lần này thu live, chưa backfill 180 ngày hoặc train/forecast.

Mốc tài liệu STEP-031, 18/12/2026, nền main `482d8d5` (STEP-030 đã push): README hiện có hai đường rõ ràng ngay trong file: máy mới cài môi trường → thu `/hours`/process → mở dashboard; máy đã có môi trường/dữ liệu giữ hai lệnh mở dashboard sau cập nhật code nếu cần. Có chỉ dẫn thiếu data trạm mới, replay, train tùy chọn và bật pipeline thu tiếp. Chỉ thay tài liệu, đối chiếu lệnh với CLI/Compose và kiểm repository; không chạy dịch vụ/thu dữ liệu thay người dùng. Trạng thái runtime/registry vẫn là STEP-030 dưới đây. Kiểm Git để xác nhận commit docs sau checkpoint.

Mốc local STEP-032, 18/12/2026: đã fast-forward `main` lên `f8e9956`. Bằng chứng chạy Windows local trong STEP-032 thuộc bản `6702df1`: 9 dịch vụ sẵn sàng, 336 giá trị theo giờ tại Nhân Chính, Bách Khoa trả 0 trong kỳ thu 7 ngày, dashboard 6/6 API dữ liệu HTTP 200. Lượt pull chỉ cập nhật Git, chưa chạy lại stack hoặc thu dữ liệu trạm mới trên bản vừa pull. Kiểm tra runtime bằng `air_quality.cli status` trước khi tiếp tục.

Checkpoint STEP-030, 18/12/2026, nền main `3f22e70`: theo yêu cầu mới nhất, registry thu chuyển sang Lưu Quang Vũ 2161292 (PM2.5 7772032/PM10 7772048) + Nhân Chính. ĐHBK nằm trong LEGACY/KNOWN registry để normalize/replay/Gold refresh/analytics giữ lịch sử; train live chỉ nhận PM2.5 đang theo dõi, hash có sensor IDs và predict từ chối model khác danh sách trạm. Chưa ingest/refresh Gold/train bộ trạm mới; không tự chạy Collector/Spark/dịch vụ thay người dùng. API nguồn được đọc để kiểm metadata/coverage, không đưa dữ liệu vào Kafka/lakehouse. [Hướng dẫn chuyển trạm](station-migration.md).

Superset local đã cập nhật trực tiếp theo yêu cầu polish: giữ dashboard ID1 `Chất lượng không khí Hà Nội`, 6 chart IDs1–6; backup native rồi xóa đúng ID2 `Hanoi Air Quality — Environmental Intelligence — live`. GET list xác nhận chỉ còn ID1. CLI/wrapper/alias Intelligence đều cập nhật bản cũ; live provision backup và bỏ bản dư đúng slug/title nếu còn. Font Segoe UI/Arial, card viền teal, tiêu đề gọn, đơn vị/marker, nhãn monitoring và banner trạm chưa có số đo; kiểm Chrome render hai line/four tables, không có error alerts. [Bằng chứng API/Gold](../artifacts/reports/basic-dashboard-migration.json). Export mới và ZIP backup ở artifacts/local ignored; giữ nguyên thay đổi export tracked của người dùng ngoài commit.

45 unit pass; syntax/TOML/link/secret/diff pass. Thêm regression Spark giữ ĐHBK qua full Gold refresh nhưng chưa chạy Spark integration trong lượt này. Gold vẫn 672 ô (Nhân Chính336 hợp lệ, ĐHBK336 null); chưa có Lưu Quang Vũ trong lakehouse. Registry/code sẵn sàng, chưa tuyên bố pipeline/ML mới đã nghiệm thu. README giữ hai lệnh và URL dashboard chính; hướng dẫn dài ở reproducibility/station-migration. Ghi chú Intelligence mặc định trong STEP-027–029 bên dưới là lịch sử đã được yêu cầu này thay thế. Tiếp theo người dùng thu/process/training khi muốn; kiểm Git để xác nhận commit/push sau checkpoint.

Checkpoint STEP-029, 18/12/2026, nền main `8ba2c77`: đã điều tra ảnh/data ĐHBK. Gold hiện tại kỳ 10–17/12 có Nhân Chính 336/336 ô hợp lệ, ĐHBK 0/336/missing; bản thu local ĐHBK rỗng, metadata cache mốc cuối 19/11. Đã sửa KPI đếm số đo hợp lệ, cảnh báo trạm thiếu, title override, marker đúng plugin và khoảng đệm banner/KPI; 43 unit pass, truy vấn mới được đọc thật. [Bằng chứng](../artifacts/reports/dashboard-station-audit.md). Chưa provision/render bản sửa vì người dùng tự chạy lệnh; không tự fetch lịch sử/điền dữ liệu. Giữ export local ngoài commit; kiểm Git/remote để xác nhận bản sửa đã push.

Mốc tài liệu mới nhất STEP-028, ngày 18/12/2026, nền main `8907b86`: README rút còn hai lệnh chạy dashboard, URL/đăng nhập và các liên kết ngắn. Toàn bộ cài đặt/replay/kiểm thử/xử lý lỗi chuyển sang [hướng dẫn tái lập](reproducibility.md). Chỉ sửa tài liệu; giữ nguyên code và export local. Trạng thái triển khai/kiểm chứng code là STEP-027 bên dưới.

Checkpoint mới nhất STEP-027, ngày 18/12/2026. Nền main `6702df1` đã có sửa Java và quyền metadata Superset. Đã code Intelligence mặc định cho CLI dashboard, chọn --namespace live/replay, --style basic giữ dashboard cũ. Không phụ thuộc snapshot/model/ID Mac; nhận diện thiếu ML/telemetry, tách backtest/operational và upsert riêng namespace. README có quy trình máy mới và đường live. Đã kiểm 41 unit với API giả lập và CLI help; chưa chạy UI/runtime bản mới vì người dùng yêu cầu tự chạy lệnh. [Phạm vi kiểm chứng](../artifacts/reports/intelligence-reproducibility.md). Giữ nguyên export local người dùng, kiểm Git/remote để xác nhận phần code/docs đã push. Trạng thái Docker ngày 17/12 bên dưới là lịch sử, không dùng làm current status.

Các mục nghiệm thu tháng 10 và STEP-019–024 bên dưới là lịch sử, không mô tả trạng thái Docker hiện tại. Phạm vi GOAL_PROMPT.md đã có bằng chứng cũ, không tạo Goal trùng. Repository con IT4931-Streaming-Lakehouse-Air-Quality; không dùng Git root thư mục cha.

## Bàn giao Git / Goal — mốc 24/10/2026

- Nhánh feat/lakehouse-ml-completion từ main78fffbb; code checkpoint e18e0b0. Draft PR#2 OPEN, đã attach: https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality/pull/2. PR#1 merged bên ngoài tác vụ, giữ nguyên nhánh/lịch sử cũ. Không merge/forcepush/deletebranch/volume.
- P0–P6 đã có bằng chứng. Context/log/plan/reports cập nhật để commit/push metadata cuối; đối chiếu git status và remote HEAD nếu khôi phục ngay lúc bàn giao. Sau push đồng bộ mới đóng Goal bằng tool. Trạng thái Goal xem công cụ, không tạo lại cùng công việc đã hoàn tất.
- Test26515 terminal0:25unit+14Spark pass,4live skip;4OpenAQ live pass riêng trước đó. Processor12624 đã resume healthy; Collector/core sống. Không còn Spark job dài hoặc blocker bắt buộc.

## Đã chạy thật

- OpenAQ4sensors ĐHBK13502154/13502152, Nhân Chính13502151/13502153. Source180ngày202.041 unique raw+hours, bounds2026-04-27..2026-10-24UTC; source coverage91,597–93,981%, hourly gap87h. data/history-180d.jsonl/raw/metadata/key local ignored.
- Kafka ACK202.041, Structured Streaming11batches, historical Bronze/Silver202.041/hourly17280(missing1184)/daily724/freshness8, fixed snapshots trong lakehouse-history-reconciliation.json. Live đã tăng, không ép current count bằng lịch sử.
- Restart: counts trước/sau/resume bằng nhau, Silver duplicate0. Replay riêng168public source events, original_ingested_at preserved168, Bronze/Silver168/hourly672; không trộn live.
- Unit25pass, Spark14pass/4live skip ở tests-final-null-guards-fixed.log và tests-spark.xml;4OpenAQ contract pass riêng trước đó. Cases: retry/pagination/ACK, duplicate/correction/late/gap/invalid/UTC/replay/schema evolution, lag availability/label purge/null metrics/stale/model issue/retry actual enrichment.
- RF MLlib từng trạm, snapshot5061425689190597954, version rf-f0077526710fd81e,30trees seed42, depth8 chọn qua validation. ĐHBK test555 RF MAE11.3942/RMSE16.6638 vs persistence11.7468/15.0972; Nhân Chính649 RF6.7809/9.4208 vs persistence5.7281/7.2831. Model binary/manifest trên model_data; ml-evaluation.json giữ splits/ranges/config/importances/provenance.
- Operational issue10:06:41UTC target11:00UTC,2trạm dùng source hours10:00, forecast đầu tiên giữ nguyên khi gọi lại. forecast-idempotency.json, operational-forecast.json. Actual chưa có giữ null, enrich mỗi predict; không có ML scheduler nền mặc định.
- Dashboard8charts,17nativeYAML files, export/import verified UUID layout8unique nodes, chart APIs200, screenshot output/playwright/dashboard-final.png đã kiểm. Browser Playwright session airquality riêng task, auth state ignored, không print cookies/token.
- Benchmark experiment_20261024_095728 copy202537 hàng thật không nhân bản,28→7files/10515307→9327132bytes, tháng7chạm4→1files, exceptAll0/time travelSpark+Trino202537; clientmedian2.178→2.204s, không claim tăng tốc. Giữ snapshots/experiment failed đầu để audit.

## Kiến trúc / điểm đọc code

Compose project air-quality-lakehouse: Kafka3.9.1, MinIO source pinned release2025-10-15/commit9e49d5e, REST1.6.0 SQLite WAL/busy_timeout30s volumeUID1000, PostgreSQL16.9 metadata Superset4.1.2, Trino476. Runtime Python3.11.13/Java17.0.20.1/Spark3.5.6/Iceberg1.9.2/Kafka connector3.5.6/NumPy1.26.4 đã chạy; locks và digests trong requirements/infra. Trino view-endpoints=false vì REST viewAPI1.6 lỗi, vẫn dùng Iceberg tables/SQL virtual datasets.

processing/transforms,tables,jobs: Bronzeevent_id, Silverkey(sensor_id,series_kind,period_start,period_end), newest ingested_at/event_id, additive nullable schema; atomic full Gold refresh từng bảng, foreachBatch retry phục hồi giữa Silver/Gold. FileLock một writer/namespace. forecasting/features,model: timestamp joins/purge70/15/15/validation/test/persistence/availability. dashboard.py: API provision và chart_uuids cho native import. operations.py/cli.py unified commands; observability/benchmark.py+processing/experiments.py đo thật. scripts/export_presentation_snippets.py và verify_repository.py đã chạy.

## Quyết định và giới hạn

Gold/ML dùng source /hours mean đã kiểm contract; không average raw cadence5min vì reported interval1h vật lý chưa rõ. Missing/invalid null, UTC lưu/VN hiển thị, daily count/24/windowbins; hai trạm không đại diện Hà Nội. Backtest final snapshot không giả historical ingestion availability. RF không thắng baseline nhất quán. Local single-node không HA, benchmark nhỏ có cache/HTTP overhead.

## Trạng thái vận hành / tiếp tục — mốc 24/10/2026

8daemons đã resume sau test cuối:7Docker healthchecks pass, catalogHTTP200, init exited0. Collector/processor continuous đã resume sau jobs, Silver duplicate0. Không còn Spark job dài. Docker RAM khoảng7,46GiB: dừng processor trước train/test integration/benchmark riêng, sau đó start --services processor --no-build. Không writer live thứ hai. Khi backfill API nặng trên host, pause Collector container vì SQLite limiter Linux riêng; resume sau đó. Predict theo lần gọi, source stale thì suppress, không đổi issued_at để ép forecast.

CLI: inspect/backfill/live/replay/profile/start/stop/status/query/drain/process/smoke/dashboard/train/predict/test/benchmark. Lệnh và demo trong README/labs/docs/demo.md. .env secrets local ignored; không dump Compose config. Người dùng đã cho phép sửa Docker socket ngoài repo, đã sửa trước đó và engine hoạt động; không sửa lại/xóa volumes. Stop giữ dữ liệu. Source/model/auth/raw logs không ở Git. Final-verification.json giữ source SHA256 và checks; reports cũ ghi revision/dirty đúng lúc chạy, không thay hash quá khứ bằng commit tương lai.

[Nhật ký](AGENT_WORK_LOG.md), [kế hoạch](../IMPLEMENTATION_PLAN.md), [báo cáo](../artifacts/README.md), [demo](demo.md), [thuyết trình](presentation-guide.md). Kiểm Git/process/artifact thực tế trước khi tin status; cập nhật context tại chỗ, log append-only sau checkpoint.

## STEP-019 (16/12/2026)
PR #2 đã merge vào main f39b307. Phase B trên feat/kappa-lakehouse-enhancement, giữ diff local. Đang kiểm tra runtime Mac ARM64.

### STEP-020
Mac ARM64 đã build Spark và MinIO, Redis healthy. Replay tổng hợp replay_mac01 có 1200 ACK. Đang kiểm tra storage, forecast fixture, integration và BI. Giữ live tách riêng. Xem artifacts/local (ignored) khi cần debug.

### STEP-021
20 integration pass, 4 live skip. Bảy benchmark và restore có bằng chứng. Đang kiểm thử recovery project riêng và BI. Mac không có OpenAQ key hoặc archive 180 ngày, dùng bốn mẫu thật và dữ liệu rehearsal tách riêng.

### STEP-022
Khôi phục sau sự cố trên branch Kappa. BI đang chạy, một query dashboard HTTP 400 cần xử lý. Recovery và benchmark có kết quả, không chạy lại.

### STEP-023 · Mốc 16/12/2026
Phase C trên feat/kappa-lakehouse-enhancement, base main f39b307. Viewer replay_mac01 đã đạt 9/9 chart data. Demo theo docs/demo.md, xem docs/review-guide.md và artifacts/reports/kappa-final-verification.json. Không khởi động thêm JVM khi BI đang chạy trên máy 8 GiB. Không có API key mới. Chờ review local, không commit hoặc push.

### STEP-024 · Dashboard demo
Dashboard mới ở http://localhost:18088/superset/dashboard/hanoi-environmental-intelligence/ dùng replay_mac01. Xem dashboards/intelligence/README.md và artifacts/reports/intelligence-viewer.json. Giữ artifacts/local/intelligence.json để tái provision đúng chart ID. Dashboard gốc giữ riêng. Chờ review local.

### STEP-025 · Mốc 17/12/2026
PR #4 đã merge vào main `a53286b`; các ghi chú chờ review/không commit của STEP trước được thay bằng yêu cầu hiện tại sửa build và push main. Không có thay đổi Dockerfile bị mất khi merge. Máy local còn checkout `f39b307`, dùng pin Java cũ trong log lỗi. Fast-forward đã nhận bản sửa Java `17.0.21.1+2-1~deb12u1` cùng JAVA_HOME đa kiến trúc. Full image build, pip check và Spark SUM(range(5))=10 thành công trên x86_64; 29 unit pass. Đây là kiểm tra runtime, chưa nghiệm thu lại toàn bộ stack Windows.
