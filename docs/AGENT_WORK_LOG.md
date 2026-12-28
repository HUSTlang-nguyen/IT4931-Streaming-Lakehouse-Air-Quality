# Nhật ký agent theo thứ tự

Append-only. Ghi một STEP cho công việc có ý nghĩa; không ghi mọi lệnh đọc, suy luận nội bộ hay secret. Đính chính bằng STEP mới. Context là chỉ mục hiện tại; log này là lịch sử.

## Mẫu cho lần ghi tiếp theo

```markdown
## STEP-NNN — YYYY-MM-DDTHH:mm:ss+07:00 — Tên công việc

- Mục tiêu:
- Git: branch; commit nền; dirty state nếu liên quan.
- Đã thực hiện:
- File/hàm liên quan:
- Quyết định và lý do:
- Kiểm chứng: lệnh, kết quả, artifact hoặc chưa kiểm chứng.
- Trạng thái: hoàn thành / một phần / bị chặn.
- Vấn đề còn lại:
- Bước tiếp theo:
```

Hash commit mới ghi ở STEP sau, tránh tự tham chiếu hash chứa chính dòng đó. Timestamp dùng Asia/Ho_Chi_Minh (UTC+7).

## STEP-001 — 2026-10-24T11:09:59+07:00 — Khảo sát repository và phạm vi

- Mục tiêu: chuẩn bị Markdown và khung Python để người dùng chạy Goal sau.
- Git: main, commit nền `f64e464c04310d0d97ebe60bada7139096875458`, working tree sạch lúc khảo sát; origin đúng repository người dùng cung cấp.
- Đã thực hiện: xác nhận Git root là thư mục con, đọc README, báo cáo/dàn ý ngoài repository; chuyển sang `chore/project-scaffold`.
- File/hàm liên quan: README ban đầu, tài liệu đề xuất nguồn; chưa có hàm nghiệp vụ.
- Quyết định và lý do: giữ Git có sẵn, không init repository mới; không crawl/Docker/tạo Goal vì ngoài phạm vi lượt này.
- Kiểm chứng: `git status --short --branch`, `git remote -v`, `git log -1`; Python host 3.13.12, chưa phải runtime Spark đã kiểm chứng.
- Trạng thái: hoàn thành.
- Vấn đề còn lại: cần tạo scaffold và kiểm chứng trước commit/push.
- Bước tiếp theo: STEP-002.

## STEP-002 — 2026-10-24T11:09:59+07:00 — Tạo scaffold, prompt và tài liệu

- Mục tiêu: context bền vững, code structure rõ, prompt Goal độc lập.
- Git: `chore/project-scaffold`, nền `f64e464c04310d0d97ebe60bada7139096875458`; scaffold chưa commit.
- Đã thực hiện: package/docstrings, README trách nhiệm, env template/gitignore/pyproject; prompt và checklist; context/log/architecture/dictionary/walkthrough/presentation/lab outline; sao đề xuất và đồng bộ ML.
- File/hàm liên quan: `src/air_quality/` chỉ có __init__.py, chưa có function; root/docs/labs/infra/sql/dashboards/scripts/tests/artifacts chỉ scaffold.
- Quyết định và lý do: chưa pin runtime Spark khi chưa khảo sát; không giả public API/CLI/test; sửa link nguồn ngoài repo về provenance thay vì tạo link hỏng. Không sao slide/PDF hoặc cả lab gốc.
- Kiểm chứng: file đã được tạo; kiểm tra cấu trúc, links/config/secret và bản gốc giữ nguyên đang chờ STEP-003.
- Trạng thái: một phần, nội dung scaffold có nhưng chưa nghiệm thu.
- Vấn đề còn lại: xác minh, commit, push, cập nhật checkpoint.
- Bước tiếp theo: chạy kiểm tra phù hợp scaffold và lưu evidence.

## STEP-003 — 2026-10-24T11:11:40+07:00 — Kiểm chứng scaffold và chuẩn hóa Markdown

- Mục tiêu: nghiệm thu structure/tài liệu trước commit.
- Git: `chore/project-scaffold`, nền `f64e464c04310d0d97ebe60bada7139096875458`; thay đổi scaffold staged, chưa có commit mới.
- Đã thực hiện: 36 kiểm tra stdlib/Git cho file/thư mục, TOML/src import, links, nguồn nguyên vẹn, phạm vi ML, env/secret/ignore rules và đúng remote.
- File/hàm liên quan: `artifacts/reports/scaffold-verification.md`, `.gitattributes`; chưa có hàm nghiệp vụ.
- Quyết định và lý do: thêm LF policy cho text trên Windows; đổi Markdown hard break từ hai dấu cách cuối dòng sang backslash trong bản báo cáo sao để giữ hiển thị và pass diff check. Nguồn ngoài repo không sửa.
- Kiểm chứng: 36/36 kiểm tra đạt, 70 local links tồn tại; sau sửa hardbreak, `git diff --cached --check` exit 0. Xem stat/danh sách staged: chỉ scaffold/tài liệu, không secret/data/model.
- Trạng thái: hoàn thành phần xác minh scaffold.
- Vấn đề còn lại: chưa commit/push. Không build wheel, chạy pytest, Docker, API hoặc ML; các kiểm tra trên không chứng minh nghiệp vụ.
- Bước tiếp theo: commit scaffold, push branch và ghi Git checkpoint mới ở STEP-004.

## STEP-004 — 2026-10-24T11:12:28+07:00 — Commit và push scaffold lên GitHub

- Mục tiêu: bàn giao scaffold có version control và context để dùng Goal sau.
- Git: `chore/project-scaffold`, checkpoint mới `763b31a19faf95e8a376eba2d87ce5fe389b6376`; origin tracking cùng hash ngay sau push; working tree sạch trước lượt cập nhật log/context này.
- Đã thực hiện: commit `chore: prepare Python scaffold and persistent Goal context` (44 file); push `git push -u origin chore/project-scaffold`; không tạo PR/merge.
- File/hàm liên quan: toàn bộ scaffold, sau đó cập nhật P0/context/log ghi checkpoint; chưa có hàm nghiệp vụ.
- Quyết định và lý do: lưu hash commit scaffold ở bản cập nhật kế tiếp, không tự tham chiếu commit chứa hash của chính nó.
- Kiểm chứng: commit thành công; push trả new branch và thiết lập upstream; `git rev-parse HEAD` bằng `git rev-parse origin/chore/project-scaffold`, status sạch trước cập nhật tài liệu. Lần push trong sandbox lỗi DNS; retry với quyền mạng được duyệt đã thành công.
- Trạng thái: P0 hoàn thành; bản ghi checkpoint này sẽ commit/push tiếp bằng commit docs. Xem Git thực tế để biết hash tài liệu mới nhất.
- Vấn đề còn lại: P1–P6 chưa triển khai; interval semantics/API/runtime và ML vẫn cần kiểm chứng. Không có Goal/Docker/API/ML được khởi chạy trong lượt chuẩn bị.
- Bước tiếp theo: kiểm tra cuối và push commit docs; sau bàn giao chờ người dùng giao Goal, đọc context/plan/log rồi bắt đầu P1 trên nhánh triển khai từ scaffold.

## STEP-005 — 2026-10-24T15:40:39+07:00 — Bắt đầu Goal, khảo sát API và môi trường

- Git: tạo `feat/air-quality-lakehouse` từ `81ab9f2f0163a6cf600b1c56e66ae00a26d68faf`, scaffold có đủ. Người dùng đã giao Goal implement; không thu hẹp phạm vi.
- Đã đọc AGENTS/context/plan/log/GOAL_PROMPT và lab stock trong workspace cha. Xác nhận OpenAQ key cũ dùng được; cấu hình .env ignored, không log key.
- Phát hiện: /hours là series mean nguồn, raw interval/cadence chưa cùng ý nghĩa; giữ series riêng và dùng target nguồn có ghi rõ. Bốn live contract test đã pass sau sửa giả định lượng tử hóa value; coverage nguồn bất thường không được tin trực tiếp.
- Kiểm chứng: metadata + raw/hours payload ở data/discovery; report `artifacts/reports/collector-checkpoint.md`.
- Trạng thái: tiến triển P1; version matrix/runtime chưa kiểm chứng, chưa hoàn thành P1.
- Bước tiếp: Collector/P2 và backfill.

