# Air Quality Lakehouse

Giám sát PM2.5/PM10 tại **Lưu Quang Vũ và Công viên Nhân Chính**, Hà Nội:
OpenAQ → Kafka → Spark → Iceberg/MinIO → Trino → Superset, có Redis và Spark MLlib.

Hướng dẫn dưới dùng **Windows / PowerShell**. Cần Git, Python 3.11+ và Docker Desktop đang mở ở chế độ Linux containers, dành khoảng 8 GiB RAM cho Docker. Spark/Java chạy trong container.

| Máy của bạn | Bắt đầu từ đâu? |
| --- | --- |
| Máy mới, chưa cài project | Mục 1: cài đặt → thu dữ liệu → mở dashboard |
| Đã có môi trường và dữ liệu live trong Docker volumes | Mục 2: cập nhật code → hai lệnh mở dashboard |
| Đã cài môi trường nhưng chưa có dữ liệu | Mục 1.2; chỉ pull code sẽ chưa có dữ liệu |

## 1. Máy mới: cài và chạy lần đầu

### 1.1. Cài môi trường

```powershell
git clone https://github.com/HUSTlang-nguyen/IT4931-Streaming-Lakehouse-Air-Quality.git
cd IT4931-Streaming-Lakehouse-Air-Quality
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev]"
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Mở `.env`, điền `OPENAQ_API_KEY`. Các mật khẩu dịch vụ để trống sẽ được lệnh `start` sinh tự động. Không cần activate venv vì các lệnh gọi trực tiếp Python trong `.venv`.

**Chưa có API key và muốn diễn tập:** dùng [quy trình demo không cần key](docs/reproducibility.md#b-máy-mới-tái-lập-demo-đầy-đủ-không-cần-openaq-key). Demo có namespace replay riêng; số đo sinh không được trộn vào live.

### 1.2. Thu và xử lý dữ liệu thật

Chạy từ thư mục project. Lệnh dưới thu lịch sử `/hours` của bốn sensor đang theo dõi, tối đa 180 ngày theo `.env`, rồi tạo Bronze/Silver/Gold. Lần build và backfill đầu có thể lâu; chờ từng bước thành công.

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector processor trino superset postgres
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis
if ($LASTEXITCODE -ne 0) { throw "Start chua thanh cong; dung tai day." }
docker compose --env-file .env -f infra/compose.yaml build spark
if ($LASTEXITCODE -ne 0) { throw "Build chua thanh cong; dung tai day." }
.venv/Scripts/python.exe -m air_quality.cli backfill --resource hours --run-name initial-active-180d
if ($LASTEXITCODE -ne 0) { throw "Backfill chua xong; chay lai cung run-name de resume." }
.venv/Scripts/python.exe -m air_quality.cli process --namespace live
if ($LASTEXITCODE -ne 0) { throw "Process chua xong; xem log truoc khi mo dashboard." }
```

Nếu cần biểu đồ dự báo, chạy thêm `.venv/Scripts/python.exe -m air_quality.cli train --namespace live` **trước khi chuyển sang BI**, khi mỗi trạm đã đủ mẫu. Có thể mở dashboard quan trắc mà chưa train; backtest được phân biệt với dự báo đã phát hành.

### 1.3. Mở dashboard

```powershell
docker compose --env-file .env -f infra/compose.yaml stop kafka
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
if ($LASTEXITCODE -ne 0) { throw "BI chua san sang; dung tai day." }
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Mở **[Chất lượng không khí Hà Nội](http://localhost:18088/superset/dashboard/air-quality-hanoi/)**. Đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env`. Các lần mở sau dùng mục 2, không cần backfill/train lại.

## 2. Máy đã có môi trường và dữ liệu

Mở PowerShell tại thư mục project. Khi cần nhận bản mới:

```powershell
git switch main
git pull --ff-only origin main
.venv/Scripts/python.exe -m pip install -e ".[dev]"
```

Giữ nguyên `.env`, dữ liệu và các thay đổi local; nếu Git báo xung đột, xử lý trước khi tiếp tục. Nếu Collector/processor đang chạy, dừng chúng để dành RAM cho BI:

```powershell
docker compose --env-file .env -f infra/compose.yaml --profile pipeline stop collector processor
```

Sau đó chỉ cần **hai lệnh**:

```powershell
.venv/Scripts/python.exe -m air_quality.cli start --services minio catalog postgres trino superset
.venv/Scripts/python.exe -m air_quality.cli dashboard --namespace live
```

Mở [dashboard chính](http://localhost:18088/superset/dashboard/air-quality-hanoi/), đăng nhập bằng tài khoản trong `.env`. Lệnh thứ hai cập nhật giao diện hiện có theo dữ liệu trên máy; không tự thu dữ liệu hay train.

**Máy đang dùng dữ liệu ĐHBK cũ, chưa có Lưu Quang Vũ:** làm theo [các lệnh chuyển trạm](docs/station-migration.md#người-dùng-chủ-động-thu-và-xử-lý), rồi chạy lại hai lệnh trên. Lịch sử ĐHBK được giữ nguyên. Thiếu đường biểu đồ có thể do nguồn chưa có số đo, không thay bằng 0.

Nếu dữ liệu đã có là **replay**, thay `live` bằng namespace đã tạo, ví dụ `replay_demo_<run>`, và mở URL CLI in ra. Quên namespace thì dùng `query "SHOW SCHEMAS FROM iceberg"` sau khi bật BI.

## Cập nhật dữ liệu tiếp theo

Hai lệnh mở dashboard chỉ đọc dữ liệu đã xử lý. Để tiếp tục thu và xử lý theo thời gian, chuyển từ BI sang pipeline:

```powershell
docker compose --env-file .env -f infra/compose.yaml stop trino superset postgres
.venv/Scripts/python.exe -m air_quality.cli start --services kafka minio catalog redis collector processor
```

Collector cần API key trong `.env`. Khi muốn xem dashboard trên máy ít RAM, quay lại mục 2. Giữ Docker volumes/checkpoint; không dùng `down -v` để xử lý lỗi giao diện.

## Tài liệu

- [Khởi chạy trên Kubernetes bằng kind](infra/k8s/README.md)
- [Cài đặt chi tiết, demo không key và xử lý lỗi](docs/reproducibility.md)
- [Chuyển từ ĐHBK sang Lưu Quang Vũ](docs/station-migration.md)
- [Kiến trúc hệ thống](docs/architecture.md)
- [Báo cáo bài tập lớn](docs/final-report.md)
- [Báo cáo bảo vệ PDF](docs/bao-ve/IT4931-Bao-cao.pdf) và [slide thuyết trình PDF](docs/bao-ve/IT4931-Slide-bao-ve-mo-rong.pdf)
- [Các bài lab](labs/README.md)
