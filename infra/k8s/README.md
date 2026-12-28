# Chạy Air Quality Lakehouse trên Kubernetes

Triển khai demo một node bằng [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) trên Docker Desktop. Collector đọc OpenAQ và ghi Kafka. Processor chạy Spark `local[2]` để ghi Iceberg trên MinIO. Superset dùng Trino để đọc bảng và PostgreSQL để lưu cấu hình dashboard.

[Kịch bản demo và các lệnh tự gõ](DEMO.md).

## Khởi chạy trên Windows

Dùng PowerShell trong thư mục gốc của repo. Bật Docker Desktop ở chế độ Linux containers và đợi `docker info` chạy thành công. Cần `kubectl` và Python 3.12. Nếu stack Compose của dự án đang chạy trên cùng máy, dừng stack đó để nhường RAM cho cụm kind.

### A. Máy mới, chưa có cụm Kubernetes

Chuẩn bị môi trường Python và tệp cấu hình. Nếu chưa cài `uv`, xem [hướng dẫn Windows](../../docs/reproducibility.md#chuẩn-bị-windows--powershell) để tạo môi trường bằng Python.

```powershell
if (-not (Test-Path .\.venv\Scripts\python.exe)) {
    uv venv --python 3.12 .venv
}
uv pip install --python .\.venv\Scripts\python.exe -e '.[dev]'
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
```

Điền `OPENAQ_API_KEY` trong `.env`. Nếu `kind` chưa có trong `PATH` hoặc trong `artifacts/local/k8s/tools/`, tải bản chính thức đã pin và kiểm tra SHA-256:

```powershell
$kindDir = New-Item -ItemType Directory -Force 'artifacts/local/k8s/tools'
$kindExe = Join-Path $kindDir.FullName 'kind.exe'
$kindUrl = 'https://github.com/kubernetes-sigs/kind/releases/download/v0.31.0/kind-windows-amd64'
$kindHash = (Invoke-RestMethod "$kindUrl.sha256sum").Trim().Split()[0]
Invoke-WebRequest $kindUrl -OutFile $kindExe
if ((Get-FileHash -LiteralPath $kindExe -Algorithm SHA256).Hash -ne $kindHash) {
    throw 'SHA-256 của kind.exe không khớp'
}
```

Tạo cụm và dashboard:

```powershell
.\.venv\Scripts\python.exe infra/k8s/deploy.py up --source-env .env
.\.venv\Scripts\python.exe infra/k8s/deploy.py dashboard
```

`up` tạo cụm `it4931`, nạp image, tạo PVC và chạy Job bootstrap. `dashboard` đợi Trino có số đo giờ hợp lệ trước khi tạo biểu đồ. Giữ `.env.k8s` để dùng lại cùng dữ liệu đã lưu.

### B. Đã có container `it4931-control-plane`

Dùng checkout có `.env.k8s` của cụm. Nếu container đã dừng, khởi chạy lại nó. Nếu container đang chạy, tiếp tục gọi `up` để đối chiếu cấu hình và chờ các dịch vụ sẵn sàng.

```powershell
$nodeState = docker inspect --format '{{.State.Status}}' it4931-control-plane
if ($LASTEXITCODE -ne 0) { throw 'Chưa có node kind. Dùng quy trình A.' }
if ($nodeState -ne 'running') {
    docker start it4931-control-plane
}
.\.venv\Scripts\python.exe infra/k8s/deploy.py up
$clusterConfig = 'artifacts/local/k8s/kubeconfig'
curl.exe --fail --retry 24 --retry-delay 3 --retry-all-errors --max-time 5 http://127.0.0.1:18089/health
kubectl --kubeconfig $clusterConfig -n air-quality get pods,pvc,jobs
```

Muốn chủ động khởi động lại node đang chạy, dùng `docker restart --timeout 60 it4931-control-plane` rồi chạy `up` để đợi dịch vụ lên. Khi endpoint health trả `OK`, mở lại dashboard đã tạo. Chạy `deploy.py dashboard` khi cần tạo lại hoặc cập nhật cấu hình biểu đồ. Nếu máy chỉ còn image cache và chưa có container của cụm, dùng quy trình A. Script tái sử dụng image có sẵn khi phù hợp.

### Mở dashboard

Mở [Chất lượng không khí Hà Nội](http://127.0.0.1:18089/superset/dashboard/air-quality-hanoi/), đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env.k8s`. Cổng dashboard chỉ mở trên máy Windows. Lệnh provision dashboard tạm dùng thêm cổng loopback `18088` và `18080`.

Giữ `.env.k8s`, `artifacts/local/k8s/kubeconfig` và công cụ kind trong môi trường local. Với nhiều checkout, chạy lệnh ở checkout đã thiết lập cụm để nạp đúng thông tin xác thực.

## Bố cục triển khai

| Tệp | Vai trò |
| --- | --- |
| [kind.yaml](kind.yaml) | Node Kubernetes 1.35 và ánh xạ cổng Superset ra loopback |
| [namespace.yaml](namespace.yaml) | Phạm vi tài nguyên riêng cho dự án |
| [storage.yaml](storage.yaml) | Kafka, Redis, MinIO, Iceberg REST catalog (SQLite) và PostgreSQL |
| [bootstrap.yaml](bootstrap.yaml) | Job cấp quyền đọc MinIO cho Trino và tạo Kafka topic trước khi Spark khởi chạy |
| [analytics.yaml](analytics.yaml) | Trino, Superset và dịch vụ để truy cập dashboard |
| [pipeline.yaml](pipeline.yaml) | Collector và Spark Processor, mỗi bên một replica và một PVC |

PVC của Processor chứa checkpoint để tiếp tục đọc Kafka khi Pod thay thế. PVC của Collector giữ trạng thái thu và dữ liệu nguồn. Cụm mới bắt đầu với dữ liệu riêng. Kubernetes ở đây điều phối Pod và lưu trữ, còn Spark vẫn chạy trong một Pod. Mất node đồng nghĩa mất khả năng phục vụ cho đến khi node trở lại.

## Kiểm tra và dừng

```powershell
$clusterConfig = 'artifacts/local/k8s/kubeconfig'
kubectl --kubeconfig $clusterConfig -n air-quality get pods,pvc,jobs
kubectl --kubeconfig $clusterConfig -n air-quality logs deployment/collector --tail=30
kubectl --kubeconfig $clusterConfig -n air-quality logs deployment/processor --tail=30
kubectl --kubeconfig $clusterConfig -n air-quality get events --sort-by=.lastTimestamp
```

Để tạm dừng cụm và giữ dữ liệu, chạy `docker stop it4931-control-plane`. Để chạy lại, dùng `docker start it4931-control-plane` rồi kiểm tra Pod trước khi mở dashboard. Xóa cụm kind sẽ xóa node chứa các PVC local. Kiểm tra dung lượng trống của ổ Windows chứa đĩa Docker nếu các Pod báo thiếu đĩa.
