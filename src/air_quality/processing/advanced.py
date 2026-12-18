"""Station comparison, explicit join strategies and bounded hourly gap analysis."""
from datetime import datetime, timedelta

import pandas as pd
from pyspark.sql import DataFrame, functions as F

from air_quality.config.settings import KNOWN_SENSORS, LEGACY_SENSORS, SENSORS


def comparison(hourly: DataFrame) -> tuple[DataFrame, DataFrame]:
    """One sensor per station and pollutant in the verified Gold registry."""
    # Phân tích snapshot/replay cũ vẫn giữ cột ĐHBK sau khi thay trạm thu.
    names = sorted({s.station_name for s in KNOWN_SENSORS})
    wide = (hourly.groupBy('period_end', 'parameter_name').pivot('station_name', names)
            .agg(F.max('value')))
    return wide, wide.unpivot(['period_end', 'parameter_name'], names, 'station_name', 'value')


def join_studies(hourly: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Enrich observations from a small dimension and match adjacent clock hours."""
    registry = hourly.sparkSession.createDataFrame([(s.sensor_id, s.station_name) for s in KNOWN_SENSORS],
                                                    'sensor_id int, registered_station string')
    enriched = hourly.join(F.broadcast(registry), 'sensor_id')
    previous = hourly.select('sensor_id', (F.col('period_end') + F.expr('INTERVAL 1 HOUR')).alias('period_end'),
                             F.col('value').alias('previous_value'))
    return enriched, hourly.hint('merge').join(previous.hint('merge'), ['sensor_id', 'period_end'])


def gap_summary(group: pd.DataFrame) -> pd.DataFrame:
    """Choose the earliest longest gap when tied. The input includes every expected hour."""
    group = group.sort_values('period_end')
    missing = ~group['present']
    lengths = missing.groupby((~missing).cumsum()).cumsum()
    size = int(lengths.max())
    end = group.loc[lengths.idxmax(), 'period_end'] if size else None
    start = end - timedelta(hours=size - 1) if size else None
    return pd.DataFrame([(group.sensor_id.iloc[0], len(group), int(missing.sum()), size, start, end)],
                        columns=['sensor_id', 'expected_hours', 'missing_hours', 'longest_missing_hours',
                                 'gap_start', 'gap_end'])


def missing_streaks(hourly: DataFrame, start: datetime, end: datetime) -> DataFrame:
    """Both UTC endpoints inclusive. Bound each Pandas group to at most one leap year."""
    if start > end or end - start >= timedelta(days=366) or any(
            t.minute or t.second or t.microsecond for t in (start, end)):
        raise ValueError('Expected an aligned UTC interval of at most 8784 hours')
    registry = hourly.sparkSession.createDataFrame([(s.sensor_id,) for s in SENSORS], 'sensor_id int')
    legacy = hourly.sparkSession.createDataFrame([(s.sensor_id,) for s in LEGACY_SENSORS], 'sensor_id int')
    registry = registry.unionByName(legacy.join(hourly.select('sensor_id').distinct(), 'sensor_id', 'left_semi'))
    grid = registry.withColumn('period_end', F.explode(F.sequence(F.lit(start), F.lit(end), F.expr('INTERVAL 1 HOUR'))))
    present = hourly.filter('has_data AND value IS NOT NULL').select('sensor_id', 'period_end').distinct()
    frame = grid.join(present.withColumn('present', F.lit(True)), ['sensor_id', 'period_end'], 'left')
    return frame.fillna({'present': False}).groupBy('sensor_id').applyInPandas(
        gap_summary, 'sensor_id int, expected_hours long, missing_hours long, longest_missing_hours long, '
                     'gap_start timestamp, gap_end timestamp')


def coverage_labels(hourly: DataFrame) -> DataFrame:
    """Use grouped aggregate Pandas UDF on bounded daily groups for longest internal gaps."""
    @F.pandas_udf('long')
    def longest_gap(times: pd.Series, present: pd.Series) -> int:
        # Only internal, observed boundaries count here. Use missing_streaks for full coverage.
        ordered = times[present].sort_values().drop_duplicates()
        jumps = ordered.diff().dropna().dt.total_seconds() / 3600
        return max(0, int(jumps.max()) - 1) if len(jumps) else 0

    return (hourly.groupBy('sensor_id', F.to_date('period_end').alias('utc_day'))
            .agg(longest_gap('period_end', 'has_data').alias('internal_gap_hours')))
