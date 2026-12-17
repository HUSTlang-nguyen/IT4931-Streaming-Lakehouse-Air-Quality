"""Measure isolated Kafka → Spark parsing and normalization. No writes to production tables."""
import argparse
import json
import os
import time
from itertools import islice
from pathlib import Path
from uuid import uuid4

from confluent_kafka.admin import AdminClient, NewTopic

from air_quality.collector.publisher import KafkaPublisher
from air_quality.collector.synthetic import generate
from air_quality.observability.streaming_metrics import metric, SCHEMA


def workload(args: argparse.Namespace) -> dict:
    """Create a unique topic. Report ACK rate separately from the bounded stream drain."""
    broker = os.environ['KAFKA_BOOTSTRAP_SERVERS']
    run = uuid4().hex[:12]
    topic = ('air-quality.replay.synthetic.' if args.rehearsal else 'air-quality.benchmark.') + run
    admin = AdminClient({'bootstrap.servers': broker})
    admin.create_topics([NewTopic(topic, args.partitions, 1, config={'retention.ms': '86400000'})])[topic].result(30)
    publisher = KafkaPublisher(broker, topic)
    rows = generate(args.records, args.sensors, args.seed, args.duplicates, args.late, rehearsal=args.rehearsal)
    start = time.monotonic()
    sent = 0
    while batch := list(islice(rows, min(500, max(1, args.rate // 10)) if args.rate else 500)):
        sent += publisher.publish(batch)
        if args.rate:
            time.sleep(max(0, sent / args.rate - (time.monotonic() - start)))
    report = dict(vars(args), topic=topic, run=run, sent=sent, ack_per_second=sent / (time.monotonic() - start))
    if args.rehearsal:
        return report
    from air_quality.processing.session import spark_session
    from air_quality.processing.transforms import parse_kafka, normalize
    spark = spark_session('benchmark-' + run, args.cores)
    try:
        stream = (spark.readStream.format('kafka').option('kafka.bootstrap.servers', broker)
                  .option('subscribe', topic).option('startingOffsets', 'earliest')
                  .option('maxOffsetsPerTrigger', 5000).load())
        normalized = normalize(parse_kafka(stream, ('benchmark',))[0], virtual_sensors=args.sensors)
        counts = []
        def count_valid(frame, bid):
            counts.append(frame.filter('size(quality_flags)=0').count())
        started = time.monotonic()
        query = (normalized.writeStream.foreachBatch(count_valid).queryName('bench_' + run)
                 .option('checkpointLocation', 'checkpoints/benchmark/' + run).trigger(availableNow=True).start())
        query.awaitTermination()
        elapsed = time.monotonic() - started
        if sum(counts) != sent:
            raise RuntimeError('Benchmark reconciliation failed')
        columns = [field.split()[0] for field in SCHEMA.split(',')]
        report.update(seconds=elapsed, valid=sum(counts), drain_per_second=sent / elapsed,
                      progress=[dict(zip(columns, metric(p, 'benchmark'))) for p in query.recentProgress])
        return report
    finally:
        spark.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name, default in [('records', 1000), ('sensors', 4), ('seed', 42), ('rate', 0)]:
        parser.add_argument('--' + name, type=int, default=default)
    parser.add_argument('--partitions', choices=[1, 2, 4], type=int, default=2)
    parser.add_argument('--cores', choices=[1, 2], type=int, default=2)
    parser.add_argument('--late', type=float, default=0)
    parser.add_argument('--duplicates', type=float, default=0)
    parser.add_argument('--rehearsal', action='store_true')
    args = parser.parse_args()
    if args.rate < 0:
        parser.error('Rate must be nonnegative')
    result = workload(args)
    Path('artifacts/local').mkdir(exist_ok=True, parents=True)
    Path(f"artifacts/local/bench-{result['run']}.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result))
