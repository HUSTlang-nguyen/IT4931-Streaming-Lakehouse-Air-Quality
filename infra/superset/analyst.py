"""Grant a dedicated project viewer access to named datasets after provisioning."""
import os
import sys

from superset.app import create_app
from superset.extensions import db

app = create_app()
with app.app_context():
    from superset.connectors.sqla.models import SqlaTable
    manager = app.appbuilder.sm
    role = manager.find_role('AirQualityViewer') or manager.add_role('AirQualityViewer')
    for identifier in sys.argv[1:]:
        dataset = db.session.get(SqlaTable, int(identifier))
        if dataset.database.database_name != 'Air Quality Lakehouse':
            raise ValueError('Unexpected database')
        permission = manager.find_permission_view_menu('datasource_access', dataset.perm)
        if not permission:
            raise RuntimeError('Dataset permission unavailable')
        manager.add_permission_role(role, permission)
    if not manager.find_user(username='aq_viewer'):
        if not manager.add_user('aq_viewer', 'AQ', 'Viewer', 'viewer@localhost.invalid',
                                [manager.find_role('Gamma'), role], os.environ['AQ_VIEWER_PASSWORD']):
            raise RuntimeError('Viewer creation failed')