## STEP-006 — 2026-10-24T15:40:39+07:00 — Collector và kiểm thử có ACK/checkpoint

- Git: `feat/air-quality-lakehouse`, nền `81ab9f2f0163a6cf600b1c56e66ae00a26d68faf`, code chưa commit lúc ghi.
- Đã thực hiện: settings/env, UTC/envelope v1, retry/rate limiter SQLite, raw page archive, ACK/checkpoint, publishers JSONL/Kafka, CLI inspect/backfill/live/replay, lab01/02 và unit/live tests.
- Kiểm chứng: 17 unit passed; 4 live passed (không skip), pip editable build/install + pip check; inspect thật 6 hàng. Lỗi test tmpdir sandbox được giải quyết bằng basetemp trong artifacts/local. Lỗi marker nhầm tên thư mục và giả định rounding được sửa có bằng chứng.
- Backfill đang chạy: exec session `21843`, command/tiến độ trong artifacts/local/backfill.log và SQLite; không restart nếu process còn sống. Raw/data ignored; tổng row ACK chưa là Silver count.
- Quyết định: sink identity thuộc job ID để capture file không đánh dấu đã gửi Kafka; protocol interface không phải hàm nghiệp vụ giả.
- Trạng thái: Collector đã kiểm chứng file/API; Kafka chưa kiểm chứng broker thật. Goal còn toàn P2–P6.
- Bước tiếp: dựng broker/REST catalog/MinIO/Spark/Trino, đưa lịch sử đã thu qua Kafka.

## STEP-007 — 2026-10-24T15:40:39+07:00 — Sửa Docker runtime socket theo quyền người dùng

- Lỗi ban đầu: backend crashed initializing inference socket; CLI start/info đang chờ ở sessions 16316/15755. Không coi timeout quan sát là process đã chết.
- Người dùng xác nhận cho phép sửa riêng lỗi Docker ngoài repository. Dừng Desktop bằng CLI; unlink/reparse delete socket lỗi 1920. Sau kiểm tra absolute paths, sao lưu thư mục run trong cùng Docker root, tạo run sạch, start lại. Không sửa settings hoặc volumes/images.
- Kiểm chứng: start session 65016 exit 0; Docker engine 28.4.0, 16 CPU/RAM ~7,46 GiB; các session cũ 16316/15755 đã terminal, không còn chờ. Không có container chạy trước khi dựng dự án.
- Trạng thái: blocker Docker đã giải quyết; backup runtime sockets giữ nguyên.
- Bước tiếp: image tag/digest verification và Compose giới hạn RAM, tiếp tục Goal.

## STEP-008 — 2026-10-24T15:49:35+07:00 — Checkpoint GitHub và backfill nguồn hoàn tất

- Git: `feat/air-quality-lakehouse`, Collector commit `301ab9ebb934ff4ff6644c6f92adb43ac40880ad` đã push; draft PR https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality/pull/1 đã tạo/attach, chưa merge.
- Kiểm chứng: session backfill21843 exit0; profiler67325 exit0; 202.041 bản ghi nguồn duy nhất gồm raw/hours bốn sensor, không trùng khóa trong JSONL. 20 unit pass sau bổ sung profiler.
- File/hàm: observability/coverage.py (jsonl_events/profile_events), evidence.py, CLI profile; artifacts/reports/source-coverage.json và backfill-180d.md. Code profiler còn chưa commit lúc ghi STEP.
- Phát hiện: hourly availability 91,597–93,981% trên 4.320 bins, gap hourly tối đa87h. Coverage metadata nguồn không dùng làm chất lượng; không nhầm source count với Silver count.
- Trạng thái: thu thập nguồn180ngày và profile đã có bằng chứng; Kafka/stream/lưu trữ/ML vẫn chưa nghiệm thu.
- Bước tiếp: đưa source archive qua Kafka, đối chiếu Silver với profile; tiếp tục toàn Goal.

## STEP-009 — 2026-10-24T15:49:35+07:00 — MinIO source build để giữ kiến trúc

- Docker engine đã sẵn sàng sau STEP-007. Kiểm tra image tags/version, DockerHub MinIO và Quay tag thử đều401, không đổi sang object store khác.
- Đã đối chiếu README upstream source-only và GitHub release API: RELEASE.2025-10-15T17-29-55Z → commit9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a.
- File: infra/minio/Dockerfile, README, root .dockerignore allowlist. Build Go1.24.9 chỉ là dependency MinIO, Python application giữ nguyên. LICENSE được copy vào image.
- Tiến trình: session69048, `docker build --progress plain -f infra/minio/Dockerfile -t air-quality-minio:2025-10-15 .`, log artifacts/local/minio-build.log; đang download/compile khi ghi. Không restart khi handle còn sống.
- Trạng thái: build chưa có kết quả terminal; runtime compatibility chưa được khẳng định.
- Bước tiếp: poll build, xác nhận minio --version/health, viết Compose cùng Kafka/REST catalog/Trino/Spark/Superset.

## STEP-010 — 2026-10-24T15:53:08+07:00 — Xác minh source profiler và image MinIO

- Git nền301ab9e, draft PR#1 tiếp tục; code profiler và infra chuẩn bị commit riêng.
- Kiểm chứng: 21 unit pass/4 live skip ở lần offline mới nhất; 4 live pass riêng ở STEP-006. Thêm fixture bốn hàng public nguồn với attribution/provider/licenses, không auth header; fixture shape test offline gọi production make_event/profile_events.
- MinIO build69048 exit0, binary --version và license test exit0; pin thêm Go image digest và cached rebuild exit0. Image `sha256:a8835691de731cd242e9246af0212b29e887164dfcf69615f6fd669fc01960e0`, 115590900 bytes. Binary hiển thị DEVELOPMENT.GOGET, không tự báo tag release; provenance là source commit và build recipe.
- File: .dockerignore, infra/minio/Dockerfile/README, artifacts/reports/minio-source-build.md; profiler report và code như STEP-008. Chưa test S3/object persistence/catalog.
- Trạng thái: backfill nguồn/Collector đã có bằng chứng, dependency MinIO build đã có; toàn Goal vẫn active với P2–P6 còn việc. Các process dài trước đều terminal; không có process cần resume lúc ghi.
- Bước tiếp: commit/push các checkpoint rồi dựng Compose project riêng và Spark/Iceberg, xử lý dữ liệu thật đã thu qua Kafka.

## STEP-011 — 2026-10-24T16:45:35+07:00 — Stack Docker và Spark/Trino cùng catalog

- Nền Git c5ab9fa đã push; working tree triển khai P2/P4/dashboard chưa commit lúc ghi.
- Dựng Compose project air-quality-lakehouse: Kafka3.9.1, MinIO source build, REST catalog1.6.0 SQLite persist, PostgreSQL16.9 metadata Superset, Trino476, Superset4.1.2. Python3.11/Java17.0.20.1/Spark3.5.6/Iceberg1.9.2 runtime build thành công, lock Python/Java xuất từ image.
- Lỗi đã tìm/sửa: catalog image UID1000 không ghi được volume root; init volume owner1000, không xóa DB/volume hoặc chạy catalog root. Job trước fail DNS khi catalog restart, sau readiness check/owner fix smoke ghi thật và Trino đọc cùng hàng thành công.
- File: infra/compose.yaml, infra/spark/superset/trino, operations.py/session.py. Không dump env/credential vào log.
- Bằng chứng: spark-smoke.json, runtime-build.log; core-start86202/runtime-build17433/smoke12444 đều terminal0.

