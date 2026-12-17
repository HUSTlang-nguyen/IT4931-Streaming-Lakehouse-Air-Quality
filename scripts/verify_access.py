"""Verify S3 and Trino permissions using only a unique disposable probe key."""
from pathlib import Path
import json
import os
from uuid import uuid4


def verify_s3() -> None:
    import boto3
    from botocore.exceptions import ClientError
    client = boto3.client('s3', endpoint_url='http://minio:9000', region_name='us-east-1',
                          aws_access_key_id=os.environ['TRINO_S3_USER'],
                          aws_secret_access_key=os.environ['TRINO_S3_PASSWORD'])
    key = client.list_objects_v2(Bucket='warehouse', MaxKeys=1)['Contents'][0]['Key']
    client.head_object(Bucket='warehouse', Key=key)
    try:
        client.put_object(Bucket='warehouse', Key='access-test/' + uuid4().hex, Body=b'probe')
    except ClientError as error:
        if error.response['Error']['Code'] != 'AccessDenied':
            raise
    else:
        raise RuntimeError('Unexpected S3 write permission')
    print('S3 list/head allowed, write denied')


def verify_trino() -> None:
    from air_quality.operations import query_trino
    namespace = os.environ['AQ_REHEARSAL']
    import re
    if not re.fullmatch('replay_[a-z0-9_]+', namespace):
        raise ValueError('Expected a replay namespace')
    results = {}
    for user in ['analyst', 'airquality']:
        rows = query_trino(f'SELECT count(*) FROM iceberg.{namespace}.hourly', user=user)['data']
        results[user] = rows[0][0]
        for sql in [f'SELECT * FROM iceberg.{namespace}.bronze LIMIT 1',
                    f'EXPLAIN INSERT INTO iceberg.{namespace}.hourly SELECT * FROM iceberg.{namespace}.hourly WHERE false']:
            try:
                query_trino(sql, user=user)
            except RuntimeError as error:
                if 'access denied' not in str(error).lower():
                    raise
            else:
                raise RuntimeError('Unexpected permission')
    print(json.dumps({'hourly': results, 'bronze': 'denied', 'insert_plan': 'denied'}))


if __name__ == '__main__':
    if os.getenv('TRINO_S3_PASSWORD') and not os.getenv('AQ_REHEARSAL'):
        verify_s3()
    else:
        verify_trino()
