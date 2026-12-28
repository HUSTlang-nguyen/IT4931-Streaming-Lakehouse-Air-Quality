# Chạy Air Quality Lakehouse trên Kubernetes

Triển khai demo một node bằng [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) trên Docker Desktop. Collector đọc OpenAQ và ghi Kafka. Processor chạy Spark `local[2]` để ghi Iceberg trên MinIO. Superset dùng Trino để đọc bảng và PostgreSQL để lưu cấu hình dashboard.

## Khởi chạy trên Windows

1. Bật Docker Desktop và chờ `docker info` kết nối được. Cài `kubectl` và kind `v0.31.0`, rồi thêm chúng vào `PATH`. Có thể đặt `kind.exe` trong `artifacts/local/k8s/tools/` nếu chỉ dùng cho repo.
2. Chuẩn bị môi trường Python theo [hướng dẫn Windows](../../docs/reproducibility.md#chuẩn-bị-windows--powershell). Đặt `OPENAQ_API_KEY` trong `.env.k8s`, hoặc truyền `--source-env <đường-dẫn>` tới tệp `.env` đang dùng. Script lưu thông tin đăng nhập K8s trong `.env.k8s` và tạo Secret trong namespace `air-quality`. Giữ tệp này để chạy lại với các PVC cũ.
3. Dừng stack Compose của chính dự án nếu đang chạy. Docker và kind dùng chung RAM của Docker Desktop. Trong lần kiểm tra trên máy 16 GiB, Docker được cấp khoảng 7,7 GiB và chạy một stack tại một thời điểm.
4. Từ thư mục gốc của repo, chạy các lệnh sau:

```powershell
.\.venv\Scripts\python.exe infra/k8s/deploy.py up
.\.venv\Scripts\python.exe infra/k8s/deploy.py dashboard
```

Lần đầu script tạo cụm, nạp image, cấu hình quyền đọc MinIO cho Trino và chờ các Deployment sẵn sàng. Lệnh `dashboard` cần thấy bản ghi giờ hợp lệ trong Trino trước khi tạo biểu đồ. Script tạm dùng cổng loopback `18088` và `18080` để tái sử dụng bộ khởi tạo dashboard của repo.

Mở [dashboard Air Quality trên K8s](http://127.0.0.1:18089/superset/dashboard/air-quality-hanoi/). Đăng nhập bằng `SUPERSET_ADMIN_USERNAME` và `SUPERSET_ADMIN_PASSWORD` trong `.env.k8s`. Dashboard chỉ lắng nghe trên loopback của máy Windows.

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
