"""
Failed logins throttling through waitress, the HTTP server of the pack daemons. It removes the proxy
headers that it is not told to trust before Flask sees them, which the Flask test client of
test_webui_login_protection.py does not show. Each daemon is started by its own main(), and gets the
requests that Apache would send it.
"""

import http.client
import logging
import sys
import threading

import pytest
import yaml
from waitress import create_server

from conftest import basic, load_pack

DAEMONS = {
    'bluebanquise_federator': 'bluebanquise-federator',
    'bluebanquise_operation': 'bluebanquise-operation-api',
    'bluebanquise_slurm': 'bluebanquise-slurm-api',
    'bluebanquise_supervision': 'bluebanquise-supervision-api',
}


@pytest.fixture(params=sorted(DAEMONS))
def port(request, tmp_path, webui_users, monkeypatch):
    """The port of a running daemon. An address may fail 3 logins."""
    pack = load_pack(request.param, DAEMONS[request.param])
    webui_users(pack.webui_auth, {'adm': 'admin'}, login={'max_failures': 3, 'failure_window': 60})
    hosts_file = tmp_path / 'hosts.yml'
    hosts_file.write_text(yaml.safe_dump({'hosts': {}}))
    settings_file = tmp_path / 'settings.yml'
    settings_file.write_text(yaml.safe_dump({
        'api_bind': '127.0.0.1', 'api_port': 0, 'api_user': 'nobody', 'user': 'nobody', 'url_prefix': '/webui/test',
        'hosts_file': str(hosts_file), 'webui_path': str(tmp_path), 'webui_packs': [], 'log_level': 'INFO'}))
    if hasattr(pack, 'common'):
        monkeypatch.setattr(pack.common, 'drop_privileges', lambda user: None)
    monkeypatch.setattr(sys, 'argv', [DAEMONS[request.param], '--settings', str(settings_file)])
    # As serve(), without blocking: same arguments, same server
    servers = []
    monkeypatch.setattr(pack, 'serve', lambda app, **options: servers.append(create_server(app, **options)))
    log_level = logging.getLogger().level
    pack.main()
    logging.getLogger().setLevel(log_level)
    server = servers[0]
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    yield server.effective_port
    server.trigger.pull_trigger(server.close)
    thread.join(5)
    server.task_dispatcher.shutdown()


def status(port, password, forwarded):
    """Status of a login, as Apache forwards it: its own address, the client in X-Forwarded-For."""
    connection = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    try:
        connection.request('GET', '/webui/test/api/unknown', headers=dict(
            basic('adm', password), **{'X-Forwarded-For': forwarded}))
        return connection.getresponse().status
    finally:
        connection.close()


@pytest.mark.parametrize('client, other', [('192.0.2.10', '192.0.2.20'), ('2001:db8::10', '2001:db8::20')])
def test_only_the_failing_client_is_throttled(port, client, other):
    assert [status(port, 'wrong', client) for _ in range(3)] == [401, 401, 401]
    assert status(port, 'adm-pw', client) == 429
    assert status(port, 'adm-pw', other) == 404


def test_spoofed_entry_does_not_escape(port):
    for number in range(3):
        assert status(port, 'wrong', '203.0.113.{}, 192.0.2.10'.format(number)) == 401
    assert status(port, 'adm-pw', '203.0.113.99, 192.0.2.10') == 429
    assert status(port, 'adm-pw', '192.0.2.10, 192.0.2.20') == 404
