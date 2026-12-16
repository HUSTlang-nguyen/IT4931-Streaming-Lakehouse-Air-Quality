# Pipeline Health

[Đối soát replay_mac01 và 5 hàng ops_metrics](monitoring.json). Topic có 1.200 event sinh, 2 partition. Spark ghi Bronze/Silver/hourly 1.200 mỗi bảng, daily 52. Test độc lập tính lại mean và count từ Gold cho 1.220 cửa sổ, so Redis từng sensor và giờ bắt đầu, không có sai khác. Không suy rộng sang mọi correction vượt watermark.

Trong lần chạy đầu, historical progress báo 2.400 lượt đọc do materialize cả dead letter và good events. Không coi đây là số event duy nhất. Sau đó bổ sung persist/unpersist đầu micro-batch. Q1 đọc 1.200 event. Q2 batch 0 có 1.220 state rows, 971.808 byte, batch 1 dọn còn 36 hàng. Memory có thể chưa giảm ngay sau eviction. Dùng observed_at, query_name, batch_id để đọc [SQL](../../sql/pipeline-health.sql). Kafka backlog là chênh offset theo partition lúc Spark lấy mẫu, không phải group lag. Dữ liệu AvailableNow đã được publish trước khi query bắt đầu nên input rate ban đầu có thể bằng 0.

Bộ thu đọc recentProgress hữu hạn, dùng MERGE theo query_id và batch_id. Lỗi ghi được cảnh báo và thử lại khi hàng còn trong history. Ghi telemetry trên cùng driver có chi phí và có thể bỏ lỡ progress khi treo lâu. Chưa có hệ thống cảnh báo bên ngoài.

[Kiểm tra sau sửa](trino-replay.json) trên bốn mẫu OpenAQ thật cho thấy batch 0 của history, dedup và windows lần lượt đọc 4, 4 và 4 hàng. [Kiểm tra Chrome](dashboard-browser.json) xác nhận cả chín truy vấn trả 200. Chart thứ tám rỗng đúng nghiệp vụ vì replay chỉ có backtest.
