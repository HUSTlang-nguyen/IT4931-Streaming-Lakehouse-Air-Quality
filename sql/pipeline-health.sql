SELECT observed_at, query_name, batch_id, input_rows, input_rows_per_second,
       processed_rows_per_second, batch_duration_ms, watermark, state_rows_total,
       state_memory_bytes, rows_dropped_by_watermark, kafka_backlog
FROM iceberg.live.ops_metrics
ORDER BY observed_at DESC
LIMIT 50