## STEP-012 — 2026-10-24T16:45:35+07:00 — Source→Kafka→Iceberg reconciliation và Spark quality tests

- Drain source giữ ingest_mode backfill và event_id, Kafka ACK202.041 records; session41893 terminal0. Host unit25pass ở lần gần nhất (Collector/drain/coverage/operations), 4 API live pass ở checkpoint trước.
- Structured Streaming availableNow session77874 terminal0, 11 micro-batches. Bronze=Silver=202.041; từng sensor/resource khớp source. Gold17.280 hourly bins, 1.184 missing null; daily724, freshness8. Reconciliation đã gắn snapshot IDs cụ thể và Trino time travel count để không nhầm với bảng live đang tăng.
- Sáu integration tests Spark/Iceberg thật pass: duplicate/correction, late/gap/daily, invalid correction, quarantine missing period, UTC/unit, replay isolation. Lần đầu fixture offset monotonic bị Catalyst coi nondeterministic; sửa fixture thành offset input cố định như Kafka, không nới assertions.
- File: processing/transforms/tables/jobs, collector/archive, tests/integration/test_lakehouse.py. Bằng chứng reports/lakehouse-history-reconciliation.json và local/tests-spark.xml. Test58712/reconciliation92754 terminal0.

## STEP-013 — 2026-10-24T16:45:35+07:00 — Dashboard thật, native export/import và continuous pipeline

- Python API provision database/datasets/5charts/layout idempotent. Snapshot Playwright xác nhận charts render, data APIs200, giờVN, nhãn tiếng Việt, số format rõ, gaps null. Sửa rolling range tới now vì Last7days mặc định chỉ ngày đã kết thúc.
- Native export11YAML files sạch secret trong dashboards/export; ZIP ignored. import_native chạy OK, giữ UUID. Browser session airquality Chrome16680 đang mở để kiểm chứng; auth state/cookies chỉ ở output/playwright ignored, không in/log token.
- Collector/processor continuous đã khởi động qua Compose, start45521 terminal0 nhưng containers là services đang sống. Collector checkpoint/limiter volume collector_state Linux riêng; không chạy manual heavy Collector host song song cùng key. Processor resume checkpoints/spark/live và heartbeat30s. Source mới đã vào freshness (PM2.5/PM10 có mốc riêng).
- Runtime locked rebuild37744 đang export image ở quan sát gần nhất; cần poll đúng handle trước khi restart/bắt đầu ML. Thêm NumPy1.26.4 cho ML, Java/JAR SHA256 pin, dependency layers cache. Chưa train ML.
- Bước tiếp: cập nhật docs/labs, verify restart persistence, commit/push stack; sau đó RF/persistence+metrics+prediction/dashboard, pruning/compaction, lab06/07 và presentation guide. Goal vẫn active đầy đủ.

## STEP-014 — 2026-10-24T16:58:47+07:00 — Restart persistence và ML thật

- Nền c5ab9fa, nhánh feat/air-quality-lakehouse; checkpoint stack/ML working tree chưa commit.
- Runtime locked rebuild37744 terminal0, lock Python xuất lại có NumPy1.26.4. Restart19324 terminal0: stop core/start giữ volumes, trước/sau Bronze214381/Silver202537/hourly17316/daily724/freshness8 bằng nhau; sau processor resume vẫn bằng nhau, Silver duplicate keys0. Report restart-persistence.json.
- ML feature tests84764 terminal0:5pass exact-hour lag/gap/availability/label/purge/metrics. Train34402 terminal0 trên Gold snapshot5061425689190597954: RF version rf-f0077526710fd81e, seed42,numTrees30, depth8 chọn bằng validation cho cả2 trạm, test giữ lại. Model binary ở model_data, manifest/predictions/metrics thật.
- ĐHBK train/val/test2317/513/555: RF MAE11.3942 RMSE16.6638; persistence MAE11.7468 RMSE15.0972. Nhân Chính2559/648/649: RF MAE6.7809 RMSE9.4208; persistence MAE5.7281 RMSE7.2831. Không tuyên bố thắng baseline; đây là retrospective snapshot backtest. Report ml-evaluation.json.
- README/architecture/dictionary/labs index/module README đã cập nhật theo implementation; labs06/07/demo/presentation còn đang viết. CLI train/predict/benchmark đã code, predict chưa chạy. Dashboard ML panels code đã bổ sung nhưng chưa provision/visual QA.
- Benchmark52090 fail assertion sum(double) trước/sau rewrite vì thứ tự cộng floating point; không xóa namespace cũ. Sửa SUM decimal xác định và thêm exceptAll hai chiều kiểm nguyên hàng. Rerun9598 đang sống, log artifacts/local/benchmark-second.log.
- Processor/Collector hiện paused để giữ RAM cho Spark jobs; core healthy. Cần resume Collector/processor sau ML/benchmark, predict khi hours đủ mới; test6 ML mới thêm forecast retry/actual enrichment còn chưa chạy.
- Bước tiếp: poll benchmark9598, test ML bổ sung, operational forecast+ML dashboard, hoàn thiện docs/snippets/links/secret; commit/push và cập nhật PR#1. Goal active.

## STEP-015 — 2026-10-24T17:10:35+07:00 — ML operational, benchmark và lỗi concurrency catalog

- Nền c5ab9fa, working tree chưa commit. Benchmark9598 terminal0: bản sao202537 hàng thật,28→7files,10515307→9327132bytes; tháng7 chạm4/28 trước và1/7 sau. exceptAll hai chiều0, Spark/Trino time travel cùng202537. Client median2.178→2.204s, không claim tăng tốc. Report iceberg-benchmark.json, namespace experiment_20261024_095728 giữ snapshots.
- Test ML39114 fail ở forecast_actual commit khi dashboard đọc cùng lúc: catalog log xác nhận SQLITE_BUSY. Bật JDBC URI journal_mode=WAL & busy_timeout30000 trên DB cũ, restart catalog giữ bảng/count. Test72743 terminal0:6pass gồm retry giữ forecast đầu và actual correction. Không xóa dữ liệu failed test, không retry commit Unknown mù.
- Trino476 view API gọi REST1.6.0 trả lỗi load view. Đối chiếu source476 có property view-endpoints-enabled, tắt đúng property và restart riêng Trino65245 terminal0. Bảng Iceberg không đổi; Superset virtual datasets tiếp tục SQL. New virtual dataset cần refresh metadata cả lần tạo, đã sửa provision.
- Ingest/predict84146 terminal0: dữ liệu giờ10:00UTC, issue10:06:41UTC, target11:00UTC,2trạm operational. Report operational-forecast.json; forecast_actual actual chưa có giữ null. Model thật load lại từ volume.
- Dashboard8charts/native17YAML đã provision, requests994..1001 chart APIs đều200, screenshot dashboard-final.png đã xem đủ curves/metrics/operational2rows. Đang bổ sung format2dec và Gold-left-grid cho null gaps backtest, cần chụp lại cuối. Browser riêng airquality, auth ignored.
- Full unit+Spark integration86924 đang chạy; logs artifacts/local/tests-full.log. Collector sống, processor paused cho Spark jobs; phải resume cuối. Labs06/07/demo/walkthrough/script trích6snippets đã viết, links/status/secret/diff còn kiểm trước commit/push.

## STEP-016 — 2026-10-24T17:25:37+07:00 — Nghiệm thu cuối và Git base đã thay đổi

