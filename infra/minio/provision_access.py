"""Provision a dedicated read-only S3 identity inside a one-off project container."""
import os
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote


def provision() -> None:
    """Never reset a user's password. Credentials and mc output stay out of logs."""
    with TemporaryDirectory() as temp:
        user, password = os.environ['TRINO_S3_USER'], os.environ['TRINO_S3_PASSWORD']
        def alias(name: str, secret: str) -> str:
            return f'http://{quote(name, safe="")}:{quote(secret, safe="")}@minio:9000'
        env = {'PATH': os.environ['PATH'], 'HOME': temp,
               'MC_HOST_store': alias(os.environ['MINIO_ROOT_USER'], os.environ['MINIO_ROOT_PASSWORD']),
               'MC_HOST_reader': alias(user, password)}

        def run(*args: str) -> bool:
            return subprocess.run(['mc', '--config-dir', temp, *args], env=env, timeout=30,
                                  capture_output=True).returncode == 0

        if not run('admin', 'info', 'store'):
            raise RuntimeError('MinIO admin unavailable')
        if not run('admin', 'user', 'info', 'store', user):
            if not run('admin', 'user', 'add', 'store', user, password):
                raise RuntimeError('Could not create the project reader')
        if not run('admin', 'policy', 'create', 'store', 'aq-reader-v1', '/policy.json'):
            raise RuntimeError('Could not create project policy')
        if not run('admin', 'policy', 'attach', 'store', 'aq-reader-v1', '--user', user):
            if not run('ls', 'reader/warehouse'):
                raise RuntimeError('Reader policy attachment failed')
        print('MinIO reader provisioned')


if __name__ == '__main__':
    provision()
