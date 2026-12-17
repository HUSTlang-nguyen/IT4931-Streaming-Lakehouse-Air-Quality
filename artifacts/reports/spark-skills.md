# Thực nghiệm Spark 3.5.6 và Iceberg 1.9.2

Chạy trong container ARM64, local[2], shuffle partitions 2, AQE bật cho batch. Mã ở `processing/advanced.py`, `forecasting/features.py` và `tests/integration/test_advanced.py`. Dữ liệu dưới đây là fixture, tách khỏi live. Chạy lại bằng lệnh trong docs/demo.md.

## Phân tích theo thời gian

Mẫu 100 giờ với value bằng chỉ số giờ. Tại t=50, khoảng (t−24h,t] lấy 27…50, bỏ giờ 31 bị thiếu. Kiểm tra mean, stddev_pop với Python statistics trên 23 giá trị. Test khác loại giờ 33 nếu nó được thu sau issue. Tính trước khi inner join các lag để mất lag không tự xóa giờ của cửa sổ khác. Các lag 1,2,3,24 dùng đúng timestamp. Giờ VN chỉ dùng cho feature lịch, window xử lý UTC. Phiên bản RF hash danh sách features. Backtest snapshot không phục dựng mọi correction lịch sử.

## So sánh trạm và khoảng thiếu

14 quan sát trên 4 sensor trong sáu giờ. Pivot theo tên trạm, khóa thời gian và chất ô nhiễm cho 11 hàng. Unpivot bỏ ô null khôi phục 14 hàng, exceptAll không sai khác. Dựa vào invariant một sensor/trạm/chất trong registry hiện tại. Không suy rộng cho nhiều sensor cùng chất.

applyInPandas nhận grid từ registry và khoảng kỳ vọng đóng hai đầu. Chuỗi thiếu dài nhất theo thứ tự sensor trong settings là 0, 1, 3, 6 giờ. Sensor cuối không có hàng vẫn được tính. Nếu hòa, lấy khoảng đầu. Giới hạn 8.784 mốc mỗi sensor vì group cần nằm trọn trong RAM. Pandas UDF tổng hợp thứ hai đo khoảng thiếu nội bộ trong ngày UTC giữa hai mốc có dữ liệu, kết quả 0, 1, 3. Nó không phát hiện hoàn toàn mất ngày.

## Join và physical plan

[Execution plan formatted sau action](spark-execution-plans.json) chứa Final Plan của AQE. BroadcastHashJoin xây hash phía registry, trả 14 hàng, tránh shuffle bảng quan sát cho join đó. SortMergeJoin ghép lag một giờ với hint merge, 9 cặp, phải hash partition và sort hai phía. Không lấy thời gian trên 14 hàng để khẳng định join nào nhanh hơn ở quy mô lớn. Nhiều lag nối tiếp trong model có thể tái shuffle, cần đọc plan thực tế trước khi thay chiến lược.

## Cache

Cùng range 50.000 hàng, tính sqrt, nhóm bốn sensor và sum. Đơn vị ms. Lần đầu gồm materialization nếu có persistence. Mỗi phương án unpersist blocking trước lượt kế tiếp.

| Storage level | Lần đầu | Median ba lần sau |
|---|---:|---:|
| None | 260.3 | 181.6 |
| Memory Serialized 1x Replicated | 579.0 | 124.9 |
| Disk Memory Serialized 1x Replicated | 134.1 | 110.0 |
| Disk Serialized 1x Replicated | 125.0 | 96.6 |

Dữ liệu nhỏ, biểu thức rẻ, JIT và thứ tự chạy có thể ảnh hưởng mạnh. Cache hữu ích khi tái dùng lineage đắt, ví dụ feature joins trong nhiều vòng training. Không suy ra mức cache mặc định tốt nhất.

## Bucketing và backup

[Bằng chứng REST, DDL, file và snapshot](iceberg-bucketing.json). 1.000 hàng tổng hợp trong hai tháng. Chỉ partition tháng có 2 file, 7.679 byte. Thêm bucket[4] trên sensor_id có 4 file, 9.975 byte. Chỉ bucket 0 và 3 có dữ liệu. Filter sensor_id=1 trả hàng từ 2 file trong cả hai trường hợp. Đây là số file đóng góp hàng, không phải số byte scan. Không áp dụng partition evolution lên live. DDL hiển thị CLUSTERED BY nên kiểm tra transform qua REST schema/source-id thay vì tìm chuỗi bucket(4 trong SQL.

Logical backup đọc snapshot 2277594544404168007, chép sang bảng backup, restore vào bảng mới cùng namespace thử nghiệm. Kiểm tra dtypes, 1.000 hàng và exceptAll hai chiều bằng 0. Cùng warehouse nên không bảo vệ khỏi mất ổ đĩa hoặc mất catalog.
