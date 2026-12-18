"""Isolate bounded serving state from unrestricted historical corrections."""
from pathlib import Path
from uuid import uuid4

from pyspark.sql import DataFrame, functions as F
from pyspark.sql.streaming import StreamingQuery

from air_quality.processing.transforms import normalize, parse_kafka
from air_quality.serving.redis_sink import publish

DIMENSIONS = ['location_id', 'sensor_id', 'parameter_name', 'series_kind', 'unit']


def deduplicate(frame: DataFrame) -> DataFrame:
    """Reject malformed timestamps before updating the global watermark."""
    # Validate the event time before advancing the watermark. A future timestamp
    # could otherwise push valid readings out of the serving window.
    return (frame.filter("series_kind = 'hours' AND ingested_at IS NOT NULL AND event_id IS NOT NULL "
                         "AND period_end <= current_timestamp() AND NOT arrays_overlap(quality_flags, "
                         "array('invalid_period','metadata_mismatch','unexpected_unit'))")
            .withWatermark('period_end', '3 hours').dropDuplicatesWithinWatermark(['event_id']))


def windows(frame: DataFrame) -> DataFrame:
    """Keep only six latest revisions, including tombstones for invalid observations."""
    # UTC hour modulo six is unique within a six-hour half-open window.
    slot = F.hour('period_end') % 6
    # A newer invalid revision still replaces the previous valid reading. Keep its
    # null until after choosing the latest revision in each hourly slot.
    revision = F.struct('ingested_at', 'event_id',
                        F.when(F.size('quality_flags') == 0, F.col('value')).alias('reading'))
    grouped = (frame.withWatermark('period_end', '3 hours')
               .groupBy(*DIMENSIONS, F.window('period_end', '6 hours', '1 hour'))
               .agg(*[F.max(F.when(slot == i, revision)).alias(f'h{i}') for i in range(6)]))
    values = F.filter(F.array(*[F.col(f'h{i}.reading') for i in range(6)]), lambda x: x.isNotNull())
    grouped = grouped.withColumn('v', values).withColumn('valid_hours', F.size('v'))
    grouped = grouped.withColumn('avg_value', F.expr(
        'aggregate(v, cast(0 as double), (s,x) -> s+x) / nullif(valid_hours,0)'))
    return grouped.select(*DIMENSIONS, 'window.start', 'window.end', 'valid_hours',
                          F.lit(6).alias('expected_hours'), (F.col('valid_hours') * 100 / 6).alias('coverage_percent'),
                          'avg_value', F.array_min('v').alias('min_value'), F.array_max('v').alias('max_value'),
                          F.expr('sqrt(aggregate(v, cast(0 as double), (s,x) -> s+pow(x-avg_value,2)) '
                                 '/ nullif(valid_hours,0))').alias('stddev_value')
                          ).withColumnRenamed('start', 'window_start').withColumnRenamed('end', 'window_end')


def start_serving(stream: DataFrame, namespace: str, root: Path, continuous: bool, interval: str = '30 seconds') -> list[StreamingQuery]:
    """Use Spark file sink commit log to separate stateful operators on one local JVM."""
    root = root.resolve()
    stage = root / 'events'
    stage.mkdir(parents=True, exist_ok=True)
    marker = root / 'generation'
    if not marker.exists():
        marker.write_text(uuid4().hex)
    generation = marker.read_text()
    modes = ('live', 'backfill') if namespace == 'live' else ('replay',)
    events = deduplicate(normalize(parse_kafka(stream, modes)[0]))
    trigger = {'processingTime': interval} if continuous else {'availableNow': True}
    first = (events.writeStream.format('parquet').outputMode('append').queryName('dedup_' + namespace)
             .option('checkpointLocation', str(root / 'dedup')).trigger(**trigger).start(str(stage)))
    if not continuous:
        first.awaitTermination()
    # The committed Parquet stage lets the window query track its own input and
    # state while Q1 handles deduplication. Each query has its own checkpoint.
    source = stream.sparkSession.readStream.schema(events.schema).parquet(str(stage))
    second = (windows(source).writeStream.outputMode('update').queryName('windows_' + namespace)
              .option('checkpointLocation', str(root / 'windows')).trigger(**trigger)
              .foreachBatch(lambda df, bid: publish(df, bid, namespace, generation)).start())
    return [first, second]
