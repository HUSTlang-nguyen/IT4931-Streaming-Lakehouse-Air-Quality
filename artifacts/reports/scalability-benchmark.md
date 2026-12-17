# Hiệu năng Kafka → Spark trên Mac ARM64

Ngày 16/12/2026, base f39b307 có thay đổi local. Máy 8 CPU logic, 8 GiB, Docker 3,82 GiB. Kafka 3.9.1 một broker, Spark 3.5.6, Python 3.11, JVM 17, quota job 2 CPU và 2.800 MiB. Chạy tuần tự bằng `.venv/bin/python scripts/run_scalability.py`. Dữ liệu sinh seed 42, 100 sensor ảo, không chèn duplicate hay late, gửi theo trang 500, không giới hạn rate. Mỗi lần tạo topic mới, checkpoint mới, retention 24 giờ. So khớp số ACK và số hàng hợp lệ.

| Hàng | Partitions | local[N] | ACK/s | Giây đọc | Hàng/s | Median batch ms | CPU % đỉnh mẫu | MiB đỉnh mẫu |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1000 | 1 | 1 | 6779 | 4.81 | 208 | 3912 | 199 | 461 |
| 10000 | 1 | 1 | 15668 | 7.24 | 1381 | 3090 | 210 | 578 |
| 10000 | 2 | 1 | 21593 | 5.58 | 1793 | 2366 | 218 | 665 |
| 10000 | 1 | 2 | 23035 | 6.64 | 1506 | 2888 | 211 | 594 |
| 10000 | 2 | 2 | 21371 | 6.50 | 1538 | 2958 | 207 | 518 |
| 50000 | 2 | 2 | 17952 | 14.11 | 3543 | 1044 | 235 | 808 |
| 50000 | 4 | 2 | 24050 | 17.12 | 2921 | 1464 | 229 | 795 |

## Tốc độ xử lý toàn lần đọc

```text
 1000  P1 N1  ██ 208
10000  P1 N1  ████████████ 1381
10000  P2 N1  ███████████████ 1793
10000  P1 N2  █████████████ 1506
10000  P2 N2  █████████████ 1538
50000  P2 N2  ██████████████████████████████ 3543
50000  P4 N2  ████████████████████████ 2921
```

ACK/s bao gồm sinh và serialize. Cột hàng/s chia tổng số bản ghi cho thời gian từ khi khởi động query đến khi AvailableNow kết thúc, sau khi Kafka nhận đủ input. Không gồm tạo SparkSession. Đọc tối đa 5.000 offsets/trigger, parse, normalize, đếm valid. Không có Silver MERGE, Redis, ML hoặc network WAN trong phép đo. CPU/memory lấy mẫu docker stats cho riêng job, CPU có thể vượt 100% trên hai lõi. Không đo latency từng event. Backlog lấy từ hai bản đồ offset Spark quan sát, không phải committed consumer group lag. Xem [progress và mẫu tài nguyên](scalability-benchmark.json).

Mỗi ô một lần nên không khẳng định cấu hình tối ưu. Với 10.000 hàng và một luồng, tăng lên hai partition đạt 1.793 so với 1.381 hàng/s. Ở 50.000 hàng, hai luồng và bốn partition chậm hơn hai partition. Chi phí chia task và quota CPU là giả thuyết cần profiler để kết luận. Batch đầu có overhead khởi động. Hàng/s ở tải lớn hơn không đo khả năng scale-out trên nhiều máy.

Bốn sensor có modal gap raw 300 s và hours 3.600 s trong mẫu 180 ngày. Nếu 1.000 sensor gửi đều 12 lần/giờ thì 1.000 × 12 × 24 × 365 = 105.120.000 bản ghi/năm. Đây là ngoại suy, tải lớn nhất đã thử là 50.000 hàng/lần.
