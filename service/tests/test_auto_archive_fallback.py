"""Automatic fallback: use archived prediction while live is absent, then recover."""
import asyncio
from types import SimpleNamespace

import pandas as pd
from fastapi.testclient import TestClient

import app.main as main
from app.providers import ReplayProvider


class ControllableLive:
    mode = 'live'
    version = 1
    fallback_reason = None
    last_error = None

    def __init__(self):
        self.broken = True
        self._pm = pd.DataFrame(columns=['sensor_id', 'datetime_utc', 'pm25'])
        self._loaded_at = None

    def ensure_fresh(self):
        if self.broken:
            raise RuntimeError('simulated OpenAQ timeout')
        self.last_error = None
        self._loaded_at = pd.Timestamp.now(tz='UTC')

    def status(self):
        return {'last_error': self.last_error, 'loaded_at_utc': None if self._loaded_at is None else self._loaded_at.isoformat()}

    def latest_time(self, refresh=False):
        return pd.Timestamp.now(tz='UTC').floor('h')


def test_open_aq_failure_shows_archived_forecast_not_error(monkeypatch):
    live = ControllableLive()
    monkeypatch.setattr(main, 'get_provider', lambda mode: live)
    with TestClient(main.app) as c:
        # Explicitly exercise the failed request without waiting for background retries.
        ok = asyncio.run(main._sync_live_once(live, main.state['archive_provider']))
        assert ok is False
        h = c.get('/health').json()
        assert h['status'] == 'ok'
        assert h['data_mode'] == 'replay'
        assert h['fallback'] == 'live_unavailable'
        assert h['data_source'] == 'Historical CSV'
        assert 'NOT today' in h['data_note']
        forecast = c.get('/forecast').json()
        assert len(forecast['stations']) > 20
        assert c.post('/risk/map', json={'age':30}).status_code == 200
        html = c.get('/').text
        assert 'Live временно недоступен' in html
        assert 'Архивный прогноз качества воздуха Алматы' in html


def test_open_aq_recovers_and_uses_live_automatically(monkeypatch):
    live = ControllableLive()
    monkeypatch.setattr(main, 'get_provider', lambda mode: live)
    monkeypatch.setattr(main, '_validate_live_forecast', lambda provider, model: None)
    from app import monitor
    monkeypatch.setattr(monitor, 'verify_observed', lambda _pm: 0)
    with TestClient(main.app) as c:
        ok = asyncio.run(main._sync_live_once(live, main.state['archive_provider']))
        assert ok is False and c.get('/health').json()['data_mode'] == 'replay'
        live.broken = False
        ok = asyncio.run(main._sync_live_once(live, main.state['archive_provider']))
        assert ok is True
        health = c.get('/health').json()
        assert health['data_mode'] == 'live'
        assert health['status'] == 'ok'
        assert 'fallback' not in health
        live.broken = True
        ok = asyncio.run(main._sync_live_once(live, main.state['archive_provider']))
        assert ok is False
        assert c.get('/health').json()['data_mode'] == 'replay'
