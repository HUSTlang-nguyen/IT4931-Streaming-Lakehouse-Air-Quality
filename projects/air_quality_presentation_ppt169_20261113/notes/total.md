# 01_cover

Kính thưa các thầy cô trong hội đồng phản biện học phần Big Data IT4931. Hôm nay, em xin phép đại diện nhóm báo cáo kết quả thiết kế và triển khai đồ án: "Hệ thống Streaming Lakehouse Giám sát & Dự báo Chất lượng Không khí tại Hà Nội".
Đồ án tập trung giải quyết bài toán tiếp nhận dữ liệu thời gian thực từ nguồn OpenAQ v3 tại hai trạm quan trắc ĐHBK Hà Nội và CV Nhân Chính, lưu trữ theo kiến trúc Medallion trên Apache Iceberg và xây dựng mô hình dự báo PM2.5 bằng Spark MLlib. Toàn bộ hệ thống được triển khai trên nền tảng Docker với chi phí tài nguyên tối ưu, sẵn sàng mở rộng cho quy mô thành phố.

---

# 02_problem_and_scope

Khi khảo sát thực tế 180 ngày nguồn OpenAQ với hơn 200.000 bản ghi, nhóm đã phát hiện những thách thức dữ liệu lớn đặc thù:
Thứ nhất, dù timestamp đo cách nhau 5 phút nhưng reported interval nguồn lại là 1 giờ. Nếu tự ý tính trung bình raw 5 phút sẽ ngụy tạo bản chất vật lý; do đó chúng em sử dụng trực tiếp giá trị trung bình từ endpoint /hours của OpenAQ.
Thứ hai, thực tế tồn tại những khoảng thiếu kéo dài tới 87 giờ liên tục. Nguyên tắc thiết kế của nhóm là giữ nguyên NULL trên trục thời gian, tuyệt đối không điền số 0 làm sai lệch trực quan và làm hỏng mô hình ML.
Cuối cùng, hệ thống cam kết chạy ổn định toàn bộ stack trong giới hạn 8 GiB RAM của máy trạm cá nhân, chứng minh tính khả thi của giải pháp Lakehouse học tập.

---

# 03_architecture

Đây là sơ đồ kiến trúc phân tán khép kín của hệ thống gồm 5 tầng:
Tầng Ingestion sử dụng Python Collector với rate-limiter SQLite bền vững, ghi file raw xuống đĩa trước khi gửi mạng.
Tầng Message Queue sử dụng Apache Kafka 3.9.1 với 2 partitions, retention 720 giờ.
Tầng Compute là Apache Spark 3.5.6 Structured Streaming chạy trong Docker Python 3.11, biến đổi vi-lô an toàn.
Tầng Lưu trữ cốt lõi là Apache Iceberg 1.9.2 kết hợp MinIO S3 và Iceberg REST Catalog chạy SQLite WAL mode, tách biệt hoàn toàn giữa lưu trữ và tính toán.
Cuối cùng, Trino 476 đóng vai trò Query Engine truy vấn trực tiếp Parquet files trên MinIO mà không cần nạp vào relational database, phục vụ cho Dashboard 8 biểu đồ Superset và mô hình Spark MLlib.

---

# 04_medallion

Kiến trúc dữ liệu tuân thủ mô hình Medallion 3 tầng trên Apache Iceberg:
Tầng Bronze lưu trữ nguyên vẹn JSON thô kèm UUID event_id để truy vết nguồn gốc.
Tầng Silver chuẩn hóa đơn vị, múi giờ UTC và áp dụng khóa nghiệp vụ gồm cảm biến, loại chuỗi và khoảng đo. Đoạn code PySpark bên phải thể hiện lệnh MERGE idempotent: chỉ observation mới hơn mới được phép cập nhật hàng hiện có. Cơ chế này đảm bảo khi hệ thống replay hoặc gặp mạng lặp, bảng Silver không bao giờ bị nhân bản bản ghi.
Tầng Gold tính toán các bảng hourly, daily và freshness theo dạng atomic snapshot. Khi có dữ liệu đến muộn (late data), vi-lô sẽ tái tính toán và commit snapshot mới trong 1 transaction, đảm bảo Trino không bao giờ nhìn thấy bảng rỗng.

