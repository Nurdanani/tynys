"""Regression tests for provenance, historic quality, native TreeSHAP and chart data."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import live


def test_quality_and_graph_and_explanation_are_grounded():
    with TestClient(app) as client:
        quality = client.get('/model/quality')
        assert quality.status_code == 200
        q = quality.json()
        assert q['evaluation'] == 'held-out historical split'
        assert q['mae_improvement_vs_persistence_percent'] == pytest.approx(23.0, abs=0.2)
        sid = client.get('/forecast').json()['stations'][0]['sensor_id']
        history = client.get('/history', params={'sensor_id': sid})
        assert history.status_code == 200, history.text
        h = history.json()
        assert h['source'] == 'Historical CSV' and h['mode'] == 'replay'
        assert len(h['observed']) >= 10
        assert all(row['time_utc'] <= h['observed'][-1]['time_utc'] for row in h['observed'])
        assert h['forecast']['time_utc'] > h['observed'][-1]['time_utc']
        ex = client.get('/forecast/explain', params={'sensor_id': sid})
        assert ex.status_code == 200, ex.text
        x = ex.json()
        assert 'TreeSHAP' in x['method']
        assert x['contributions'] and len(x['contributions']) <= 7
        assert x['raw_prediction'] == pytest.approx(h['forecast']['pm25'], abs=0.2)
        assert client.get('/history', params={'sensor_id': -1}).status_code == 404
        assert client.get('/history', params={'sensor_id': sid, 'hours': 100}).status_code == 422
        assert client.get('/forecast/explain', params={'sensor_id': -1}).status_code == 404
        html = client.get('/app').text
        assert 'tile.openstreetmap.org' in html and 'cartocdn.com' not in html
        assert '/forecast/explain' in html and '/history?' in html
        health = client.get('/health').json()
        assert health['data_mode'] == 'replay' and health['data_source'] == 'Historical CSV'


def test_live_stale_guard_keeps_old_snapshot_and_rejects_outdated_data(monkeypatch):
    monkeypatch.setattr(live, '_load_key', lambda: 'fakekey')
    now = pd.Timestamp('2026-12-24T00:00:00Z')
    p = live.LiveProvider(now_fn=lambda: now, sleep=lambda s: None)
    p._dynamic = False  # This test exercises stale values, not the discovery API.
    # Inject fake three monitoring stations; no network connections.
    p._stations = pd.DataFrame([{'sensor_id':i,'name':str(i),'lat':43.2,'lon':76.9} for i in (1,2,3)])
    def stale(sensor, a, b):
        return [{'sensor_id':sensor, 'datetime_utc':(now-pd.Timedelta(days=5)).isoformat(), 'pm25':12.0}]
    monkeypatch.setattr(p, '_fetch_sensor', stale)
    monkeypatch.setattr(p, '_fetch_weather', lambda: pd.DataFrame())
    with pytest.raises(RuntimeError, match='sufficiently recent'):
        p.refresh()
    assert p._loaded_at is None and p._pm.empty



def test_live_prediction_is_verified_only_when_observed_hour_arrives(tmp_path, monkeypatch):
    from app import monitor
    from types import SimpleNamespace
    monkeypatch.setattr(monitor, 'DB', tmp_path/'live.sqlite')
    future=pd.Timestamp.now(tz='UTC').floor('h') + pd.Timedelta(hours=24)
    origin=future-pd.Timedelta(hours=24)
    monitor.log_forecasts(origin,future,[SimpleNamespace(sensor_id=123,pm25_forecast=24.0)])
    assert monitor.quality()['status']=='pending'
    # Even a forged future record must not count before the forecast target has arrived.
    fresh=pd.DataFrame([{'sensor_id':123,'datetime_utc':future,'pm25':31.0}])
    assert monitor.verify_observed(fresh)==0
    old_origin=pd.Timestamp.now(tz='UTC').floor('h')-pd.Timedelta(hours=26)
    past_target=old_origin+pd.Timedelta(hours=24)
    monitor.log_forecasts(old_origin,past_target,[SimpleNamespace(sensor_id=123,pm25_forecast=24.0)])
    old=pd.DataFrame([{'sensor_id':123,'datetime_utc':past_target,'pm25':31.0}])
    assert monitor.verify_observed(old)==1
    q=monitor.quality()
    assert q['status']=='verified' and q['evaluated']==1 and q['MAE']==7.0
