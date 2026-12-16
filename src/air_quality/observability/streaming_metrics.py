"""Persist completed trigger metrics separately from the ingestion transaction."""
import json
import logging
from typing import Any

SCHEMA = """query_id string,run_id string,query_name string,namespace string,batch_id long,
observed_at string,input_rows long,input_rows_per_second double,processed_rows_per_second double,
batch_duration_ms long,watermark string,state_rows_total long,state_rows_updated long,
state_memory_bytes long,rows_dropped_by_watermark long,kafka_backlog long"""


def metric(p: dict, namespace: str) -> tuple:
    """Only report Kafka backlog if both partition maps cover the same offsets."""
    states = p.get('stateOperators', [])
    backlog = None
    for source in p.get('sources', []):
        if 'kafka' not in source.get('description', '').lower():
            continue
        def offsets(key: str) -> dict:
            data = source.get(key) or {}
            if isinstance(data, str):
                data = json.loads(data)
            return {(t, k): v for t, parts in data.items() for k, v in parts.items()}
        latest, end = offsets('latestOffset'), offsets('endOffset')
        if latest and latest.keys() == end.keys() and all(latest[k] >= end[k] for k in end):
            backlog = sum(latest[k] - end[k] for k in end)
    return (p['id'], p['runId'], p['name'], namespace, p['batchId'], p['timestamp'], p['numInputRows'],
            float(p['inputRowsPerSecond']), float(p['processedRowsPerSecond']),
            p.get('durationMs', {}).get('triggerExecution'), p.get('eventTime', {}).get('watermark'),
            *(sum(s.get(field, 0) for s in states) for field in
              ('numRowsTotal', 'numRowsUpdated', 'memoryUsedBytes', 'numRowsDroppedByWatermark')), backlog)


def flush(spark: Any, namespace: str, queries: list, seen: dict) -> None:
    """Poll bounded progress histories. Retry failed monitoring writes on the next poll."""
    from pyspark.errors import PySparkException
    from py4j.protocol import Py4JJavaError
    from air_quality.processing.tables import ensure_table, namespace_name
    table = f'lake.{namespace_name(namespace)}.ops_metrics'
    pending = {}
    try:
        for query in queries:
            for p in query.recentProgress:
                if 'addBatch' not in p.get('durationMs', {}) or p['batchId'] <= seen.get(p['id'], -1):
                    continue
                pending[p['id'], p['batchId']] = metric(p, namespace)
        if not pending:
            return
        spark.sql(f'CREATE NAMESPACE IF NOT EXISTS lake.{namespace}')
        df = spark.createDataFrame(list(pending.values()), SCHEMA)
        ensure_table(df, table)
        df.createOrReplaceTempView('pending_progress')
        spark.sql(f"""MERGE INTO {table} t USING pending_progress s
            ON t.query_id=s.query_id AND t.batch_id=s.batch_id WHEN NOT MATCHED THEN INSERT *""")
        for qid, bid in pending:
            seen[qid] = max(seen.get(qid, -1), bid)
    except (PySparkException, Py4JJavaError, ValueError, KeyError, TypeError) as error:
        logging.warning('Metrics not persisted (%s)', type(error).__name__)