- Code checkpoint b7a544a và fix ba600f8 đã commit local, chưa push. Unit25pass, Spark13pass+4live skip ở tests-final76872 terminal0;4API live đã pass riêng trước đó. Test mới thêm nullable Bronze schema migration, original_ingested_at replay, stale suppress/model-after-issue guard, null metric guard.
- Replay47400 terminal0:168 public hourly events → Kafka topic riêng → Bronze/Silver168, Gold grid672, original_ingested_at168 được bảo toàn; report replay-isolation.json. Forecast retry61695 terminal0:2operational predictions giữ issued_at/value đầu tiên, report forecast-idempotency.json.
- Native import HTTP200 trước đó vẫn làm16layoutnodes dù chỉ8charts. Xem source Superset4.1.2 phát hiện meta.uuid bị thiếu: bổ sung chart_uuids đọc native export chính thức, layout giữ UUID. Provision/import82773 terminal0 và assert8nodes/8uniqueIDs/8UUID; chartrequests1393..1400 đều200. Screenshot cuối dashboard-final.png, không giữ bản lặp làm proof cuối.
- Processor69207 resume terminal0, Collector đang sống. Live status xác nhận7nativehealthchecks+catalogHTTP200,8daemons running, init exit0, Silver duplicate0; live-final-status.json.
- verify_repository: syntax/TOML/links/diff và credential thực tế scan sạch; source fingerprint/JUnit/UI trong final-verification.json. Script trích6snippets đã chạy lại đúng source; labs01–07/demo/architecture/dictionary/walkthrough hoàn thiện.
- GitHub PR#1 đã được merge bên ngoài tác vụ lúc09:08:15UTC vào main78fffbb; fetch xác nhận tree main bằng c5ab9fa (không có thay đổi cần mất). Không reopen/merge/forcepush. Sau commit docs sẽ tạo nhánh feat/lakehouse-ml-completion từ main và cherry-pick các commit local mới để mở draft PR tiếp theo; giữ nhánh cũ.
- Bước tiếp: commit docs/evidence, chuyển base sạch như trên, push/new draft PR/attach, đồng bộ context Git cuối. Goal chưa đánh complete trước khi bàn giao Git xong.

## STEP-017 — 2026-10-24T17:29:28+07:00 — Draft PR#2 và guard MERGE null trước bàn giao

- PR#1 merged main78fffbb có tree giống c5ab9fa. Đã giữ nhánh cũ, tạo feat/lakehouse-ml-completion từ main và cherry-pick b7a544a→10347f8, ba600f8→89594df,99d2ceb→d9a2bcf. Source fingerprint không đổi256c3f101f8f17ef133ab4b807fe9d77adb48f017560879182f26277fc6c422e. Không rewrite/forcepush/deletebranch.
- Đã push nhánh mới và tạo/attach draft PR#2: https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality/pull/2, base main/head đúng, OPEN+draft. PR#1 giữ nguyên đã merge.
- Rà code cuối phát hiện2edge cases MERGE: null series_kind không được coi key hợp lệ; ingested_at null cũ không match điều kiện > nên correction hợp lệ không phục hồi. Bổ sung kiểm mọi thành phần SILVER_KEYS và null-safe ordering, test quarantine/idempotency/recovery. Không liên quan nguồn thật hiện đã tải (đều valid), nhưng cần invariant khi có dữ liệu lỗi.
- Processor tạm pause lần nữa cho test20601, log artifacts/local/tests-final-null-guards.log; Collector/core vẫn chạy. Sau test phải resume processor, cập nhật reports/source fingerprint/snippets, commit/push fix+metadata, chốt Goal nếu đủ bằng chứng. Context/README/AGENTS/Goal prompt cập nhật PR#2.

## STEP-018 — 2026-10-24T17:35:01+07:00 — Kiểm chứng toàn bộ và bàn giao draft PR#2

- Code checkpoint e18e0b0 (fix null keys/timestamp correction) trên feat/lakehouse-ml-completion. New test20601 lần đầu bắt rejected duplicate do MERGE source chưa dedup; đã sửa latest_per_key(event_id) trước quarantine. Rerun26515 terminal0:25unit+14Spark pass,4API live skip;4API live đã pass riêng trước đó. Giữ failure log để trace, không đổi assertion.
- Processor12624 resume terminal0, continuous checkpoint tiếp tục; Collector/core sống. Toàn bộ criteria P1–P6 có proof: source/history reconciliation, duplicate/correction/late/gaps/restart/null guards, ML leakage/baseline/operational+retry/actual,8charts native import UUID, pruning/compaction/time travel. Source code fingerprint cập nhật trong final-verification.json;6snippets đã regenerate.
- PR#2 OPEN+draft đã attach; Git delivery dùng nhánh mới từ main78fffbb, không sửa PR#1 merged hay lịch sử đã push. Checklist và context được đồng bộ, final docs/evidence chuẩn bị commit/push cuối; sau xác nhận remote đồng bộ và tree sạch mới mark Goal complete.
- Giới hạn bàn giao: RF không thắng persistence nhất quán; predict theo lần gọi; backtest không giả historical availability; raw physical interval chưa rõ, dùng source/hours;2station/local small scale, không claim compaction làm query nhanh hơn.
- Tiếp tục sau bàn giao: dùng README/docs/demo/labs, không tự tạo Goal lại cho cùng công việc. Khi người dùng yêu cầu mở rộng, kiểm Git/PR/toolGoal hiện tại trước; không tự merge PR hoặc xóa volume.

## STEP-019 — 16/12/2026 — feat/kappa-lakehouse-enhancement từ main f39b307
PR #2 đã merge. Tạo branch local và khung final-report, course-requirements-audit theo phê duyệt. Tiếp theo kiểm tra runtime. Không commit/push.

## STEP-020 — 16/12/2026 — feat/kappa-lakehouse-enhancement, base f39b307
- Baseline .venv Python 3.13, pytest tests/unit -q 25 passed. Docker ARM64 8 CPU, 4106604544 bytes. Debian thiếu JRE 17.0.20.1. Build thành công với 17.0.21.1, pin lại phiên bản và suy ra JAVA_HOME. Đồng bộ runtime lock từ /opt/runtime-requirements.lock.
- Redis health đạt. processing/streaming_agg.py dùng file sink Parquet cục bộ bền vững cho hai query cùng JVM để giảm tải catalog. Test Spark thật: watermark tới 12h, loại 07h, nhận 13h, 5 giờ hợp lệ trung bình 31. Re-run batch cùng version, restart và Append được kiểm tra. Tiếp theo đối soát qua Kafka.
- Advanced analytics và rolling feature tests cùng streaming: 8 passed, 1 deselected (test cần Iceberg), 4 cảnh báo distutils. Chạy suite đầy đủ riêng. Không dùng kết quả này thay toàn bộ suite.
- Synthetic replay_mac01 1200 ACK, không rejected/dead letter. Train hai mô hình replay riêng. Suite đầy đủ phát hiện lỗi storage và fixture forecast dùng đường dẫn cũ. Đang sửa và chạy lại.

## STEP-021 — 16/12/2026 — feat/kappa-lakehouse-enhancement, base f39b307
- Suite đầu 16 pass, 2 fail, 4 live skip. Iceberg SHOW CREATE TABLE trả CLUSTERED BY ... INTO 4 BUCKETS. Đổi test kiểm tra REST partition-spec theo source-id, giữ nguyên yêu cầu 4 bucket. Fixture forecast dùng manifest config.FEATURES và model_root/<namespace>. Rerun hai test reconciliation và forecast đạt.
- Bảy cấu hình scripts/run_scalability.py, từ 1.000 đến 50.000 event tổng hợp. Số valid khớp ACK. Có dữ liệu CPU và RAM theo container. Xem artifacts/reports/scalability-benchmark.md. Health ghi 5 hàng, 1.220 cửa sổ khớp. Historical scan hai lần nên cache input trong batch.
- Suite sau sửa: docker compose run spark python -m pytest tests/integration --run-integration với AQ_REHEARSAL=replay_mac01 đạt 20 passed, 4 live skipped, 10 warnings trong 131,20s. Restore bảng kiểm thử 1.000 hàng khớp hai chiều. Replay mẫu thật có 4 ACK, 4 parsed. S3 reader list/head thành công, PutObject bị từ chối. Tiếp tục fault và BI.