---

# 05_ingestion

Để đảm bảo tính bền vững của tầng thu thập, nhóm áp dụng nguyên tắc: "Ghi đĩa trước khi gửi mạng; mạng xong mới tăng checkpoint".
Mỗi trang API nhận về sẽ được ghi thành file JSON nguyên tử trên đĩa cùng mã băm hash kiểm tra lặp trang. Chỉ khi broker Kafka xác nhận ACK đủ 100% bản ghi thì checkpoint trong SQLite mới được tăng tiến.
Nhờ thiết kế này, hệ thống đã vượt qua toàn bộ các kịch bản kiểm thử khôi phục sự cố: Khi container crash trước Kafka, hệ thống đọc lại file raw trên đĩa; khi crash sau Kafka, tầng Silver MERGE tự động khử trùng; và sau khi restart toàn bộ cụm, 202.041 bản ghi lịch sử khớp 100% với 0 bản ghi trùng lặp.

---

# 06_forecasting

Về bài toán học máy, nhóm xây dựng mô hình Random Forest Regression trên Spark MLlib để dự báo nồng độ PM2.5 trước 1 giờ (t+1):
Đặc trưng đầu vào gồm nồng độ hiện tại, các độ trễ nhân quả lag 1, 2, 3, 24 giờ và chu kỳ giờ trong ngày. Chúng em thực hiện Inner Join theo đúng mốc thời gian thực để loại bỏ tự nhiên các điểm khuyết dữ liệu, tuyệt đối không lấy dòng kề trước gây rò rỉ.
Dữ liệu được chia theo trục thời gian 70% Train, 15% Validation và 15% Test tương lai, có boundary purge loại bỏ nhãn vượt biên.
Kết quả đánh giá trên cùng tập mẫu test: Tại ĐHBK, Random Forest đạt MAE 11.39 (cải thiện so với Persistence 11.75); tại Nhân Chính, Persistence baseline đạt kết quả tốt hơn. Nhóm báo cáo trung thực kết quả thực tế, tuân thủ nguyên tắc khách quan của khoa học dữ liệu.

---

# 07_dashboard_benchmarks

Trên tầng khai thác và phân tích:
Dashboard Superset gồm 8 biểu đồ trực quan hóa toàn diện: từ diễn biến thời gian thực, bản đồ vị trí trạm, chu kỳ phân phối theo giờ cho đến thước đo SLA chất lượng dữ liệu và so sánh Forecast vs Actual.
Đồng thời, nhóm đã thực hiện bài đo lường thực nghiệm Iceberg Compaction trên hơn 202.000 dòng dữ liệu thật: Kỹ thuật gom file nhỏ (bin-packing) đã giảm số lượng file từ 28 xuống 7 files (giảm 75%), dung lượng lưu trữ giảm 1.2 MB. Tính năng Partition Pruning giúp truy vấn tháng 7 chỉ quét đúng 1 file thay vì 4 files. Khả năng Time Travel qua Spark và Trino đều trả về kết quả khớp tuyệt đối 100%.

---

# 08_conclusion

Tổng kết lại, đồ án đã đạt được các mục tiêu kỹ thuật trọng tâm:
1. Xây dựng thành công hệ thống Streaming Lakehouse hoàn chỉnh từ Ingestion đến BI và ML, vận hành ổn định trên ngân sách RAM 8 GiB.
2. Vượt qua 100% các bài kiểm thử tự động (25 unit tests và 14 Spark integration tests), đảm bảo tính toàn vẹn dữ liệu 180 ngày.
3. Đóng góp bài học thiết kế sâu sắc về việc tôn trọng ngữ nghĩa dữ liệu nguồn, sức mạnh của MERGE idempotent và sự trung thực trong đánh giá mô hình học máy.
Hệ thống được đóng gói bài bản với bộ 7 bài lab thực hành và CLI vận hành chuyên nghiệp `air_quality.cli`, sẵn sàng cho việc mở rộng mạng lưới quan trắc chất lượng không khí trên quy mô lớn.
Em xin chân thành cảm ơn quý thầy cô đã chú ý lắng nghe!
