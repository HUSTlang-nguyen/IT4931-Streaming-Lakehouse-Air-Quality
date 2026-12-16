# Kiểm chứng Spark → Redis

Ngày 16/12/2026 trên Mac ARM64, Spark 3.5.6 local[2], Redis 7.4.7. Bằng chứng ở [progress thật](streaming-progress.json), [đối soát Kafka](monitoring.json) và `tests/integration/test_streaming_agg.py`.

## Dữ liệu và kết quả

Từng file đầu vào giả lập một đợt dữ liệu, dùng cùng schema Kafka. Đợi processAllAvailable trước batch kế tiếp. Tất cả thời gian bên dưới là UTC ngày 01/01/2026.

| Đợt | Đầu vào | Quan sát |
|---|---|---|
| 1 | 10h hai bản giống nhau, 11h | Q1 nhận 3, Q2 nhận 2 |
| 2–3 | 14h, 15h | Watermark thực tế đạt 12h sau trigger dọn state |
| 4 | 13h, 07h | Q1 loại 1 hàng do watermark, Q2 nhận 13h |
| 5 | 13h sửa 30 thành 35 và bản trùng | Cửa sổ 10h–16h có 10, 20, 35, 40, 50 |

Redis trả avg 31, min 10, max 50, độ lệch chuẩn tổng thể 14,2829, 5/6 giờ, coverage 83,33%. Xem key thật và hash trong JSON. TTL quan sát 172.795 giây. Update xuất cửa sổ còn mở. Append trên query window độc lập chỉ xuất hai cửa sổ đã đóng khi watermark đạt 12h. Không hạ kiểm tra correctness của Spark.

Gọi lại sink với cùng batch và mở lại checkpoint giữ nguyên hash. Bản ghi cũ hơn không ghi đè. Test correction gắn null loại giá trị cũ, generation khác bị từ chối. Test trỏ client vào loopback không có Redis kiểm tra retry hữu hạn rồi báo lỗi. Không coi đây là crash Redis vật lý. Lua nguyên tử từng key, không có giao dịch chung với Iceberg. Giới hạn Redis 64 MiB, container 128 MiB, noeviction, AOF, TTL mặc định 48 giờ. Redis chỉ mở trong mạng Compose.

## Thử lại

Chạy `dc run --rm --no-deps spark python -m pytest tests/integration/test_streaming_agg.py --run-integration -q -p no:cacheprovider` khi Redis healthy. Định nghĩa dc theo docs/demo.md. Dùng SCAN, HGETALL và TTL để truy vấn, không dùng KEYS trên toàn bộ keyspace.
