# Kịch bản demo Kubernetes · Air Quality Streaming Lakehouse

Demo khoảng 6–8 phút. Dùng PowerShell ở thư mục gốc repo. Gõ từng lệnh rồi chỉ kết quả liên quan. Bật Docker Desktop và đăng nhập Superset trước buổi trình bày.

## Màn hình cần mở

| Màn hình | Mở ở đâu | Nội dung trình bày |
| --- | --- | --- |
| PowerShell | Thư mục gốc dự án | Deployment, Pod, PVC, Job, log Collector/Spark và Redis |
| SQL Lab | [Superset SQL Lab](http://127.0.0.1:18089/sqllab/) | Chọn database **Air Quality Lakehouse** và tự gõ SQL đọc bảng Gold |
| Dashboard | [Chất lượng không khí Hà Nội](http://127.0.0.1:18089/superset/dashboard/air-quality-hanoi/) | PM2.5, PM10, độ phủ theo giờ và độ mới |
| VS Code | Các tệp ở cuối kịch bản | ACK, Spark checkpoint, Kubernetes PVC và SQL của dashboard |

## 1. PowerShell · triển khai và hạ tầng · 1 phút

Nếu cần trình diễn lệnh triển khai trên cụm đã chuẩn bị, gõ:

```powershell
.\.venv\Scripts\python.exe infra/k8s/deploy.py up
```

Lệnh có thể báo `unchanged` khi tài nguyên đã có. Quy trình dựng cụm mới nằm trong [README Kubernetes](README.md). Sau đó gõ từng dòng:

```powershell
$k = @('--kubeconfig', 'artifacts/local/k8s/kubeconfig', '-n', 'air-quality')
kubectl @k get pods,pvc,jobs
kubectl @k get svc
```

Chỉ 9 Pod dịch vụ `Running`, 7 PVC `Bound`, 2 Job `Completed` và Service Superset kiểu `NodePort`. Nói: “Kubernetes điều phối workload và cấp lưu trữ bền vững. Hai Job chuẩn bị topic Kafka và quyền đọc MinIO cho Trino. Superset đi qua cổng 18089 của Windows.”

## 2. PowerShell · chứng minh dữ liệu đi vào pipeline · 1–2 phút

```powershell
kubectl @k logs deploy/collector --tail=6
kubectl @k logs deploy/processor --tail=30 | Select-String 'batch_id'
```

Chỉ `sensor_id`, `resource`, `rows_acknowledged` ở Collector, rồi `batch_id`, `events` và `rejected` ở Spark. Mỗi log phản ánh một bước. Dòng gần nhất có thể gồm bản ghi gửi lại do kỳ thu chồng lấn. Dùng Trino ở bước sau để kiểm dữ liệu đã xử lý. Nếu bộ lọc Spark chưa hiện dòng nào, tăng `--tail=30` lên `--tail=100`.

Nếu thầy muốn xem Kafka trực tiếp:

```powershell
kubectl @k exec deploy/kafka -- /opt/kafka/bin/kafka-get-offsets.sh --bootstrap-server kafka:9092 --topic air-quality.live
```

Chỉ topic, partition và vị trí cuối log. Offset dùng để theo dõi vị trí đọc. Số hàng hợp lệ tính trên bảng Gold.

## 3. SQL Lab · tự gõ truy vấn Gold · 1 phút

Mở **SQL Lab**, chọn **Air Quality Lakehouse** rồi gõ:

```sql
SELECT station_name, parameter_name, count(value) AS valid_hours
FROM iceberg.live.hourly
GROUP BY 1, 2
ORDER BY 1, 2
```

Chạy truy vấn và đọc kết quả thực tế. `count(value)` đếm giờ có số đo. Lưu Quang Vũ có thể hiện 0 trong kỳ dù pipeline hoạt động. Nếu cần chạy cùng truy vấn từ terminal:

```powershell
$sql = 'SELECT station_name, parameter_name, count(value) AS valid_hours FROM iceberg.live.hourly GROUP BY 1,2 ORDER BY 1,2'
kubectl @k exec deploy/trino -- trino --server http://localhost:8080 --user airquality --output-format ALIGNED --execute $sql
```

## 4. PowerShell · minh họa nhánh NoSQL Redis · 1 phút

```powershell
$keys = kubectl @k exec deploy/redis -- redis-cli --scan --pattern 'aq:v1:live:window:*'
$key = $keys | Select-Object -First 1
kubectl @k exec deploy/redis -- redis-cli HGETALL $key
kubectl @k exec deploy/redis -- redis-cli TTL $key
```

Chỉ `window_start`, `valid_hours`, `avg_value` và TTL. Nói: “Redis trả nhanh một cửa sổ 6 giờ theo khóa; Trino đọc lịch sử từ Iceberg.” Khi không còn khóa do TTL hoặc thời điểm demo, dùng hình bằng chứng đã chụp trong [báo cáo](../../docs/bao-ve/IT4931-Bao-cao.pdf).

## 5. Superset · giải thích giao diện · 1 phút

1. Rê chuột vào một điểm **PM2.5** và chỉ trạm, giờ Việt Nam, đơn vị µg/m³.
2. Chuyển sang **PM10** rồi xem **Độ phủ giờ theo trạm** và **Độ mới từng sensor**.
3. Đối chiếu với số giờ hợp lệ ở SQL Lab. Ô trống thể hiện giờ thiếu số đo hợp lệ.

## 6. VS Code · chỉ code khi thầy hỏi · 1 phút

- [Collector](../../src/air_quality/collector/service.py) — mở `publish(events)` và `state.acknowledge` để giải thích chỉ lưu tiến độ sau ACK.
- [Spark Processor](../../src/air_quality/processing/jobs.py) — mở `readStream`, `foreachBatch` và `checkpointLocation`.
- [Kubernetes pipeline](pipeline.yaml) — mở `Recreate` và mount `/app/checkpoints` để giải thích một tiến trình ghi và dữ liệu còn sau khi thay Pod.
- [Dashboard](../../src/air_quality/dashboard.py) — chỉ `hourly_sql` và phần đổi giờ Việt Nam.

Nếu thầy hỏi minh chứng phục hồi, có thể kiểm ID checkpoint hiện tại bằng `kubectl @k exec deploy/processor -- cat /app/checkpoints/spark/live/metadata`. Kết quả đối chiếu trước và sau lần khởi động lại đã được lưu trong [bằng chứng chạy cụm](../../artifacts/reports/k8s-runtime-audit.json).
