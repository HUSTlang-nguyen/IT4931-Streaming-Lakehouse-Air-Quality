# IT4931 · Streaming Lakehouse for Air Quality Monitoring

Đại học Bách khoa Hà Nội · Bản thực nghiệm 16/12/2026 · [Đối chiếu yêu cầu](course-requirements-audit.md)

## I. Bài toán

Một biểu đồ theo giờ có thể che mất dữ liệu trễ, giờ mất kết nối hoặc số đo vừa được hiệu chỉnh. Nhóm xây dựng hệ thống theo dõi PM2.5 và PM10 tại ĐHBK và Công viên Nhân Chính. Người phân tích cần xem lịch sử, phát hiện khoảng trống, tra nhanh cửa sổ gần nhất và so sánh dự báo PM2.5 trước một giờ với thực tế.

OpenAQ v3 cung cấp hai loại chuỗi cho bốn sensor. Trên [mẫu 180 ngày](../artifacts/reports/source-coverage.json), khoảng cách phổ biến của measurements là 300 giây và hours là 3.600 giây. Vì reported interval của raw có thể chồng lấn, hệ thống dùng mean từ hours cho Gold và ML. Lưu UTC, hiển thị giờ Việt Nam, đơn vị µg/m³. Thiếu dữ liệu giữ null. Hai địa điểm không đại diện toàn Hà Nội. Phạm vi không gồm AQI hay khuyến cáo sức khỏe.

### Yêu cầu và quy mô

- Chức năng gồm live, thu bù, phát lại, chuẩn hóa, lưu nguồn, cập nhật bản sửa, tổng hợp, SQL, dashboard và RF theo trạm.
- Yêu cầu phi chức năng gồm truy vết đến nguồn, tái chạy không cộng trùng, cô lập thử nghiệm, giới hạn state và có đường khôi phục. Chưa đặt SLA latency hoặc uptime khi chưa có phép đo dài hạn.
- Từ 27/04 đến 24/10/2026 có 202.041 event nguồn trong snapshot lịch sử. [Đối soát](../artifacts/reports/lakehouse-history-reconciliation.json) cho 17.280 ô giờ, 1.184 ô thiếu. Những đặc điểm cần giải quyết là tốc độ phát liên tục, dữ liệu lồng nhau, giá trị không hợp lệ, bản sửa, lịch sử tăng dần và nhiều nhu cầu đọc. Tập dữ liệu hiện tại còn nhỏ. 105,12 triệu hàng/năm là giả định nếu 1.000 sensor gửi đều 5 phút/lần.

## II. Kiến trúc và thiết kế

```mermaid
flowchart TD
    O[OpenAQ hoặc archive] --> C[Python Collector]
    C --> K[Kafka]
    K --> Q[Spark Structured Streaming]
    Q --> H[Iceberg Bronze → Silver → Gold trên MinIO]
    Q --> D[Q1 event time và dedup]
    D --> P[Parquet append]
    P --> W[Q2 window 6 giờ, slide 1 giờ]
    W --> R[Redis]
    R --> U[Truy vấn thời gian thực]
    H --> M[Spark MLlib]
    M --> F[Iceberg forecast]
    F --> T[Trino]
    H --> T
    Q -. progress .-> A[Iceberg ops_metrics]
    W -. progress .-> A
    A --> T
    T --> S[Superset]
```

Nhóm chọn Kappa vì cả ba chế độ ingestion đều có thể biểu diễn thành sự kiện Kafka và dùng chung Spark transformations. Nếu xây thêm đường batch ingestion riêng sẽ phải duy trì hai cách hiểu correction và missing data. Các job Gold, ML và benchmark đọc kết quả đã qua pipeline. Kafka giữ log hữu hạn, archive giúp tái phát khi lịch sử nằm ngoài retention.

Collector Python thuận tiện cho JSON, pagination và retry. Kafka tách tốc độ tải API khỏi xử lý. Spark hỗ trợ event time, SQL và MLlib trên cùng runtime. Iceberg cho snapshot, MERGE và time travel trên object store MinIO. REST catalog chia sẻ bảng giữa Spark và Trino. Trino cung cấp SQL cho Superset, PostgreSQL lưu metadata giao diện. Redis là NoSQL phục vụ đọc theo key, có TTL và có thể tái tạo. [Sơ đồ chi tiết](architecture.md) ghi rõ checkpoint và ranh giới commit.

