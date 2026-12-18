# Kế hoạch triển khai và nghiệm thu

Trạng thái: các lát cắt pipeline, dashboard, ML và thực nghiệm đã chạy; các tiêu chí đã có bằng chứng, PR #2 đã merge vào main f39b307, mốc Kappa ở cuối file. [Prompt độc lập](GOAL_PROMPT.md) quy định Goal khi người dùng bắt đầu; [context](docs/IMPLEMENTATION_CONTEXT.md) ghi trạng thái thực tế.

## P0 — Scaffold (lượt chuẩn bị)

- [x] Dùng repository/remote có sẵn, tạo nhánh `chore/project-scaffold`.
- [x] Khung Python, README trách nhiệm và template cấu hình.
- [x] Prompt, quy tắc agent, context, nhật ký, tài liệu lab/thuyết trình.
- [x] Sao chép đề xuất, đồng bộ ML; giữ nguyên bản gốc bên ngoài.
- [x] Kiểm tra package, links, secret, diff và lưu bằng chứng trong `artifacts/reports/scaffold-verification.md`.
- [x] Commit và push nhánh scaffold; checkpoint ở STEP-004, không tạo PR.

## P1 — Khảo sát và hợp đồng dữ liệu

- [x] Kiểm tra Docker, RAM/disk, lab, quyền API và tài liệu chính thức.
- [x] Xác minh sensor, timestamp/khoảng đo và lịch sử; lưu mẫu đã làm sạch.
- [x] Chốt ma trận Python/Java/Spark/Kafka connector/Iceberg/Trino, image version và dependency lock sau khi thử tương thích.
- [x] Chốt schema, đơn vị, khóa dedup, quy tắc correction và tổng hợp.
- [x] Có bằng chứng phương pháp tạo chuỗi giờ ML; nếu khoảng đo chưa rõ, ghi blocker và tiếp tục phần độc lập.

## P2 — Hạ tầng và vận hành

- [x] Docker Compose: Kafka, Spark, Iceberg REST catalog, MinIO, Trino, Superset và PostgreSQL theo nhu cầu metadata.
- [x] Health checks/lưu bền vững; Spark và Trino cùng đọc một bảng Iceberg.
- [x] Python CLI và PowerShell guide cho start/stop/status/backfill/live/replay/train/predict/test/benchmark; tên lệnh chốt khi triển khai.
- [x] Env example, dependency lock, hướng dẫn cấu hình và lab hạ tầng đã được kiểm chứng.

## P3 — Thu thập

- [x] Metadata/measurements: pagination, timeout, rate limit, Retry-After, bounded retry/backoff.
- [x] Backfill nguồn 180 ngày cố định, checkpoint/resume và source coverage (202.041 unique records); đã đối chiếu E2E tại snapshots trong báo cáo.
- [x] Live 5 phút/lần, overlap 24 giờ; đối soát 7 ngày mỗi ngày; cấu hình được.
- [x] Replay namespace riêng; Kafka event giữ provenance và định danh.

## P4 — Bronze / Silver / Gold

- [x] Bronze lưu gốc, metadata, ingested_at và ingest mode.
- [x] Silver UTC/đơn vị, MERGE theo sensor/khoảng đo; xử lý nguồn sửa đổi nhất quán.
- [x] Late data vượt watermark, gap, invalid data và restart được kiểm chứng; không điền thiếu bằng 0.
- [x] Gold coverage/freshness theo sensor; chỉ tổng hợp khi khoảng đo có bằng chứng.

## P5 — Dashboard và ML

- [x] Superset: PM2.5/PM10, so sánh trạm, gap, freshness, forecast/actual; export tái lập được.
- [x] Random Forest Spark MLlib từng trạm; target PM2.5 t+1 giờ; current, lag 1/2/3/24 giờ, hour-of-day theo mốc thời gian thực.
- [x] Train/validation/test 70/15/15 theo thời gian, loại nhãn vượt ranh giới; không leakage hoặc tune trên test.
- [x] MAE/RMSE và persistence trên cùng mẫu; lưu số mẫu, thời gian, snapshot, seed/config/model version.
- [x] Forecast issued_at/target_time; phân biệt backtest/operational; không yêu cầu thắng baseline.

## P6 — Kiểm chứng và bàn giao

- [x] Unit/integration: pagination, retry, duplicate, correction, late data, gap, timezone, restart và leakage.
- [x] Đường đi thật OpenAQ → Kafka → Iceberg → Trino → dashboard; fixture được phân biệt.
- [x] Coverage report backfill, ngày thiếu thực tế; không dùng số ước lượng thay dữ liệu đã tải.
- [x] Partition pruning có query plan/scan evidence; compaction có file count/size và kết quả query; time travel đối chiếu snapshot.
- [x] Benchmark ghi commit/dataset/config/lệnh/số lần đo/giới hạn; dữ liệu nhân bản tách riêng, không cam kết tăng tốc ở quy mô nhỏ.
- [x] Labs gọi code thật và đã chạy; walkthrough và 6 đoạn code thuyết trình khớp phiên bản cuối.
- [x] README, context/log, draft PR#2 và demo hoàn chỉnh; không merge PR.