## STEP-022 — 16/12/2026 — Khôi phục sau gián đoạn, feat/kappa-lakehouse-enhancement từ f39b307
- Giữ nguyên 22 file tracked sửa và 38 file mới. Không có test/benchmark/browser script còn chạy. BI, Redis, MinIO, catalog đang chạy. Kafka dừng theo lịch chuyển profile. Recovery riêng đã dừng sau khi xác nhận 16 event đủ, 4 khóa Silver. Không chạy lại.
- Trino trả 4 giá trị mẫu và 88 backtest. Viewer đọc 9 chart HTTP 200, tạo database HTTP 403. Browser có 1/9 POST HTTP 400 dù metadata đọc được. Tiếp tục xác định chart và kiểm tra lại trình duyệt, hoàn thiện tài liệu.

## STEP-023 — 16/12/2026 — Phase C, feat/kappa-lakehouse-enhancement từ f39b307
- Dashboard replay_mac01 có 8/9 POST thành công ban đầu. Export dataset operational có columns rỗng vì SQL lọc trước khi Superset suy schema. Chuyển lọc mode sang chart, giữ backtest tách biệt. Test unit mới pass. Script Chrome kiểm tra từng slice_id. Sau provision, 9/9 HTTP 200, 0 alert, ảnh output/playwright/kappa-verified.png. Không thay thế ảnh lỗi cũ.
- Kiểm tra YAML, Compose config --quiet và pip check đạt. Không chạy lại fault hoặc benchmark. Bổ sung security, recovery, trino-replay, dashboard-browser, báo cáo bốn phần, 11 bài học, ma trận, demo và hướng dẫn review. Hạn chế còn lại trong docs/course-requirements-audit.md. Dừng cho nhóm review, chưa stage/commit/push/PR/merge.

## STEP-024 — 16/12/2026 — Dashboard Environmental Intelligence, feat/kappa-lakehouse-enhancement từ f39b307
- Thêm scripts/intelligence.py và dashboards/intelligence (CSS, hướng dẫn), scripts/check_intelligence.py, tài liệu demo và artifacts/reports/intelligence-viewer.json. Superset dashboard ID 2 dùng bốn dataset hiện có, chart 10–26 độc lập. Dashboard 1 vẫn có 9/9 POST 200, không sửa chart gốc.
- Sửa nền Markdown và lề sau kiểm tra ảnh laptop. Loại request danh sách filter không có slice_id khỏi tập chart, vẫn kiểm HTTP. Chờ đủ ID sau khi Apply để tránh nhầm phản hồi tới muộn. Chrome viewer 1366×820 có 17/17 kết quả không rỗng, 12 canvas, chiều ngang 1366. Lọc trạm/chất áp dụng 11 chart, khoảng 02–05/01 cho 9 chart với 3 mốc ngày. Ảnh output/playwright/intelligence.png.
- Giữ số event Bronze và các kết quả thử nghiệm theo artifact. Chỉ dùng replay, không chạy lại training/benchmark/recovery. Giữ diff local cho review.

## STEP-025 — 17/12/2026 — Đồng bộ main và kiểm tra lỗi build Java Windows

- Người dùng yêu cầu sửa lỗi build, xác minh có phải lỗi merge/client và đẩy kết quả lên main. Branch `main`, nền ban đầu `f39b307`, tree sạch. Fetch thấy remote `a53286b` gồm PR #4 và commit `4389c21`; fast-forward giữ nguyên toàn bộ phần Kappa/Redis của nhóm.
- Pin Java cũ `17.0.20.1+1-1~deb12u1` không còn được APT trong log cung cấp. `4389c21` đã cập nhật pin `17.0.21.1+2-1~deb12u1` và JAVA_HOME đa kiến trúc; diff Dockerfile giữa commit này và merge `a53286b` rỗng. Log dùng code cũ, không có bằng chứng merge làm mất bản sửa.
- Kiểm chứng trên Windows Docker Desktop Linux amd64: full image build exit 0, Java 17.0.21.1/Python 3.11.13/Spark 3.5.6; container không mạng/không volume project chạy pip check và Spark SUM(range(5))=10, exit 0. Unit 29 passed. Xem `artifacts/reports/java-runtime-build-recovery.md`; raw log/script ở artifacts/local ignored.
- Bổ sung README cập nhật checkout trước build và hướng dẫn lỗi APT; đồng bộ context/plan. Không thay code Dockerfile vốn đã sửa upstream, không chạy lại E2E/live hoặc sửa volumes. Chuẩn bị commit tài liệu/bằng chứng trên nền `a53286b` và push main theo yêu cầu rõ ràng của người dùng; trạng thái push kiểm bằng remote trước bàn giao.

## STEP-026 — 17/12/2026 — Sửa quyền metadata Trino để tạo dashboard Windows

- Branch `main`, commit nền `a091e57` (STEP-025 đã push và remote đồng bộ), tree sạch lúc nhận log mới. Superset HTTP 422 báo không tìm thấy daily; query trực tiếp có 32 hàng. Log và SQLAlchemy get_table_comment tái hiện Access Denied trên system.metadata.table_comments.
- Thêm SELECT đúng bảng metadata cho airquality/analyst trong infra/trino/rules.json; restart riêng Trino. Reflection trả comment null hợp lệ, provision dashboard thành công: ID 1, 6 chart, 4 dataset. Viewer metadata/chart API 200, API dữ liệu cả 6 chart 200 với 336/336/4/4/32/12 hàng; viewer tạo database 403.
- Kiểm tra cả hai user đọc comment được, Bronze và system.runtime.queries vẫn bị từ chối. Giữ nguyên trạng thái Collector đang healthy/processor đã dừng; không chạy thêm Spark hoặc thay volumes. Không có forecast/model tables nên không tạo chart ML cho live. Chưa kiểm ảnh browser.
- README/security và artifacts/reports/superset-metadata-permission-recovery.md ghi cách xử lý. Export Windows tự sinh được lưu artifacts/local ignored rồi phục hồi bản export tracked ban đầu, giữ nguyên cấu hình nhóm. Tiếp theo kiểm unit/repository, commit/push bản sửa và xác nhận remote theo yêu cầu sửa/main trong phiên.
- Kiểm tra trước commit: 29 unit passed (0,41s); verify_repository kiểm 190 file, syntax/TOML/links/secret/diff pass. Fetch xác nhận main remote còn ở nền a091e57. Bản sửa chỉ gồm một rule metadata và tài liệu/bằng chứng liên quan.

## STEP-027 — 18/12/2026 — Intelligence tái lập theo namespace và README máy mới

- Branch main, commit nền 6702df1 (STEP-026 đã push). Xác minh nhánh Kappa là ancestor của main; script/CSS/README giao diện chưa bị mất khi merge. Người dùng giữ quyền tự chạy dịch vụ/dashboard, yêu cầu sửa code và README để tái lập. Giữ nguyên các thay đổi local ở dashboards/air-quality-spec.json và dashboards/export, không stage cùng nhiệm vụ.
- Chuyển logic Intelligence sang src, wrapper gọi CLI. Lệnh dashboard mặc định Intelligence, --style basic giữ UI cũ; --namespace dùng live hoặc replay riêng. Mỗi namespace có slug/dataset/chart riêng và upsert bằng tên; không dùng ID cache hoặc snapshot Mac. Thiếu hourly/rỗng báo bước cần làm; thiếu ML/telemetry ghi rõ trạng thái; operational được tách khỏi backtest. Không nhập số benchmark/recovery từ report cũ làm số liệu máy mới.
- README Windows có đường live hiện hữu, đường keyless tạo replay/process/train/BI/viewer, mở lại không tạo dữ liệu mới, bảo toàn .env/volumes. Hướng dẫn Intelligence/demo macOS và công cụ viewer/browser được cập nhật theo state namespace, không ép 17 chart hoặc mốc ngày cũ.
- Kiểm offline: 41 unit passed (0,44s), gồm 12 case mới dùng metadata fixture/API giả lập; bốn lệnh --help chạy được trên Windows, chưa chạy Docker/Superset/ingest/train/browser theo yêu cầu. verify_repository đã pass syntax/TOML/links/secret/diff; source fingerprint 50e8c1b5474fc9b8f167eacedb7f265f81315715379f2af8866f92172d95d004. Xem artifacts/reports/intelligence-reproducibility.md về giới hạn. Kiểm lại repo sau ghi log trước commit/push.

