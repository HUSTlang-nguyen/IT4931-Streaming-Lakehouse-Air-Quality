<!-- ppt-master-schema: design-spec/v1 -->
# Air Quality Streaming Lakehouse - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | air_quality_presentation |
| Canvas Format | PPT 16:9 (1280×720) |
| Page Count | 8 |
| Primary Language | vi-VN |
| Target Audience | Giảng viên và hội đồng phản biện đồ án môn học Big Data (IT4931 - HUST) |
| Communication Intent | Báo cáo kết quả thiết kế và triển khai thực tế hệ thống Streaming Lakehouse chất lượng không khí, làm rõ các quyết định kỹ thuật, kiến trúc Medallion và mô hình dự báo MLlib. |
| Desired Audience Outcome | Hội đồng đánh giá cao tính chặt chẽ của pipeline, khả năng xử lý late data/dedup, việc áp dụng đúng công nghệ Big Data (Kafka, Spark, Iceberg, Trino) và phương pháp đánh giá ML trung thực. |
| Core Message / Ask / Action | Hệ thống Streaming Lakehouse kết hợp PySpark, Iceberg và Spark MLlib đã vận hành thành công trên dữ liệu thực tế tại Hà Nội, đảm bảo tính toàn vẹn dữ liệu và chứng minh năng lực kiến trúc Big Data hoàn chỉnh. |
| Delivery Context | Thuyết trình trực tiếp khoảng 15-20 phút kèm slide trình chiếu và phiên hỏi đáp kỹ thuật với hội đồng. |
| Artifact Afterlife | Tài liệu lưu trữ đồ án, slide bảo vệ học phần IT4931 và tài liệu tham khảo cho các bài thực hành Big Data. |
| Reading Mode | presentation |
| Content Strategy | balanced default |
| Design Style | Học thuật Kỹ thuật (Technical Academic) |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — workflow default |
| Custom Animations | disabled — workflow default |
| Narration Audio | disabled — workflow default |
| Created Date | 2026-11-14 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 × 720 |
| viewBox | 0 0 1280 720 |
| Margins | 40px |
| Content Area | 1200 × 640 |

## III. Visual Theme

### Theme Style

- **Mode**: custom
- **Mode behavior**: Cấu trúc kim tự tháp (pyramid): Mở đầu với luận điểm và bài toán, trình bày kiến trúc giải pháp Streaming Lakehouse, chứng minh tính chặt chẽ bằng bằng chứng thực nghiệm (code, bảng Iceberg, metrics ML) và kết luận bài học kỹ thuật.
- **Visual style**: custom
- **Visual style behavior**: Swiss minimal kết hợp bố cục kỹ thuật kỷ luật, sử dụng tỷ lệ lưới chặt chẽ, tương phản cao, phân tách khối rõ ràng cho sơ đồ kiến trúc, bảng số liệu và code blocks.
- **Theme**: Học thuật Kỹ thuật (Technical Academic)
- **Tone**: Chuẩn mực, sắc sảo, đáng tin cậy và học thuật

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Nền trang chính |
| Secondary background | #F5F7FA | Khối card, container số liệu và bảng phụ |
| Primary | #003366 | Tiêu đề chính, thanh phân cách, điểm nhấn nhận diện ĐHBK |
| Accent | #E63946 | Điểm nhấn quan trọng, cảnh báo, metrics nổi bật |
| Secondary accent | #2A9D8F | Điểm nhấn kỹ thuật Lakehouse, trạng thái thành công |
| Body text | #1D2A44 | Văn bản nội dung chính |
| Secondary text | #64748B | Chú thích phụ, metadata, nhãn trục |
| Divider | #E2E8F0 | Đường kẻ phân tách, border lưới |

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | sans-serif/bold | Be Vietnam Pro | Arial | sans-serif |
| Body | sans-serif/regular | Be Vietnam Pro | Arial | sans-serif |