## Quy tắc hoàn thành

Chỉ hoàn thành Goal khi P1–P6 có bằng chứng. Thiếu key/API, semantic khoảng đo chưa rõ hoặc dữ liệu ML không đủ là blocker của tiêu chí liên quan; tiếp tục phần độc lập. Scaffold, fixture pass hoặc budget cạn không đồng nghĩa hoàn thành hệ thống.

## Bảo trì build Windows — 17/12/2026

- [x] Đối chiếu log với lịch sử Git: Java pin cũ đã được sửa trong `4389c21` và merge PR #4 giữ nguyên thay đổi; cập nhật local main tới `a53286b`.
- [x] Build toàn bộ image runtime trên Linux amd64, chạy pip check và phép tính Spark local; unit 29 pass. [Bằng chứng và giới hạn](artifacts/reports/java-runtime-build-recovery.md).
- [x] Ghi hướng dẫn checkout cũ trong README, đồng bộ context và STEP-025.

## Bảo trì dashboard Windows — 17/12/2026

- [x] Tái hiện HTTP 422 và xác định thiếu quyền SELECT trên metadata table_comments; sửa rule Trino và reload.
- [x] Provision dashboard, kiểm 6 API dữ liệu bằng viewer, kiểm Bronze và metadata ngoài phạm vi vẫn bị chặn. [Bằng chứng](artifacts/reports/superset-metadata-permission-recovery.md).

## Dashboard tái lập — 18/12/2026

- [x] Intelligence trong package src/CLI, chọn namespace, ID ổn định không cần cache Mac, giữ dashboard cũ riêng.
- [x] Xử lý dữ liệu chưa có, thiếu ML/telemetry, backtest cùng model và operational riêng; không nạp benchmark cũ vào live.
- [x] README quy trình Windows live và replay từ máy mới, viewer/state/kiểm browser theo namespace; 41 unit offline pass. [Giới hạn kiểm chứng](artifacts/reports/intelligence-reproducibility.md).
- [ ] Người dùng chạy quy trình README và kiểm UI thật; agent không chạy thay theo yêu cầu.

## Rà lỗi UI và ĐHBK — 18/12/2026

- [x] Đối chiếu Gold/freshness/report thu nguồn và đọc tab UI: ĐHBK toàn null trong kỳ đang có; không phải mất đường dữ liệu hợp lệ ở chart.
- [x] KPI theo dữ liệu hợp lệ, availability notice, title override, marker plugin và kiểm browser tăng cường; 43 unit pass và query read-only thật đạt. [Bằng chứng](artifacts/reports/dashboard-station-audit.md).
- [ ] Người dùng tạo lại dashboard và kiểm ảnh bản sửa; không chạy lại pipeline thay người dùng.

## Thay trạm và giữ dashboard cũ — 18/12/2026

- [x] Người dùng đồng ý thay: kiểm metadata/coverage Lưu Quang Vũ, đổi registry active, giữ ĐHBK trong lịch sử/replay/Gold/analytics; thêm guard model theo registry. [Chuyển trạm](docs/station-migration.md).
- [x] Chỉ một giao diện trong CLI/wrapper; giữ ID1/chart1–6, polish font/card/tiêu đề/marker/nhãn và banner thiếu số đo. Backup native rồi bỏ đúng Intelligence live ID2; API list chỉ còn ID1, Chrome render không có error alerts. [Bằng chứng](artifacts/reports/basic-dashboard-migration.json).
- [x] README vẫn hai lệnh, sửa URL; đồng bộ hướng dẫn, kiểm 45 unit và cấu trúc repository. Giữ export local người dùng ngoài commit.
- [ ] Người dùng thu lịch sử trạm mới/process/train và chạy Spark regression khi sẵn sàng; chưa có bằng chứng runtime cho pipeline/ML registry mới.

## README máy mới và máy đã có — 18/12/2026

- [x] README có lệnh cài đặt/thu dữ liệu/process/mở BI cho máy mới; máy đã có dữ liệu giữ hai lệnh dashboard, có xử lý thiếu trạm/replay và cách thu tiếp. Chỉ sửa docs, không chạy thay người dùng.

## Nghiệm thu Kappa trên Mac · 16/12/2026 (bằng chứng cũ)

- [x] Spark ARM64, Redis, stateful windows, checkpoint và replay. Xem artifacts/reports/redis-streaming.md.
- [x] Spark nâng cao, ML rehearsal và bảy benchmark. Xem artifacts/reports/spark-skills.md và scalability-benchmark.md.
- [x] Monitoring, kiểm tra quyền, SIGKILL, restore và BI. Xem docs/course-requirements-audit.md.
- [x] Workflow kiểm tra local, báo cáo, demo và bàn giao diff local.
- [ ] OpenAQ live trên Mac và accuracy vector mới trên dữ liệu quan trắc thật còn thiếu key/archive.
- [ ] GitHub Actions thực chạy nằm ngoài phạm vi không push.