Docker Compose được dùng theo ngoại lệ nhóm đã thống nhất với giảng viên. Máy ARM64 8 GiB, Docker khoảng 3,82 GiB. Ưu tiên chạy theo lượt ingestion và BI. Một broker, một object store và Spark local không chứng minh khả năng chịu mất máy hay scale-out đa nút.

## III. Chi tiết triển khai

### 3.1. Thu thập, lưu trữ và chất lượng

Collector lưu provenance, chỉ tiến checkpoint sau ACK. Envelope hỏng đi dead letter. Bronze loại retry theo event_id. Silver dùng sensor, loại chuỗi, đầu và cuối kỳ, chọn bản mới nhất theo ingested_at và event_id. Gold tạo grid theo giờ, daily theo ngày Việt Nam và freshness. Tái tính toàn bảng giúp correction cập nhật cả daily, chi phí tăng theo lịch sử. [Từ điển](data-dictionary.md) và [code walkthrough](code-walkthrough.md) giải thích quy tắc.

### 3.2. Streaming và serving

Spark 3.5.6 giới hạn ghép nhiều toán tử stateful trong Update mode. Nhóm tách dedup và aggregate bằng file sink append có commit log. Watermark 3 giờ dùng period_end. Q1 chặn event sai hợp đồng. Q2 phân theo trạm, sensor, pollutant, series và đơn vị. Với hours, sáu slot theo giờ UTC modulo 6 giữ bản sửa mới nhất của từng giờ trong window nửa mở. Độ phủ tính trên sáu giờ. Một key Redis lưu toàn bộ snapshot, Lua từ chối batch cũ và ghi lặp. Redis lỗi tạm thời được retry hữu hạn. Không có transaction chung giữa các sink.

Trong [bài thử watermark](../artifacts/reports/redis-streaming.md), khi watermark đạt 12h, event 13h được nhận và 07h bị loại. Cửa sổ 10h–16h có 5 giá trị, trung bình 31. Trong [rehearsal](../artifacts/reports/monitoring.json), Kafka ACK 1.200 hàng sinh, Bronze, Silver và hourly đều 1.200, daily 52. Cả 1.220 window khớp count và mean tính độc lập từ Gold. Bốn mẫu công khai tháng 10 cũng đi qua Collector replay riêng. Không có lần gọi OpenAQ live mới trên Mac.

### 3.3. Spark, storage và dự báo

[Thực nghiệm Spark](../artifacts/reports/spark-skills.md) gồm rolling 24 giờ, pivot/unpivot, grouped Pandas, UDF tổng hợp, hai physical join plans, cache và partition spec. Thêm bucket[4] làm số file tăng từ 2 lên 4 trên 1.000 hàng, không áp dụng lên live. [Thử nghiệm Iceberg trước đây](../artifacts/reports/iceberg-benchmark.json) giảm 28 file xuống 7 nhưng median phía client từ 2,178 lên 2,204 giây.

MLlib RF riêng từng trạm dự báo t+1. Vector gồm current, lag 1/2/3/24, giờ địa phương, mean, độ lệch chuẩn và số giờ hợp lệ trong (t−24h,t]. Giữ đúng lag qua gap. Chia thời gian 70/15/15, loại nhãn vượt ranh giới, chọn depth bằng validation. Operational lọc input theo issued_at và từ chối target đã qua. Model cũ phải train lại.

| Dữ liệu thật, phiên bản trước rolling | n test | RF MAE / RMSE | Persistence MAE / RMSE |
|---|---:|---:|---:|
| ĐHBK | 555 | 11,3942 / 16,6638 | 11,7468 / 15,0972 |
| Nhân Chính | 649 | 6,7809 / 9,4208 | 5,7281 / 7,2831 |

[Báo cáo lịch sử](../artifacts/reports/ml-evaluation.json) không cho thấy RF thắng đồng đều. [Lần train mới](../artifacts/reports/synthetic-rehearsal-ml.json) chỉ kiểm tra đường xử lý bằng dữ liệu sinh. Chưa đánh giá lại accuracy dữ liệu thật cho feature mới. Backtest snapshot không tái dựng đầy đủ thời điểm từng quan sát sẵn có trong quá khứ.