- **Title stack**: Be Vietnam Pro, Arial, sans-serif
- **Body stack**: Be Vietnam Pro, Arial, sans-serif

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 16 |
| Title | 32 |
| Subtitle | 20 |
| Annotation | 12 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: Từ trên xuống dưới, từ trái sang phải; tiêu đề định hướng thông điệp cốt lõi, phần thân hiển thị cấu trúc hoặc bằng chứng kỹ thuật, chân slide là nhận định tổng kết.
- **Composition tendency**: Grid layout có card container rõ ràng, tỷ lệ cân đối giữa sơ đồ luồng dữ liệu, bảng số liệu và các trích đoạn mã nguồn then chốt.
- **Cross-page continuity**: Header đồng nhất với mã hiệu đề tài IT4931, màu nhấn xanh Navy ĐHBK (#003366) và đỏ (#E63946), footer đánh số slide rõ ràng.
- **Spacing posture**: open
- **Spacing anchors**: margin 40px, block gap 24px, column gutter 20px, corner radius 8px, body leading 24px

## VI. Icon Usage Specification

- **Primary bundled library**: tabler-outline
- **Stroke width**: 2

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## IX. Content Outline

### Part 1: Bối cảnh và Đặt vấn đề

#### Slide 01 - Giới thiệu Đề tài
- **Audience move**: Chưa nắm rõ đề tài → Nắm được tên đề tài, mục tiêu Streaming Lakehouse cho dữ liệu chất lượng không khí tại Hà Nội và phạm vi nghiên cứu.
- **Relationships**: Đề tài môn học Big Data IT4931 gắn kết hai trạm quan trắc thực tế (ĐHBK Hà Nội và CV Nhân Chính) thông qua nguồn OpenAQ v3.
- **Composition**: Cover ấn tượng, tiêu đề lớn nổi bật, thẻ thông tin sinh viên & học phần, 3 nhãn phạm vi công nghệ cốt lõi (Streaming, Lakehouse, MLlib).
- **Title**: Hệ thống Streaming Lakehouse Giám sát & Dự báo Chất lượng Không khí Hà Nội
- **Core message**: Xây dựng nền tảng Big Data hiện đại kết hợp Kafka, Spark Streaming, Iceberg và Spark MLlib trên dữ liệu đo thực tế tại Hà Nội.
- **Content**:
  - Học phần: IT4931 - Big Data, SOICT - HUST
  - Nguồn dữ liệu: OpenAQ API v3 (4 sensors tại 2 trạm quan trắc)
  - Công nghệ trọng tâm: Kafka, PySpark Structured Streaming, Apache Iceberg, MinIO, Trino, Superset, MLlib

#### Slide 02 - Bài toán Dữ liệu lớn & Thách thức Kỹ thuật
- **Audience move**: Nghi ngờ mức độ phức tạp của bài toán 2 trạm → Thấy rõ thách thức kỹ thuật về tính toàn vẹn dữ liệu, late data và đánh đổi thiết kế.
- **Relationships**: 4 thách thức kỹ thuật cốt lõi tạo động lực cho các quyết định kiến trúc: Tính liên tục (Velocity), Bất toàn dữ liệu (Late/Gap), Trùng lặp (Idempotent MERGE), và Chống rò rỉ ML (No-leakage).
- **Composition**: Bố cục 4 card chia đều 2 cột, làm nổi bật chỉ số khảo sát thực tế và các câu hỏi kỹ thuật lớn.
- **Title**: Bài toán Kỹ thuật & Thách thức Dữ liệu lớn
- **Core message**: Hệ thống giải quyết trọn vẹn bài toán late data, chống trùng lặp idempotent và đánh giá ML khách quan thay vì chỉ dựng đường ống minh họa.
- **Content**:
  - Dữ liệu nguồn: 180 ngày lịch sử, 202.041 bản ghi raw & hourly, tỷ lệ dữ liệu khả dụng 91.6% - 94.0%.
  - Thách thức khoảng đo: Dữ liệu ghi nhận chu kỳ 5 phút nhưng reported interval nguồn là 1 giờ; cần xử lý đúng ngữ nghĩa tránh ngụy tạo số đo.
  - Xử lý mất mát: Khoảng thiếu (gap 87h) phải giữ null trong bảng Gold, không điền 0 gây sai lệch trực quan hóa và huấn luyện.
  - Ràng buộc môi trường: Toàn bộ stack vận hành ổn định trong ngân sách RAM 8 GiB của máy trạm local.

### Part 2: Kiến trúc Hệ thống & Tầng Dữ liệu

#### Slide 03 - Kiến trúc Tổng thể Streaming Lakehouse
- **Audience move**: Chưa hình dung luồng dữ liệu → Nắm trọn vẹn luồng dữ liệu từ OpenAQ Ingestion đến Serving BI và ML.
- **Relationships**: Chuỗi luồng dữ liệu tuần tự: OpenAQ v3 → Collector → Kafka 3.9.1 → Spark 3.5.6 → Iceberg 1.9.2 (MinIO) → Trino 476 → Superset 4.1.2 & Spark MLlib.
- **Composition**: Sơ đồ pipeline luồng ngang phân 5 giai đoạn, các khối công nghệ có biểu tượng và mô tả trách nhiệm rõ ràng.
- **Title**: Kiến trúc Tổng thể Streaming Lakehouse
- **Core message**: Kết hợp streaming thời gian thực và batch processing trên nền tảng lưu trữ bảng mở Apache Iceberg với REST Catalog.
- **Content**:
  - Ingestion: Python Collector với rate-limiter, retry lũy thừa, checkpoint SQLite và lưu raw archive trước khi ACK.
  - Message Queue: Apache Kafka 3.9.1 với 2 partitions, retention 720h, ACK an toàn.
  - Engine xử lý: Apache Spark 3.5.6 (Structured Streaming vi-lô và Batch) chạy trong container Python 3.11.
  - Storage & Catalog: MinIO S3 object storage và Iceberg REST Catalog chạy SQLite WAL mode.
  - Serving: Trino 476 truy vấn trực tiếp Iceberg metadata; Apache Superset hiển thị Dashboard 8 biểu đồ.

#### Slide 04 - Kiến trúc Medallion & Xử lý Late Data
- **Audience move**: Chưa rõ cách tổ chức dữ liệu Lakehouse → Hiểu rõ cơ chế biến đổi qua 3 tầng Bronze - Silver - Gold và lệnh MERGE idempotent.
- **Relationships**: Dữ liệu thô Bronze được làm sạch thành Silver qua khóa nghiệp vụ, sau đó tổng hợp thành Gold (hourly, daily, coverage, freshness).
- **Composition**: Bố cục 3 tầng dọc (Bronze - Silver - Gold) kèm khối code snippet thực tế của hàm `merge_silver` và `refresh_gold`.
- **Title**: Thiết kế Tầng Dữ liệu Medallion & MERGE Idempotent
- **Core message**: Khóa nghiệp vụ phân biệt series_kind kết hợp MERGE idempotent đảm bảo dữ liệu không bao giờ bị trùng lặp dù replay hoặc restart.
- **Content**:
  - Bronze (`lake.namespace.bronze`): Giữ payload JSON gốc, `event_id`, metadata nguồn và thời điểm nạp `ingested_at`.
  - Silver (`lake.namespace.silver`): Chuẩn hóa UTC, đơn vị, cờ kiểm định (`is_valid`, `rejection_reason`), dedup bằng business key `(sensor_id, series_kind, period_start, period_end)`.
  - Gold (`lake.namespace.gold`): Snapshot atomic cho `hourly`, `daily` (UTC+7, tính số giờ hợp lệ/24), `sensor_coverage` và `data_freshness`.
  - Cơ chế sửa đổi: Observation mới hơn được cập nhật đè số đo cũ; nếu crash giữa Silver và Gold, vi-lô retry an toàn.

### Part 3: Thu thập, Phục hồi & Khảo sát Thực tế

#### Slide 05 - Cơ chế Thu thập Dữ liệu & Khả năng Phục hồi Lỗi
- **Audience move**: Nghĩ rằng việc cào API là đơn giản → Nhận thức được độ phức tạp của việc kiểm soát rate limit, phân trang an toàn và lưu vết trước khi ACK.
- **Relationships**: Chu trình an toàn: Gọi API OpenAQ v3 → Lưu file raw JSON atomic → Gửi Kafka → Nhận ACK → Tăng SQLite Checkpoint.
- **Composition**: Sơ đồ vòng lặp thu thập an toàn ở nửa trái, nửa phải trình bày bảng so sánh cơ chế phục hồi lỗi (Crash recovery, Replay, Late arrival).
- **Title**: Ingestion Bền vững: Phân trang, Bổ sung Lịch sử & Phục hồi
- **Core message**: Nguyên tắc ghi đĩa trước khi ACK đảm bảo không bao giờ mất dữ liệu ngay cả khi container gặp sự cố giữa chừng.
- **Content**:
  - Thu thập liên tục & Backfill: Polling chu kỳ 300s, overlap 24h, backfill 180 ngày chia lô an toàn không nghẽn API.
  - Rate limiting: Xử lý triệt để mã lỗi HTTP 429 và header Retry-After với SQLite state limiter bền vững.
  - Lưu vết bất biến: Mỗi trang API được lưu thành file JSON bất biến có mã hash kiểm tra; nếu phát hiện lặp trang sẽ dừng tiến checkpoint.
  - Phục hồi sau khởi động lại: Kiểm nghiệm đối soát 202.041 bản ghi không thay đổi và 0 bản ghi trùng lặp trong tầng Silver sau restart.

### Part 4: Học máy, Trực quan hóa & Tối ưu hóa

#### Slide 06 - Dự báo PM2.5 bằng Spark MLlib & Đánh giá Causal
- **Audience move**: Lo ngại việc áp dụng ML hời hợt hoặc rò rỉ dữ liệu tương lai → Thấy rõ thiết kế chuỗi thời gian chặt chẽ và so sánh công bằng với Persistence.
- **Relationships**: Chuỗi thời gian chuẩn hóa kết hợp các độ trễ nhân quả (lag 1, 2, 3, 24h) và giờ trong ngày để huấn luyện Random Forest Regression riêng cho từng trạm.
- **Composition**: Bảng đối sánh cấu hình mô hình và bảng kết quả đánh giá thực tế (MAE/RMSE) so với Persistence Baseline.
- **Title**: Dự báo PM2.5 Bằng Spark MLlib & Đánh giá Khách quan
- **Core message**: Tách tập thời gian nghiêm ngặt 70/15/15 và chỉ đánh giá trên cùng tập mẫu có đầy đủ features, loại trừ hoàn toàn rò rỉ dữ liệu tương lai.
- **Content**:
  - Thuật toán: Random Forest Regressor (30 trees, maxDepth 8 chọn qua validation), huấn luyện riêng biệt cho ĐHBK và CV Nhân Chính.
  - Đặc trưng nhân quả: PM2.5 hiện tại, lag 1h, 2h, 3h, 24h và `hour_of_day`. Inner join theo timestamp thật để loại bỏ các điểm khuyết dữ liệu.
  - Chống rò rỉ dữ liệu: Phân chia Train/Val/Test theo thứ tự thời gian; loại bỏ nhãn vượt biên (boundary purge); operational forecast chỉ dùng dữ liệu đã sẵn có tại thời điểm phát hành.
  - Kết quả kiểm chứng: ĐHBK đạt MAE 11.39 (RF) vs 11.75 (Persistence); Nhân Chính đạt MAE 6.78 (RF) vs 5.73 (Persistence). Báo cáo trung thực kết quả thực tế không tạo số liệu giả.

#### Slide 07 - Trực quan hóa Superset & Tối ưu hóa Apache Iceberg
- **Audience move**: Chưa thấy kết quả trực quan và hiệu năng lưu trữ → Chứng kiến dashboard hoàn chỉnh và các bài đo lường Iceberg thực tế.
- **Relationships**: Dữ liệu từ Iceberg qua Trino được thể hiện thành 8 biểu đồ trực quan trên Superset; song song đó là bài benchmark nén file và time travel.
- **Composition**: 2 cột lớn: Cột trái mô tả 8 biểu đồ trực quan hóa; Cột phải hiển thị kết quả đo lường benchmark Iceberg Compaction và Time Travel.
- **Title**: Trực quan hóa BI Superset & Đo lường Hiệu năng Iceberg
- **Core message**: Khai phóng sức mạnh của Trino trên Iceberg metadata và chứng minh hiệu quả giảm số lượng file nhỏ thông qua Iceberg Compaction.
- **Content**:
  - Dashboard Superset 8 biểu đồ: Diễn biến nồng độ PM2.5/PM10, bản đồ vị trí 2 trạm, tỷ lệ dữ liệu khả dụng, độ tươi theo thời gian thực và biểu đồ đối sánh Forecast vs Actual.
  - Đo lường Iceberg Compaction: Gom 28 files nhỏ thành 7 files lớn trên 202.537 bản ghi thực tế; dung lượng giảm từ 10.5 MB xuống 9.3 MB.
  - Truy vấn Time Travel: Truy vấn chính xác trạng thái snapshot lịch sử bằng cả Apache Spark và Trino SQL.
  - Tối ưu truy vấn: File pruning giảm số lượng file cần quét trong tháng cao điểm từ 4 files xuống còn 1 file duy nhất.

### Part 5: Tổng kết và Hướng phát triển

#### Slide 08 - Kết luận Đồ án & Đóng góp Kỹ thuật
- **Audience move**: Cần một cái nhìn đúc kết toàn diện → Nắm vững các đóng góp kỹ thuật đạt được, tính sẵn sàng và bài học rút ra từ đồ án.
- **Relationships**: Tổng kết 4 đóng góp kỹ thuật then chốt, 3 bài học kinh nghiệm và các hướng mở rộng tiềm năng trong tương lai.
- **Composition**: Bố cục 3 card đúc kết thành tựu, thanh nhấn màu đỏ Bách Khoa cho thông điệp cốt lõi và mã QR / đường dẫn tới mã nguồn dự án.
- **Title**: Tổng kết Đồ án & Đóng góp Kỹ thuật
- **Core message**: Dự án chứng minh khả năng xây dựng và vận hành một hệ thống Streaming Lakehouse hoàn chỉnh, chuẩn mực kỹ thuật và trung thực về khoa học dữ liệu.
- **Content**:
  - Đóng góp cốt lõi: Triển khai trọn vẹn kiến trúc Lakehouse thời gian thực kết hợp Batch và ML trên nền Docker local ngân sách thấp (~8 GiB RAM).
  - Độ tin cậy cao: Đạt 100% các bài kiểm thử tự động (25 unit tests + 14 Spark integration tests), đối soát số liệu 180 ngày hoàn hảo.
  - Tính thực tiễn: Toàn bộ code được đóng gói theo dạng chuẩn mực kèm bộ 7 bài lab học tập và CLI vận hành thống nhất `air_quality.cli`.
  - Hướng mở rộng: Mở rộng thêm các trạm quan trắc quốc gia, tích hợp thêm các chỉ số khí quyển ($NO_2, SO_2, CO$) và triển khai mô hình học sâu (LSTM/Transformer).

## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under `notes/`
- **Content**: Lời dẫn thuyết trình chi tiết từ 30 đến 60 giây cho từng slide, bám sát các đoạn code thực tế và bằng chứng kiểm nghiệm trong tài liệu presentation-guide.md.
- **Total duration**: 15 phút
- **Notes style**: formal
- **Presentation purpose**: Báo cáo kết quả thiết kế và triển khai thực tế hệ thống Streaming Lakehouse chất lượng không khí.