## STEP-028 — 18/12/2026 — README tập trung hai lệnh mở dashboard

- Branch main, commit nền 8907b86 (STEP-027 đã push). Người dùng yêu cầu README đơn giản như hai lệnh đã gửi. Rút README còn 25 dòng: mô tả ngắn, hai lệnh, URL, tài khoản và liên kết tài liệu.
- Chuyển nguyên hướng dẫn dài sang docs/reproducibility.md, sửa đường dẫn tương đối và các liên kết từ demo/lab/Intelligence. Giữ điều kiện cần môi trường và dữ liệu live để hai lệnh có ý nghĩa; máy mới được dẫn thẳng tới cài đặt/tạo demo.
- Chỉ đổi tài liệu; không chạy dịch vụ/dashboard, không sửa code hoặc export local. Kiểm links/syntax/secret/diff bằng verify_repository trước commit; không chạy lại unit cho thay đổi văn bản.

## STEP-029 — 18/12/2026 — Điều tra ĐHBK thiếu số đo và sửa UI Intelligence

- Branch main, nền 8ba2c77 (STEP-028 đã push). Người dùng yêu cầu điều tra/sửa/push main, tiếp tục giữ quyền tự chạy lệnh dịch vụ. Các export local trước lượt được giữ nguyên, không stage. Rà code độc lập bằng researcher read-only; root đọc tab Superset và query Trino, không provision hoặc chạy pipeline.
- Gold live kỳ 10–17/12: Nhân Chính 336/336 ô hợp lệ; ĐHBK 0/336, quality_flags missing. Freshness không có ĐHBK. Bản thu live 16–17/12 trả 0 cho cả hai sensor ĐHBK/resources; metadata cache location ghi mốc cuối 19/11 UTC. Không suy nguồn hiện tại từ cache cũ, không tạo dữ liệu thay thế. Chi tiết trong artifacts/reports/dashboard-station-audit.md.
- Sửa KPI chỉ đếm trạm/sensor có value; thêm availability/cảnh báo trạm toàn null và tên trạm ở bảng giờ thiếu. Giữ tên chart nội bộ cũ, thêm sliceNameOverride để không lộ hậu tố; bật markerEnabled/markerSize đúng plugin cho điểm đơn lẻ; giữ null/gap. Tăng không gian banner/KPI và font responsive. Công cụ browser kiểm thêm tiêu đề, clipping và availability notice.
- Kiểm offline 43 unit pass; query trực tiếp công thức KPI trả 1 trạm/2 sensor, availability đúng 0/336 và 336/336. Kiểm DOM banner cũ ở 1736×983 không thấy overflow holder; bản UI mới chưa apply/kiểm ảnh vì người dùng tự chạy dashboard. Không khởi động/restart/ingest/train. Kiểm syntax/links/secret/diff trước commit, rồi push main theo yêu cầu.

## STEP-030 — 18/12/2026 — Thay trạm thu, bỏ dashboard dư và polish bản cũ

- Branch `main`, commit nền `3f22e70` (STEP-029 đã push). Khôi phục Git/context/plan và xác nhận diff export sẵn có của người dùng; không stage/reset các file này. Người dùng đồng ý đổi trạm và yêu cầu bỏ đúng Environmental Intelligence live, giữ/polish dashboard cũ; quyền push main vẫn còn từ yêu cầu sửa trước.
- Đọc OpenAQ location2161292 và hai sensor7772032/7772048; nguồn có số đo cuối 18/12 02:00UTC. Audit180ngày chỉ đọc trả PM2.5 1565/4320 giờ hợp lệ, PM10 1373/4320, chưa chứng minh đủ ML splits. Ghi replacement-station-coverage.json; không ingest Kafka, không start/restart Collector/processor/Spark, không train hoặc sửa volume.
- Registry active Lưu Quang Vũ + Nhân Chính; legacy ĐHBK giữ ID/tên. Normalize nhận KNOWN; full Gold refresh và advanced analytics không bỏ legacy đã quan sát. Replay mẫu tháng10 dùng KNOWN, giữ fixture nguồn thật nguyên bản. Train live lọc active PM2.5 và hash sensor IDs; predict từ chối manifest dùng danh sách trạm cũ. Thêm Spark regression lịch sử qua refresh, chưa chạy runtime case này.
- API local xác minh ID1/slug air-quality-hanoi là dashboard cũ. Export native ID2 vào artifacts/local/retired-intelligence-20261218T081132681318Z trước DELETE; danh sách cuối chỉ còn ID1. Không xóa chart/dataset dùng chung. Thêm migration backup/trước xóa trong live provision; CLI mặc định basic và alias/wrapper Intelligence cùng trỏ bản này. Đổi SQL dataset lọc active ở live, KNOWN ở replay; giữ ID/upsert ổn định, nhiều lần provision vẫn chart1–6.
- Áp dụng polish trực tiếp vào ID1: font có đủ dấu tiếng Việt, card teal, banner gọn có thông báo Lưu Quang Vũ chưa có số đo đã xử lý, marker đúng plugin, title override/đơn vị, bỏ nhãn trục chồng, nhãn và format monitoring. Export mới ở artifacts/local/basic-final; không ghi đè diff dashboards/export hoặc spec của người dùng. Chrome thấy hai line và bốn bảng, không có error alerts; giữ tab dashboard chính mở.
- API/Trino audit tại artifacts/reports/basic-dashboard-migration.json: Gold vẫn Nhân Chính336 valid + ĐHBK336 null, chưa có trạm mới trong lakehouse. Không coi việc đổi registry hoặc đọc API là hoàn tất pipeline/ML mới. Hướng dẫn station-migration cho người dùng tự thu/process/train; README giữ hai lệnh và đổi URL, reproducibility/demo/lab/architecture/data dictionary cập nhật, Intelligence README ghi rõ đã ngừng dùng.
- Kiểm 45 unit pass, repository syntax/TOML/link/secret/diff pass. Chuẩn bị commit đúng file code/docs/test/bằng chứng và push main, đối chiếu remote trước bàn giao. Tiếp theo người dùng thực hiện quy trình thu dữ liệu và Spark regression; không tự chạy thay.

## STEP-031 — 18/12/2026 — README cho máy mới và máy đã có dữ liệu

- Branch `main`, commit nền `482d8d5` (STEP-030 đã push, remote xác nhận cùng hash ở lượt trước). Đọc lại trạng thái Git/context/plan/code CLI và Compose; giữ nguyên diff spec/native export local của người dùng ngoài commit.
- Theo yêu cầu mới, README không chỉ dẫn máy mới sang tài liệu khác: có cài venv/package/env, điền API key, bật ingest/build Spark, backfill giờ, process và mở dashboard theo từng bước. Demo không key vẫn có đường riêng tới quy trình replay; train là tùy chọn, không coi metric backtest là operational.
- Máy đã cài/có live dùng phần cập nhật code và hai lệnh mở dashboard; tách điều kiện dừng writer để dành RAM. Giải thích máy chỉ có môi trường nhưng chưa có dữ liệu, namespace replay, trường hợp trạm mới chưa ingest và cách bật pipeline để cập nhật dữ liệu tiếp theo. Giữ credentials/volumes/checkpoint của máy cũ.
- Chỉ sửa tài liệu và bộ nhớ bền vững. Đối chiếu cú pháp lệnh với cli.py/operations.py/Compose, kiểm links/secret/diff bằng verify_repository; không chạy install/backfill/process/train/start/dashboard hay lặp lại unit cho thay đổi văn bản. Commit/push phần docs theo phạm vi đã giao; xác nhận remote trước bàn giao.

