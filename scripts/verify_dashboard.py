"""Grant the project viewer selected datasets and check read-only dashboard access."""
import json
import os
import subprocess
import argparse
import sys
from pathlib import Path
from dotenv import dotenv_values

from air_quality.dashboard import SupersetClient
from air_quality.operations import compose_args, ROOT


def main() -> None:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Cấp quyền viewer và kiểm API dashboard đã tạo')
    parser.add_argument('--state', type=Path, default=ROOT / 'artifacts/local/dashboard-provision.json',
                        help='Intelligence: artifacts/local/intelligence/<namespace>.json')
    args = parser.parse_args()
    env_file = ROOT / '.env'
    config = dotenv_values(env_file)
    dashboard = json.loads(args.state.read_text(encoding='utf-8'))
    ids = [str(int(i)) for i in dashboard['dataset_ids'].values()]
    password = config['AQ_VIEWER_PASSWORD']
    cmd = compose_args(env_file, 'exec', '-T', '-e', 'AQ_VIEWER_PASSWORD', 'superset', 'python', '-', *ids)
    subprocess.run(cmd, env={**os.environ, 'AQ_VIEWER_PASSWORD': password}, check=True,
                   input=(ROOT / 'infra/superset/analyst.py').read_text(), text=True)
    os.environ.update(SUPERSET_ADMIN_USERNAME='aq_viewer', SUPERSET_ADMIN_PASSWORD=password)
    client = SupersetClient(env_file)
    try:
        chart_status = {}
        for identifier in dashboard['chart_ids']:
            response = client.http.get(f'/api/v1/chart/{int(identifier)}')
            response.raise_for_status()
            chart_status[identifier] = response.status_code
        response = client.http.get(f"/api/v1/dashboard/{int(dashboard['dashboard_id'])}")
        response.raise_for_status()
        # Empty payload cannot create a database, even in the event of a permissions regression.
        denied = client.http.post('/api/v1/database/', json={})
        if denied.status_code not in (401, 403):
            raise RuntimeError(f'Viewer database permission check: {denied.status_code}')
        print(json.dumps(dict(chart_status=chart_status, dashboard=response.status_code,
                              create_database=denied.status_code)))
    finally:
        client.close()


if __name__ == '__main__':
    main()