### 3.4. Khả năng mở rộng và vận hành

[Benchmark](../artifacts/reports/scalability-benchmark.md) có bảy cấu hình, seed 42. Với local[2], 50.000 hàng và 2 partition đạt 3.543 hàng/s ở bước đọc và chuẩn hóa, 4 partition đạt 2.921. Không đo toàn tuyến trong phép thử này. [Monitoring](../artifacts/reports/monitoring.md) thu progress, duration, watermark, state và offset backlog. Dùng SQL qua Trino, dashboard Superset và Redis CLI theo [hướng dẫn demo](demo.md).

[Recovery](../artifacts/reports/fault-tolerance.md) tách môi trường SIGKILL khỏi dữ liệu chính. [Bảo mật](security.md) mô tả quyền thực tế và giới hạn. CI chạy offline không cần API key. [Kết quả cuối](../artifacts/reports/kappa-final-verification.json) phân biệt kiểm thử local, lịch sử và phần chưa kiểm chứng.

## IV. Bài học kinh nghiệm

| Nhóm | Vấn đề | Cách đã thử | Giải pháp và kết quả | Điểm rút ra |
|---|---|---|---|---|
| 1. Thu thập | Raw cách nhau 5 phút nhưng có interval một giờ | Đối chiếu metadata, coverage và hours | Dùng hours cho phân tích, giữ raw để truy vết | Phân biệt cadence với khoảng đo. Chưa thử nhiều nhà cung cấp |
| 2. Spark | Lag theo hàng dễ vượt gap | Test cố ý bỏ giờ 25 | Exact join loại mẫu giờ 26 thiếu lag1, range theo giây cho rolling | Dùng timestamp và kiểm biên hai đầu |
| 3. Streaming | Retry và correction có ID khác nhau | Đưa duplicate, late và correction qua các batch riêng | Q1 dedup, Q2 giữ revision, Redis hash cho mean 31 | Kiểm watermark thực thay vì suy từ thời gian chờ |
| 4. Lưu trữ | Nhiều file nhỏ | So compaction và thử bucket trên bảng độc lập | Compaction 28→7, bucket 2→4 file | Xem phân bố và số file trước khi đổi partition spec |
| 5. Tích hợp | Java home amd64 và gói Debian cũ trên Mac ARM64 | Build theo pin cũ gặp lỗi apt, kiểm bản khả dụng | Xác định Java home từ java thực tế, JRE 17.0.21.1 chạy Spark | Kiểm tra cả kiến trúc image và package. Chưa thử cân bằng tải |
| 6. Hiệu năng | Cache và partition không luôn giảm thời gian | Đo bốn storage level và bảy cấu hình Kafka/Spark | Ghi riêng materialization và median ba lần tái dùng | Tách warm-up và chỉ kết luận trong tải đã đo |
| 7. Giám sát | 1.200 ACK nhưng history báo 2.400 lượt đọc | Đối chiếu progress với event_id, kiểm hai action parse | Persist đầu batch và unpersist trong finally | Không cộng lượt scan thành số event. Chưa có cảnh báo ngoài |
| 8. Mở rộng | Hai trạm không thể hiện tải cao | Sinh 100 sensor ảo, đến 50.000 hàng | Cô lập topic và đối soát valid với ACK | Một máy chỉ kiểm tra parallelism local. Autoscaling và chi phí cloud chưa đo |
| 9. Chất lượng và kiểm thử | Test dò cú pháp bucket thất bại | Đọc SHOW CREATE TABLE và REST | REST xác nhận source-id của bucket[4], restore khớp 1.000 hàng | Kiểm chứng semantics thay vì phụ thuộc định dạng SQL |
| 10. Bảo mật | Trino dùng root MinIO | Tạo reader và thử đọc, ghi vào key thử riêng | List/head thành công, PutObject bị từ chối | Tách quyền storage với quyền SQL. TLS, audit tập trung và compliance chưa nghiệm thu |
| 11. Chịu lỗi | Cần biết khi nào pipeline xử lý lại được | SIGKILL riêng từng service và restore snapshot | Xem thời gian commit và đối soát trong báo cáo recovery | Healthcheck xanh chưa chứng minh đầy đủ dữ liệu. Chưa có replication đa máy |