## STEP-032 — 18/12/2026 — Đồng bộ main và giữ kết quả chạy Windows cục bộ

- Branch `main` fast-forward từ `6702df1` đến `f8e9956`, nhận 5 commit từ `origin/main`. Giữ `projects/` untracked và ghi lại bằng chứng chạy Windows trước pull tại đây vì upstream đã dùng số STEP-027. Không khởi động lại hoặc cập nhật container trong lượt Git.
- Trên `f8e9956`, `python -m pytest tests/unit -q` đạt 45 unit và `git diff --check` đạt. `HEAD...origin/main` có chênh lệch 0/0 commit.
- Lần khởi động đã kiểm trên `6702df1`, trước pull: mở Docker Desktop Linux, tạo `.venv` Python 3.12.13, build MinIO, Spark runtime và Superset. CLI `start` hoàn tất với 9 dịch vụ chạy, 8 healthcheck đạt, catalog HTTP 200, `catalog-init` exit 0. Stack vẫn chạy khi bàn giao lần khởi động đó.
- `air_quality.cli test` đạt 29 unit trên `6702df1` sau khi tạo `artifacts/local`. `pytest tests/integration/test_openaq_live.py --run-live` đạt 2/4; hai sensor Bách Khoa trả danh sách giờ rỗng ngày 17/12 UTC. Kỳ thu `2026-12-11T07:18:32Z` đến `2026-12-18T07:18:32Z` ACK 4.296 sự kiện Nhân Chính và 0 sự kiện Bách Khoa. Spark batch 0 đọc 4.912 sự kiện gồm kỳ thu đầu và 616 sự kiện overlap, 0 dead letter và 0 rejected. Redis có 346 khóa. Trino đọc Gold với 672 hàng lưới giờ, 336 giá trị hợp lệ tại Nhân Chính và 0 tại Bách Khoa.
- Dashboard live của lần khởi động có export trong `artifacts/local/windows-start/`. `scripts/verify_dashboard.py` xác nhận quyền viewer và `scripts/check_browser.py` kiểm Chrome bằng `aq_viewer`, 6/6 API dữ liệu HTTP 200 và 0 cảnh báo trên dashboard. Ảnh tại `output/playwright/kappa-verified.png`. Lần chạy dùng thu live theo lịch có sẵn, chưa backfill 180 ngày hoặc train/forecast.

## STEP-033 — 18/12/2026 — Chạy lại Windows theo registry Lưu Quang Vũ và Nhân Chính

- Branch `main`, nền `f8e9956`. Dừng Collector/processor rồi chạy `air_quality.cli start --no-build` để nạp mã mới. Compose giữ volumes/checkpoint và dùng image hiện có. Sau chạy 9 dịch vụ đang hoạt động, 8 healthcheck đạt, catalog HTTP 200, init exit 0.
- Chu kỳ live `09:04:54 UTC` gửi 686 sự kiện Kafka, gồm 72 sự kiện Lưu Quang Vũ và 614 sự kiện Nhân Chính. Processor batch 20 trên `f8e9956` xử lý đủ 686, không dead letter/rejected, query lịch sử và serving hoạt động. Trino Gold có 18 giá trị giờ hợp lệ mỗi sensor Lưu Quang Vũ, 170 mỗi sensor Nhân Chính. Mốc giờ hợp lệ cuối lần lượt 08:00 và 09:00 UTC.
- Cập nhật dashboard ID1 bằng `dashboard.provision` với export tại `artifacts/local/restart-f8e9956/dashboard`. Kiểm viewer với `scripts/verify_dashboard.py` và `scripts/check_browser.py`, 6/6 API dữ liệu HTTP 200, 0 cảnh báo. Ảnh `output/playwright/kappa-verified.png` cập nhật bằng lần chạy này. Giữ pipeline và BI đang chạy. Chưa backfill 180 ngày hoặc train/forecast.

## STEP-034 — 18/12/2026 — Cập nhật báo cáo LaTeX và slide bảo vệ

- Worktree tài liệu ở detached HEAD `f8e9956`, trùng `origin/main` khi kiểm bằng `git ls-remote`. Đối chiếu thay đổi từ bản báo cáo `f39b307` với registry, lịch sử Git và artifacts. Giữ các ghi chú local trước đó, `projects/`, export dashboard và toàn bộ bản gốc trong Downloads.
- Kiểm tra chỉ đọc Trino khớp STEP-033: lưới `2026-12-11 08:00` đến `2026-12-18 09:00` UTC, 18/170 giờ hợp lệ mỗi sensor Lưu Quang Vũ và 170/170 mỗi sensor Nhân Chính. Bằng chứng batch 20 thuộc Windows live; lưu riêng với backtest tháng 10 và replay/benchmark Mac. Không chạy backfill, Spark hoặc train trong lượt tài liệu.
- Bộ bàn giao `IT4931-Bao-ve` có source LaTeX, ZIP Overleaf, PDF 10 trang, PowerPoint 4:3 có 17 slide/17 lời dẫn/7 bảng chỉnh sửa được, PDF slide và bảng thay đổi. Dùng bìa của source LaTeX đính kèm và master HUST có sẵn trong PPTX vì không thấy template rời ở đường dẫn được nêu. Build lại từ ZIP đã giải nén bằng Tectonic, xuất PDF slide bằng PowerPoint, kiểm văn bản tiếng Việt, liên kết và ảnh render. Bản chỉnh sửa trên Spaces có cùng nội dung. Chưa build trực tiếp trong Overleaf.

## STEP-035 — 18/12/2026 — Mở rộng slide kiến trúc và lời dẫn bảo vệ

- Worktree detached tại `f8e9956`. Tạo bản `IT4931-Slide-bao-ve-mo-rong` riêng trong `IT4931-Bao-ve` và cập nhật bản Spaces. Giữ HUST 4:3, mục lục năm phần và bộ báo cáo của STEP-034. Thêm một slide PM2.5/PM10 và năm slide đi sâu vào Collector/Kafka, micro-batch/checkpoint, MinIO/Parquet/Iceberg, SQL/BI và Kappa/Docker Compose. Định nghĩa PM và mốc kích thước tham chiếu lấy từ US EPA, còn thiết kế dự án đối chiếu với code và Compose.
- Mở lại PPTX trong PowerPoint, xuất PDF và kiểm ảnh 23 trang. Đối chiếu đủ 23 lời dẫn với bản thảo, 7 bảng native, tỷ lệ, tiếng Việt và liên kết dashboard/nguồn PM. Kiểm tính toàn vẹn gói PPTX không có lỗi. Lượt này chỉ sửa tài liệu trình chiếu, chưa chạy pipeline hoặc tạo số liệu mới.

## STEP-036 — 18/12/2026 — Chú thích mã nguồn kiến trúc bằng tiếng Anh

- Worktree detached tại `f8e9956`. Bổ sung comment về ACK/checkpoint, Kafka offsets, retry Bronze/Silver, ô giờ Gold, watermark/Redis, catalog và BI, cùng điều kiện dùng dữ liệu khi dự báo. Chạy lại `scripts/export_presentation_snippets.py` để đồng bộ đoạn trích, dòng và SHA256.
- Kiểm `python -m pytest tests/unit -q` đạt 45 test. AST của các module Python và phần cấu hình sau khi bỏ comment trùng bản nền. `git diff --check` đạt.

## STEP-037 — 18/12/2026 — Đưa tài liệu bảo vệ lên GitHub

