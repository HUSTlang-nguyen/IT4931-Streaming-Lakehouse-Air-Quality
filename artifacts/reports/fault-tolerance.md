# Chịu lỗi và phục hồi trên Mac ARM64

Ngày 16/12/2026, base f39b307 có sửa local. [Kết quả](recovery-metrics.json) từ `scripts/recovery_exercise.py` dùng `infra/compose.recovery.yaml`. Project ngẫu nhiên riêng, không publish cổng, volume và checkpoint riêng. Đầu tiên gửi bốn event và đợi Spark commit batch 0. Sau từng SIGKILL, khởi động lại service rồi gửi bốn phiên bản mới của cùng bốn khóa. Kỳ vọng processor đọc tiếp và commit batch kế.

| Service bị kill | Giây đến commit tiếp | Quan sát và cách diễn giải |
|---|---:|---|
| Processor | 25,397 | Processor dùng lại checkpoint và ghi batch 1. Khởi động JVM nằm trong thời gian đo. |
| Kafka | 38,984 | Broker nhận lại producer, batch 2 được commit. Một broker không có failover. |
| MinIO | 24,618 | Spark ghi tiếp qua catalog, batch 3 được commit. Phải giữ volume. |

Thời gian gồm lệnh dừng, khởi động, publish, xử lý và polling mỗi 2 giây. Một lần mỗi tình huống. Đây là lỗi ở ranh giới batch, chưa thử mất máy hoặc kill đúng lúc commit. Sau cả ba lần, so sánh tập ID kỳ vọng với Bronze cho đủ 16 ID, không thiếu hay trùng. Silver còn 4 khóa, Gold có 4 giờ hợp lệ. Không suy ra mọi sink commit đồng thời. [Restore bảng](iceberg-bucketing.json) khớp 1.000 hàng, schema và exceptAll hai chiều. Backup cùng warehouse không bảo vệ trước mất toàn bộ đĩa.
