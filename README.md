# Air Quality Lakehouse

Giám sát PM2.5/PM10 tại **Lưu Quang Vũ và Công viên Nhân Chính**, Hà Nội. OpenAQ → Collector → Kafka → Spark → Iceberg/MinIO → Trino → Superset. Spark còn ghi thống kê cửa sổ sang Redis và có job MLlib để thử dự báo PM2.5.

Hướng dẫn dùng **Windows PowerShell**, Docker Desktop ở chế độ Linux containers, Git và Python 3.11 trở lên. Dành khoảng 8 GiB RAM cho Docker. Spark và Java đã nằm trong image của dự án. Chạy các lệnh từ thư mục repo có `README.md` và `infra/compose.yaml`.

| Máy của bạn | Bắt đầu từ đâu? |
| --- | --- |
| Đã từng mở dashboard trên máy này | [Mở lại dashboard](#mở-lại-dashboard) |
| Máy mới hoặc chưa cài môi trường | [Chuẩn bị môi trường](#chuẩn-bị-môi-trường) rồi chọn dữ liệu thật hoặc demo |
| Muốn lấy dữ liệu OpenAQ | [Thu và xử lý dữ liệu thật](#thu-và-xử-lý-dữ-liệu-thật) |
| Muốn demo nhanh khi chưa có API key | [Chạy demo bằng dữ liệu sinh](#chạy-demo-bằng-dữ-liệu-sinh) |

## Mở lại dashboard

Bật Docker Desktop rồi mở [dashboard Chất lượng không khí Hà Nội](http://127.0.0.1:18088/superset/dashboard/air-quality-hanoi/). `127.0.0.1` và `localhost` đều chỉ về máy đang chạy Docker. Nếu Chrome báo HTTP 431 với `localhost`, dùng link `127.0.0.1` ở đây.

Nếu Superset chưa sẵn sàng và máy đã có image từ lần chạy trước, bật nhóm BI:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset --no-build
.venv/Scripts/python.exe -m air_quality.cli status
```

MinIO giữ tệp dữ liệu Iceberg, catalog cung cấp metadata bảng, Trino chạy SQL, còn Superset đọc kết quả để vẽ biểu đồ. PostgreSQL giữ cấu hình dashboard và tài khoản Superset. Sau khi Superset `healthy`, mở lại đường dẫn. `catalog-init` hiện `Exited (0)` là bình thường vì đây là job chuẩn bị quyền thư mục rồi thoát.

Nếu dashboard chưa được tạo hoặc vừa đổi cấu hình chart, cập nhật nó từ dữ liệu đã xử lý:

```powershell
.venv/Scripts/python.exe -m air_quality.cli query "SHOW TABLES FROM iceberg.live"
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Kết quả truy vấn cần có các bảng `hourly`, `daily` và `freshness`. Lệnh `dashboard` đăng ký dataset và chart trong Superset. Nó dùng dữ liệu Iceberg đã có. Nếu đang xem demo, thay `live` bằng namespace `replay_...` đã dùng khi xử lý và mở URL do CLI in ra. Có thể tìm lại namespace bằng `query "SHOW SCHEMAS FROM iceberg"`.

Để kiểm chứng có dữ liệu lên Gold, đếm số giờ hợp lệ theo sensor. `count(value)` bỏ qua các ô `null`.

```powershell
.venv/Scripts/python.exe -m air_quality.cli query "SELECT sensor_id, count(value) AS valid_hours FROM iceberg.live.hourly GROUP BY sensor_id ORDER BY sensor_id"
```

Đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env`. Để dùng tài khoản xem `aq_viewer`, chạy lệnh cấp quyền sau khi tạo dashboard rồi lấy `AQ_VIEWER_PASSWORD` trong cùng file `.env`:

```powershell
.venv/Scripts/python.exe scripts/verify_dashboard.py
```

Trên máy ít RAM, có thể dừng `collector` và `processor` trước khi mở BI. Dashboard vẫn đọc các bảng đã ghi và số đo mới sẽ cập nhật khi bật lại pipeline.

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector processor
```

## Chuẩn bị môi trường

Mở Docker Desktop và chạy `docker info`. Khi kết quả có phần `Server`, Docker engine đã sẵn sàng. Kiểm tra `python --version` để chắc chắn lệnh `python` trỏ tới Python 3.11 trở lên.

Nếu chưa tải repo, chạy hai dòng `git clone` và `cd`. Nếu đã tải, mở PowerShell tại thư mục repo hiện có rồi bắt đầu từ bước tạo `.venv`.

```powershell
git clone https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality.git
cd IT4931-Streaming-Lakehouse-Air-Quality
if (!(Test-Path .venv/Scripts/python.exe)) { python -m venv .venv }
.venv/Scripts/python.exe -m pip install -e ".[dev]"
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

`.venv` chứa CLI Python chạy trên Windows. Các lệnh gọi trực tiếp Python trong `.venv`, nên bạn có thể chạy ngay từ PowerShell hiện tại. Giữ file `.env` đang dùng nếu máy đã có dữ liệu. `start` sinh mật khẩu dịch vụ còn thiếu và giữ giá trị đã cài. Điền `OPENAQ_API_KEY` bằng trình soạn thảo cục bộ khi thu dữ liệu thật. Demo dùng dữ liệu sinh và có thể để trống khóa OpenAQ.

Khi cập nhật code trên nhánh hiện tại đã có upstream, xem `git status` trước rồi dùng `git pull --ff-only` và cài lại `.[dev]` nếu dependency thay đổi. Các bảng, checkpoint và thông tin đăng nhập nằm trên máy đã chạy, nên bản clone mới cần thu dữ liệu hoặc chạy demo.

## Thu và xử lý dữ liệu thật

### 1. Bật nhóm ingest và build Spark

Sau khi điền `OPENAQ_API_KEY`, khởi động Kafka để nhận bản tin, MinIO và REST catalog để lưu bảng, Redis để lưu kết quả cửa sổ. Lệnh `build spark` tạo image chứa PySpark, Java và các connector. Build lần đầu có thể mất vài phút.

Nếu máy đã bật Collector/processor, dừng chúng trước khi chạy backfill và job Spark riêng để giữ một bộ thu và một tiến trình ghi dữ liệu live. Trên máy ít RAM đang chạy BI, có thể dừng thêm `trino`, `superset` và `postgres`. Máy mới đi thẳng tới lệnh `start` bên dưới.

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector processor
```

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
if ($LASTEXITCODE -ne 0) { throw "Start chua thanh cong; dung tai day." }
docker compose --env-file .env -f infra/compose.yaml --profile jobs build spark
if ($LASTEXITCODE -ne 0) { throw "Build chua thanh cong; dung tai day." }
```

### 2. Thu lịch sử giờ rồi ghi Bronze, Silver và Gold

`backfill` thu chuỗi `/hours` của bốn sensor hiện hành, mặc định theo khoảng 180 ngày trong `.env`. Lệnh gửi bản tin vào Kafka và in kết quả ACK theo sensor. Nếu bị gián đoạn, chạy lại với cùng `--run-name` để tiếp tục cùng khoảng thời gian đã lưu. `process` đọc Kafka đến hết phần dữ liệu có sẵn tại lúc bắt đầu và cập nhật các bảng Iceberg.

```powershell
.venv/Scripts/python.exe -m air_quality.cli backfill --resource hours --run-name initial-active-180d
if ($LASTEXITCODE -ne 0) { throw "Backfill chua xong; chay lai cung run-name de resume." }
.venv/Scripts/python.exe -m air_quality.cli process --namespace live
if ($LASTEXITCODE -ne 0) { throw "Process chua xong; xem log truoc khi mo dashboard." }
```

180 ngày là khoảng truy vấn. Số giờ có dữ liệu phụ thuộc độ phủ của từng cảm biến. Gold giữ các ô giờ thiếu ở dạng `null`. Nếu máy có dữ liệu ĐHBK cũ và cần thu riêng trạm thay thế, xem [hướng dẫn chuyển trạm](docs/station-migration.md#người-dùng-chủ-động-thu-và-xử-lý).

Khi đã đủ mẫu huấn luyện cho từng trạm, có thể chạy thêm `train --namespace live` trước khi mở BI. Dashboard quan trắc có thể dùng ngay sau `process`. Kết quả backtest từ `train` được hiển thị riêng với dự báo operational phát hành bởi `predict`.

### 3. Chuyển sang BI và mở dashboard

Dừng Kafka bằng `docker compose --env-file .env -f infra/compose.yaml stop kafka` sau khi `process` hoàn tất nếu cần dành RAM cho BI. Giữ MinIO và catalog vì Trino cần chúng để đọc bảng. Chờ từng lệnh thành công trước khi chạy tiếp.

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
if ($LASTEXITCODE -ne 0) { throw "BI chua san sang; dung tai day." }
.venv/Scripts/python.exe -m air_quality.cli query "SHOW TABLES FROM iceberg.live"
if ($LASTEXITCODE -ne 0) { throw "Chua doc duoc schema live; kiem tra process." }
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

`dashboard` in URL sau khi tạo xong. Mở link, đăng nhập và xem biểu đồ giờ, độ phủ và độ mới theo sensor. Khi một trạm có ít hoặc chưa có số đo hợp lệ, kiểm tra độ phủ trước khi kết luận lỗi giao diện.

## Chạy demo bằng dữ liệu sinh

Sau khi [chuẩn bị môi trường](#chuẩn-bị-môi-trường), chạy [bước bật ingest và build Spark](#1-bật-nhóm-ingest-và-build-spark). Từ đây dùng generator thay cho backfill OpenAQ. Mỗi lượt tạo một topic, namespace và checkpoint riêng để bảng demo tách khỏi `live`.

```powershell
$replayJson = docker compose --env-file .env -f infra/compose.yaml run --rm --no-deps spark python -m air_quality.observability.scalability --rehearsal --records 1200
if ($LASTEXITCODE -ne 0) { throw "Khong tao duoc replay; dung tai day." }
$replay = ($replayJson -join "`n") | ConvertFrom-Json
$ns = "replay_demo_$($replay.run)"
.venv/Scripts/python.exe -m air_quality.cli process --namespace $ns --topic $replay.topic --checkpoint "checkpoints/spark/$ns"
if ($LASTEXITCODE -ne 0) { throw "Process replay chua xong; dung tai day." }
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
if ($LASTEXITCODE -ne 0) { throw "BI chua san sang; dung tai day." }
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace $ns
```

Mở URL CLI in ra và giữ lại `$ns` để mở lại cùng dashboard. Giao diện ghi nhãn **Replay**. Kết quả của 1.200 sự kiện sinh dùng để kiểm luồng xử lý và trình diễn. Nếu cần thử train hoặc kiểm ảnh bằng Chrome, xem [hướng dẫn demo chi tiết](docs/reproducibility.md#b-máy-mới-tái-lập-demo-đầy-đủ-không-cần-openaq-key).

## Thu live, kiểm trạng thái và dừng

Với `OPENAQ_API_KEY` trong `.env`, bật Collector và processor nếu muốn thu liên tục. Collector lấy và đối soát số đo theo lịch, processor đọc Kafka và cập nhật Iceberg/Redis. Nếu đủ RAM, giữ BI đang chạy để vừa thu vừa xem. Máy ít RAM có thể dừng `trino`, `superset`, `postgres` trước khi chạy pipeline rồi mở lại BI khi cần.

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis collector processor
.venv/Scripts/python.exe -m air_quality.cli status
```

Collector ghi báo cáo gần nhất vào `data/reports/live-latest.json`, còn processor ghi heartbeat vào `artifacts/local/processor-heartbeat.json`. Container `healthy` cho biết healthcheck đang đạt. Dùng độ phủ và mốc giờ đo trong dashboard để kiểm tra độ đầy đủ và độ mới của dữ liệu nguồn.

Muốn dừng cả dự án và giữ dữ liệu cho lần sau:

```powershell
.venv/Scripts/python.exe -m air_quality.cli stop
```

`stop` giữ volume MinIO, catalog, PostgreSQL, log Kafka và checkpoint đã lưu. Tránh `down -v` khi xử lý lỗi giao diện vì lệnh đó xóa volume của dự án.

## Kiểm tra nhanh khi không mở được

| Hiện tượng | Cách kiểm tra |
| --- | --- |
| Trình duyệt báo không kết nối được cổng `18088` | Kiểm `docker info`, chạy `air_quality.cli status` qua `.venv` và chờ `superset` healthy. |
| Superset lên nhưng dashboard báo thiếu `hourly` hoặc `daily` | Chạy `query "SHOW TABLES FROM iceberg.live"`. Nếu thiếu bảng, thu dữ liệu hoặc dùng replay rồi chạy `process` cho đúng namespace. |
| Đã đăng nhập nhưng `aq_viewer` chưa thấy dashboard | Chạy lại `scripts/verify_dashboard.py` sau khi provision đúng namespace. |
| Spark thoát do thiếu bộ nhớ | Chuyển sang chạy theo lượt ingest và BI. Dừng `processor` trước khi chạy một job Spark riêng. |

Các cổng publish ra máy chủ gồm Superset `18088`, Trino `18080`, REST catalog `18181`, Kafka `19092`, MinIO API `19000` và MinIO Console `19001`. Container giao tiếp qua tên service và cổng nội bộ. Ví dụ Spark gọi `kafka:9092` và Superset gọi `trino:8080`.

## Tài liệu

- [Cài đặt chi tiết, demo không key và xử lý lỗi](docs/reproducibility.md)
- [Chuyển từ ĐHBK sang Lưu Quang Vũ](docs/station-migration.md)
- [Kiến trúc hệ thống](docs/architecture.md)
- [Hạ tầng Docker Compose và cấu hình từng dịch vụ](infra/README.md)
- [Khởi chạy trên Kubernetes bằng kind](infra/k8s/README.md)
- [Báo cáo bài tập lớn](docs/final-report.md)
- [Báo cáo bảo vệ PDF](docs/bao-ve/IT4931-Bao-cao.pdf) và [slide thuyết trình PDF](docs/bao-ve/IT4931-Slide-bao-ve-mo-rong.pdf)
- [Các bài lab](labs/README.md)
