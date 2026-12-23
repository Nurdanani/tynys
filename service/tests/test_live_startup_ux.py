"""Regression: slow OpenAQ initialization must not blank or block the UI."""
import threading
import time
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

import app.main as main


class SlowLiveProvider:
    mode = 'live'
    version = 0
    fallback_reason = None
    last_error = None
    _loaded_at = None
    _pm = pd.DataFrame(columns=['sensor_id', 'datetime_utc', 'pm25'])

    def __init__(self):
        self.started = threading.Event()
        self.release = threading.Event()

    def ensure_fresh(self):
        self.started.set()
        self.release.wait(5)

    def status(self):
        return {'loaded_at_utc': None, 'failed_sensors': [],
                'reporting_stations': 0, 'configured_stations': 45,
                'last_error': self.last_error}


def test_live_initial_sync_non_blocking(monkeypatch):
    slow = SlowLiveProvider()
    monkeypatch.setattr(main, 'get_provider', lambda mode: slow)
    try:
        with TestClient(main.app) as c:
            assert slow.started.wait(2)
            a = time.monotonic()
            response = c.get('/health')
            elapsed = time.monotonic() - a
            assert elapsed < 1.5, elapsed
            health = response.json()
            assert health['status'] == 'ok'
            assert health['fallback'] == 'syncing'
            assert health['data_mode'] == 'replay'
            assert health['data_source'] == 'Historical CSV'
            assert health['newest_forecast_time_utc'] is not None
            assert c.get('/i18n/ru').json()['ui.step_about'] == 'О вас'
            assert c.post('/risk/map',json={'age':30}).status_code == 200
            assert c.get('/forecast').status_code == 200
            html = c.get('/').text
            assert 'Беременность</button>' in html
            assert 'Показать мой риск</button>' in html
            assert 'tile.openstreetmap.org' in html
            assert health['data_age_hours'] is not None
            slow.release.set()
    finally:
        slow.release.set()
