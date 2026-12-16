# Đối chiếu IT4931 · 16/12/2026

[Hướng dẫn giảng viên](https://datalab.vn/teaching/it4931-luu-tru-va-xu-ly-du-lieu-lon). P0/P1/P2 là ưu tiên của nhóm. Trang môn học liệt kê các kỹ thuật nhưng không cho trọng số từng mục. Cột trước sửa đối chiếu main f39b307. Tên module tính từ src/air_quality, bằng chứng từ artifacts/reports.

| Yêu cầu | Ưu tiên | Trước sửa | Sau sửa | Module | Bằng chứng | Trạng thái | Giới hạn |
|---|---|---|---|---|---|---|---|
| Bài toán thực tế, phạm vi | P0 | 2 trạm, 4 sensor | Giữ và phân tích quy mô | config/settings.py | source-coverage.json | Đạt | Không đại diện toàn thành phố |
| Kappa, E2E | P0 | Một nhánh lịch sử | Hai nhánh, chung parse, Kafka và Spark | processing/jobs.py | trino-replay.json, monitoring.json | Đạt replay | Chưa chạy lại API live |
| Spark, hàng đợi | P0 | Spark 3.5.6, Kafka 3.9.1 | JVM ARM64 và topic cô lập | infra/spark, compose.yaml | kappa-final-verification.json | Đạt local | Một broker |
| HDFS hoặc tương đương | P0 | MinIO + Iceberg | Giữ, thêm thử nghiệm | processing/tables.py | iceberg-bucketing.json | Đạt local | Chưa chứng minh phân tán đa máy |
| NoSQL | P0 | Thiếu | Redis hash, AOF, TTL | serving/redis_sink.py | streaming-progress.json | Đạt | Không có HA |
| Triển khai | P0 | Compose | Compose, tách lượt cho máy nhỏ | infra/compose.yaml | demo.md trong docs | Ngoại lệ nhóm xác nhận | Không triển khai Kubernetes/Cloud |
| Window, thống kê và leakage | P0 | Exact lag | rangeBetween 24h, kiểm availability | forecasting/features.py | test_forecasting.py | Đạt | Backtest theo snapshot |
| Pivot, unpivot | P0 | Thiếu | 14 hàng qua 11 hàng wide, khôi phục đủ | processing/advanced.py | test_advanced.py | Đạt | Một sensor cho từng trạm/chất |
| Nhiều bước, UDF, custom aggregation | P0 | Native transforms | applyInPandas, Pandas UDF nhóm theo ngày | processing/advanced.py | spark-skills.md | Đạt | Group giới hạn 366 ngày |
| Join, tối ưu nhiều join | P0 | Timestamp joins | Hai strategy xác nhận qua physical plan | advanced.py, features.py | spark-execution-plans.json | Đạt hai strategy | Chưa benchmark chuỗi nhiều join lớn |
| Pruning, bucket, cache | P0 | Pruning, compaction | REST spec và ba storage level so với không cache | test_advanced.py | iceberg-benchmark.json, spark-skills.md | Đạt thử nghiệm | Không đổi partition live |
| Structured Streaming, modes, watermark, state | P0 | foreachBatch, MERGE | Q1 dedup, Q2 Update, Append đối chứng | processing/streaming_agg.py | redis-streaming.md | Đạt | State hữu hạn, file trung gian chưa tự dọn |
| Exactly-once | P0 | MERGE, checkpoint | Lua và retry cùng batch | redis_sink.py, jobs.py | test_streaming_agg.py, recovery-metrics.json | Có điều kiện | Từng key còn tồn tại, không atomic liên sink |
| MLlib và chuỗi thời gian | P0 | RF so persistence | Train vector mới ở replay riêng | forecasting/model.py | synthetic-rehearsal-ml.json, ml-evaluation.json | Đạt pipeline | Chưa đo accuracy mới trên dữ liệu thật |
| GraphFrames | Có liệt kê | Chưa có | Không thêm theo phạm vi duyệt | — | — | Chưa triển khai | Không tuyên bố đạt mục đồ thị |
| Visualization | P0 | 8 chart | Thêm Pipeline Health, namespace riêng | dashboard.py | dashboard-browser.json | Đạt 9/9 | Operational trống trên replay |
| Monitoring | P0/P1 | Heartbeat | Iceberg ops_metrics, SQL | observability/streaming_metrics.py | monitoring.json, trino-replay.json | Đạt local | Offset backlog, không phải group lag |
| Scaling | P1 | Chỉ storage | 7 cấu hình Kafka/Spark | scripts/run_scalability.py | scalability-benchmark.md | Đạt phạm vi thử | Một lần mỗi cấu hình, không đo E2E latency |
| Chịu lỗi | P1 | Restart | 3 SIGKILL, restore bảng | scripts/recovery_exercise.py | fault-tolerance.md | Đạt thử nghiệm | Không mất đĩa, không replication |
| Bảo mật | P1 | Trino dùng root | Reader S3, ACL SQL, role viewer | infra/minio, trino, superset | security-tests.json | Đạt local | Chưa xác thực Trino mạnh |
| Testing, CI | P1/P2 | Pytest thủ công | Workflow offline, tests mới | tests, .github/workflows/ci.yml | kappa-final-verification.json | Đạt local | Chưa chạy Actions |
| Báo cáo, tài liệu, bài học | P0 | Tài liệu phân tán | 4 phần, 11 nhóm và demo | docs/final-report.md, demo.md | AGENT_WORK_LOG.md | Đã tổng hợp | Nêu rõ nội dung chưa thử |
