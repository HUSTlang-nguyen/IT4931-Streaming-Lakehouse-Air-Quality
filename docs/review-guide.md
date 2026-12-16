# Review local · feat/kappa-lakehouse-enhancement

Base f39b307. Không staged, không commit, push, PR hoặc merge. Xem `git diff` và mở từng file mới từ danh sách dưới vì git diff không bao gồm untracked. Không có file bị xóa. Không đưa .env, raw, log, model, checkpoint hoặc output/playwright vào Git.

## Nhóm thay đổi và Conventional Commits dự kiến

1. `fix(infra): support ARM64 Java runtime` — Dockerfile Spark, Java home và bản Debian.
2. `feat(streaming): add bounded event-time aggregation` — jobs, streaming_agg, checkpoint và tests.
3. `feat(serving): persist idempotent Redis window snapshots` — serving, Compose Redis, TTL, lock.
4. `feat(spark): add rolling features and advanced analytics` — advanced, forecasting, tests. Review tính tương thích model cũ.
5. `perf(pipeline): benchmark isolated synthetic streams` — synthetic, scalability, session, transforms và runner.
6. `feat(monitoring): persist progress and expose pipeline health` — streaming_metrics, jobs, SQL, dashboard, chart filter và browser.
7. `test(recovery): verify isolated crashes and table restore` — Compose recovery, harness và test storage.
8. `feat(security): restrict lakehouse and dashboard access` — MinIO, Trino, viewer, operations và kiểm thử quyền.
9. `ci: run offline unit and configuration checks` — workflow.
10. `test(e2e): reconcile replay windows and historical tables` — replay_sample và reconciliation.
11. `docs: record course evidence and defense walkthrough` — docs, README, plan và báo cáo nhỏ.

Compose dùng chung Redis, secrets Trino và mounts ACL. jobs.py dùng chung orchestration, cache và monitoring. operations.py dùng chung credential, start và SQL identity. requirements dùng chung Redis, pandas và Arrow. Review theo hunk và giữ các phần phụ thuộc nhau khi nhóm commit sau này.

## Git diff --stat cho file tracked

```text
 .env.example                             |  4 ++
 IMPLEMENTATION_PLAN.md                   | 11 +++-
 README.md                                | 18 +++++--
 docs/AGENT_WORK_LOG.md                   | 22 ++++++++
 docs/IMPLEMENTATION_CONTEXT.md           | 15 ++++++
 docs/architecture.md                     | 34 +++++++++++-
 docs/data-dictionary.md                  |  7 +++
 docs/demo.md                             | 91 ++++++++++++++++++++++++++++++++
 infra/compose.yaml                       | 21 +++++++-
 infra/minio/Dockerfile                   |  3 ++
 infra/spark/Dockerfile                   |  5 +-
 infra/trino/catalog/iceberg.properties   |  4 +-
 requirements/container.in                |  3 ++
 requirements/runtime-py311.lock          |  4 ++
 src/air_quality/cli.py                   |  2 +-
 src/air_quality/dashboard.py             | 43 ++++++++++++---
 src/air_quality/forecasting/features.py  | 18 ++++---
 src/air_quality/forecasting/model.py     | 10 +++-
 src/air_quality/operations.py            | 18 +++++--
 src/air_quality/processing/jobs.py       | 65 +++++++++++++++++++----
 src/air_quality/processing/session.py    |  6 ++-
 src/air_quality/processing/transforms.py |  6 ++-
 tests/integration/test_forecasting.py    | 20 +++++--
 23 files changed, 383 insertions(+), 47 deletions(-)
```

## File mới, chưa theo dõi

- `.github/workflows/ci.yml`
- `artifacts/reports/dashboard-browser.json`
- `artifacts/reports/fault-tolerance.md`
- `artifacts/reports/iceberg-bucketing.json`
- `artifacts/reports/kappa-final-verification.json`
- `artifacts/reports/monitoring.json`
- `artifacts/reports/monitoring.md`
- `artifacts/reports/recovery-metrics.json`
- `artifacts/reports/redis-streaming.md`
- `artifacts/reports/scalability-benchmark.json`
- `artifacts/reports/scalability-benchmark.md`
- `artifacts/reports/security-tests.json`
- `artifacts/reports/spark-execution-plans.json`
- `artifacts/reports/spark-skills.md`
- `artifacts/reports/streaming-progress.json`
- `artifacts/reports/synthetic-rehearsal-ml.json`
- `artifacts/reports/trino-replay.json`
- `docs/course-requirements-audit.md`
- `docs/final-report.md`
- `docs/review-guide.md`
- `docs/security.md`
- `infra/compose.recovery.yaml`
- `infra/minio/provision_access.py`
- `infra/minio/trino-readonly-policy.json`
- `infra/superset/analyst.py`
- `infra/trino/access-control.properties`
- `infra/trino/rules.json`
- `scripts/check_browser.py`
- `scripts/recovery_exercise.py`
- `scripts/replay_sample.py`
- `scripts/run_scalability.py`
- `scripts/verify_access.py`
- `scripts/verify_dashboard.py`
- `sql/pipeline-health.sql`
- `src/air_quality/collector/synthetic.py`
- `src/air_quality/observability/scalability.py`
- `src/air_quality/observability/streaming_metrics.py`
- `src/air_quality/processing/advanced.py`
- `src/air_quality/processing/streaming_agg.py`
- `src/air_quality/serving/__init__.py`
- `src/air_quality/serving/redis_sink.py`
- `tests/integration/test_advanced.py`
- `tests/integration/test_reconciliation.py`
- `tests/integration/test_streaming_agg.py`
- `tests/unit/test_dashboard.py`
- `tests/unit/test_serving.py`
- `tests/unit/test_synthetic.py`