- Nhánh `feat/architecture-comments-report` từ `f8e9956`. Đưa báo cáo PDF 10 trang và PDF thuyết trình mở rộng 23 slide vào `docs/bao-ve/`, liên kết từ README. Gộp comment kiến trúc và hướng dẫn đã cập nhật trong commit được yêu cầu. Giữ bản thảo `projects/` ngoài commit vì worktree `main` đang chuẩn bị thay đổi riêng.
- Chạy 45 unit test và mở thông tin hai PDF để kiểm số trang/kích thước. Dùng bộ kiểm tra repo trên các file tracked/staged do bản thảo `projects/` untracked có liên kết tương đối cũ.

## STEP-038 — 18/12/2026 — Hướng dẫn khởi chạy chi tiết trong README

- Nhánh `feat/architecture-comments-report`, nền `a64e91d`. README có đường mở lại dashboard, chuẩn bị máy mới, backfill/process dữ liệu thật, demo replay, thu live, dừng và xử lý lỗi. Giải thích mục đích từng nhóm dịch vụ, các mốc kiểm readiness và truy vấn Gold, cách dùng đúng namespace và đường dẫn loopback khi trình duyệt báo 431.
- Kiểm cú pháp 13 block PowerShell và 11 cách gọi CLI, anchor README, Compose `config --quiet` và kiểm repository phạm vi tracked. Kiểm chỉ đọc Trino thấy `hourly`, `daily`, `freshness`, `ops_metrics`, truy vấn giờ có bốn sensor và Superset `/health` HTTP 200. Lượt này chưa chạy lại build, backfill hoặc replay từ đầu.

## STEP-039 — 18/12/2026 — Giải thích hạ tầng theo từng thư mục

- Nhánh `feat/architecture-comments-report`, nền `a64e91d`. Mở rộng `infra/README.md` và `infra/minio/README.md`, thêm README cho Spark, Superset, Trino và catalog của Trino. Ghi rõ chức năng từng tệp, profile, cổng, danh tính S3, nơi lưu dữ liệu và cách kiểm tra. README gốc dẫn tới mục hạ tầng.
- Kiểm liên kết, 7 block PowerShell và Compose `config --quiet`. Đọc chỉ phiên bản PySpark `3.5.6`, endpoint MinIO/catalog/Superset HTTP 200 và danh sách schema Iceberg qua Trino trên stack hiện hữu. Lượt này cập nhật tài liệu, giữ nguyên cấu hình thực thi.

## STEP-040 — 27/12/2026 — Triển khai Kubernetes một node trên Windows

- Nhánh `feat/architecture-comments-report`, nền `a64e91d`. Thêm manifest, script và hướng dẫn trong `infra/k8s/`. Cụm kind 0.31.0 dùng Kubernetes 1.35.0, kubeconfig riêng và PVC riêng. Dừng project Compose hiện có và đối chiếu các volume vẫn còn. Docker có 7,67 GiB RAM, node dùng khoảng 3,6 GiB tại lần đo sau khi khởi chạy. Ổ C còn khoảng 12 GiB.
- Tách Job bootstrap sau khi dịch vụ lưu trữ sẵn sàng. Tăng bộ nhớ cho Job cấp quyền MinIO sau lỗi OOM. Sửa Kafka Service để probe khởi động tới được broker đã advertise và tạo sẵn topic `air-quality.live` để loại bỏ tranh chấp lúc Collector và Spark khởi động.
- Chạy `deploy.py up` lại thành công. 9 Deployment Available, 2 Job Complete, 7 PVC Bound. Processor xử lý lô đầu 668 sự kiện OpenAQ, 0 bản ghi reject hoặc dead-letter. Trino ghi nhận 167 giá trị giờ mỗi sensor PM ở Nhân Chính và không có giá trị hợp lệ tại Lưu Quang Vũ trong kỳ đã thu. Kiểm Chrome trên cổng 18089 đạt 6/6 API dữ liệu biểu đồ HTTP 200, 0 lỗi hiển thị.
- `kubectl rollout restart deployment/processor` thay Pod, giữ metadata checkpoint và 334 giá trị giờ. Truy vấn trùng khóa `(sensor_id, period_end)` trả 0. Chạy 45 unit test đạt, kiểm cú pháp, link, credential và diff. Đây là cụm demo local một node. Chưa thử phục hồi khi mất node hoặc chạy Spark phân tán.

## STEP-041 — 28/12/2026 — Cập nhật báo cáo LaTeX và kiểm tra chạy lại cụm kind

- Nhánh `main` nền `8929cf6`. Đồng bộ báo cáo bảo vệ với kiến trúc Kubernetes, ảnh dashboard thực, hai quy trình khởi chạy và mốc kiểm tra ngày 28/12. Giữ nguyên kỳ dữ liệu và bộ trạm của các bảng backtest, benchmark và Compose trước đó.
- Đối soát chỉ đọc lúc 14:24 UTC trên `iceberg.live.hourly` xác nhận 380 giá trị giờ tại Nhân Chính, 0 khóa trùng và 6/6 truy vấn biểu đồ HTTP 200. Sau khi khởi động lại container node kind, kiểm lúc 14:30 UTC thấy checkpoint Spark và định danh 7 PVC giữ nguyên, 9 Deployment sẵn sàng, Superset trả OK và Trino vẫn đọc đủ 380 giá trị. Bằng chứng trong `artifacts/reports/k8s-runtime-audit.json`.
- Biên dịch từ ZIP Overleaf đã giải nén bằng Tectonic. Đọc kiểm chữ tiếng Việt và liên kết, render và kiểm bố cục toàn bộ 10 trang A4. Thay PDF báo cáo đang liên kết từ README trên checkout ổ D.

## STEP-042 — 28/12/2026 — Bổ sung ảnh demo và đối chiếu yêu cầu báo cáo IT4931

- Nhánh `main` nền `8929cf6`. Bổ sung 2 hình từ đầu ra cụm kind đang chạy lúc 15:01 UTC, gồm tài nguyên Kubernetes và kết quả Trino/Redis. Giữ ảnh Superset. Hình Trino và Redis là đầu ra lệnh đã định dạng lại. Nhật ký trích xuất được lưu trong `artifacts/reports/k8s-runtime-audit.json`.
- Đối chiếu hướng dẫn báo cáo trên trang học phần của giảng viên. Bổ sung 11 bài học theo mẫu vấn đề, cách đã thử và đánh đổi, giải pháp và bằng chứng, điểm rút ra. Thêm kết luận, giải thích quy mô và đoạn giám sát. Đối chiếu với dữ liệu, cấu hình và kết quả thử đã có.
- Giải nén ZIP Overleaf rồi build bằng Tectonic. Kiểm 14 trang A4, 3 ảnh demo, 34 liên kết và khả năng hiển thị tiếng Việt trước khi thay PDF và ZIP bàn giao.

## STEP-043 — 29/12/2026 — Gom tài liệu local để đưa lên main

- Nhánh `main` nền `8929cf6`. Hợp nhất README khởi chạy và các README hạ tầng từ worktree nhánh tính năng với báo cáo, bằng chứng và kịch bản demo Kubernetes trên checkout chính. Giữ các mốc STEP-038/039 cùng các mốc kiểm chứng đã có.
- Đưa bộ tệp thuyết trình đã stage vào phạm vi. Sửa đường dẫn nguồn sau khi chuyển tài liệu vào thư mục lồng nhau và bỏ khoảng trắng cuối dòng trong các tệp xuất. Giữ tệp session và khóa live-preview ở local.
- Chạy `python -m pytest tests/unit -q` đạt 45 test. Các khối lệnh Kubernetes đã được thử trên cụm hiện có, dashboard ghi nhận 6 biểu đồ và Trino đọc 193 số đo giờ mỗi chỉ số ở Nhân Chính trong lượt kiểm gần nhất.
