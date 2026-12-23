"""Offline regression tests: no real OpenAQ key or network is needed."""
import pandas as pd
import pytest
from app import live
from app.station_catalog import parse_locations
from app.features import WEATHER_COLS

NOW = pd.Timestamp('2026-12-24T00:00:00Z')


def location(loc_id, sid, lat=43.24, lon=76.90, stamp=None, units='µg/m³', mobile=False):
    return {
        'id':loc_id, 'name':f'Almaty station {loc_id}', 'isMobile':mobile,
        'coordinates':{'latitude':lat,'longitude':lon},
        'datetimeLast':{'utc':stamp or (NOW-pd.Timedelta(hours=2)).isoformat()},
        'sensors':[{'id':sid, 'parameter':{'id':2, 'name':'pm25','units':units}},
                   {'id':sid+9999, 'parameter':{'id':1, 'name':'pm10','units':'µg/m³'}}],
    }


def test_parse_selects_all_active_locations_and_ignores_invalid():
    rows = [location(i,i+100,lat=43.22+i*.001) for i in range(130)]
    rows += [location(200,999,lon=80), location(201,1000,mobile=True),
             location(202,1001, units='mg/m³'),
             location(203,1002, stamp='2021-01-01T01:00:00Z'),
             rows[0]]
    stations = parse_locations(rows, now=NOW)
    assert len(stations)==130
    assert stations['sensor_id'].nunique()==130
    assert 1001 not in stations['sensor_id'].values


def test_dynamic_discovery_uses_pagination_and_writes_cache(monkeypatch,tmp_path):
    monkeypatch.setattr(live, '_load_key', lambda:'test-key')
    monkeypatch.setattr(live, 'DATA_DIR', tmp_path)
    # Create fallback without touching the user's archives.
    path = tmp_path/'interim'/'stations_selected.csv'
    path.parent.mkdir(parents=True)
    pd.DataFrame([{'sensor_id':42,'name':'old','lat':43.22,'lon':76.9}]).to_csv(path,index=False)
    p=live.LiveProvider(now_fn=lambda:NOW,sleep=lambda n:None)
    p._dynamic=True
    calls=[]
    rows=[location(i,i+100,lat=43.2+(.001*i)) for i in range(145)]
    def fake_get(url,params=None,headers=None):
        assert params['bbox']=='76.55,43.02,77.35,43.56'
        assert params['parameters_id']==2
        calls.append(params['page'])
        if params['page']==1:
            return {'meta': {'found': 145}, 'results':rows[:1000]}
        raise AssertionError('unneeded page')
    monkeypatch.setattr(p, '_get',fake_get)
    found=p._update_catalog(NOW)
    assert len(found)==145
    assert calls==[1]
    assert (tmp_path/'live'/'stations_live.csv').exists()
    assert len(p._update_catalog(NOW+pd.Timedelta(minutes=1)))==145
    assert calls==[1]  # cached until next periodic discovery
    assert p.status()['catalog_candidates']==145
    assert p.status()['dynamic_discovery'] is True


def test_discovery_failure_keeps_previous_catalog(monkeypatch,tmp_path):
    monkeypatch.setattr(live,'_load_key',lambda:'test-key')
    monkeypatch.setattr(live,'DATA_DIR',tmp_path)
    path=tmp_path/'live'/'stations_live.csv'
    path.parent.mkdir(parents=True)
    pd.DataFrame([{'sensor_id':i,'name':str(i),'lat':43.24,'lon':76.94} for i in (1,2,3)]).to_csv(path,index=False)
    p=live.LiveProvider(now_fn=lambda:NOW,sleep=lambda n:None)
    p._dynamic=True
    def fail(*args,**kwargs): raise TimeoutError('network offline')
    monkeypatch.setattr(p, '_get',fail)
    stations=p._update_catalog(NOW)
    assert len(stations)==3
    assert 'network offline' in p.catalog_error
    assert path.exists()  # old CSV wasn't destroyed


def test_refresh_filters_stale_sensors_and_does_not_block_web(monkeypatch,tmp_path):
    monkeypatch.setattr(live,'_load_key',lambda:'test-key')
    monkeypatch.setattr(live,'DATA_DIR',tmp_path)
    path=tmp_path/'interim'/'stations_selected.csv'
    path.parent.mkdir(parents=True)
    pd.DataFrame([{'sensor_id':i,'name':str(i),'lat':43.24,'lon':76.94} for i in (1,2,3)]).to_csv(path,index=False)
    p=live.LiveProvider(now_fn=lambda:NOW,sleep=lambda n:None)
    p._dynamic=True
    candidates = pd.DataFrame([{'sensor_id':i,'name':str(i),'lat':43.23+i*.001,'lon':76.94} for i in (1,2,3,4)])
    monkeypatch.setattr(p,'_update_catalog',lambda now:candidates)
    def fetch(sid,a,b):
        t0=NOW-pd.Timedelta(hours=96 if sid==4 else 80)
        return [{'sensor_id':sid,'datetime_utc':(t0+pd.Timedelta(hours=j)).isoformat(),
                 'pm25':float(j%10+8)} for j in range(80)] if sid!=4 else []
    monkeypatch.setattr(p,'_fetch_sensor',fetch)
    def weather():
        grid=pd.date_range(NOW-pd.Timedelta(hours=100),NOW+pd.Timedelta(hours=72),freq='h')
        w=pd.DataFrame({'datetime_utc':grid})
        for key in WEATHER_COLS:w[key]=15.0
        return w
    monkeypatch.setattr(p,'_fetch_weather',weather)
    p.refresh()
    assert len(p.stations())==3
    assert 4 not in p.stations().sensor_id.to_list()
    assert p.observations_current==3
    assert p.latest_time(refresh=False)>=NOW-pd.Timedelta(hours=8)


def test_reject_wrong_units_and_duplicate_same_location():
    a=location(1,101)
    a['sensors'].append({'id':102,'parameter':{'id':2,'name':'pm25','units':'µg/m³'}})
    result=parse_locations([a,location(2,200,units='mg/m³')],now=NOW)
    assert result.sensor_id.tolist()==[101]


def test_dynamic_paginates_beyond_1000_locations(monkeypatch,tmp_path):
    monkeypatch.setattr(live,'_load_key',lambda:'test-key')
    monkeypatch.setattr(live,'DATA_DIR',tmp_path)
    monkeypatch.setattr(live,'LIVE_MAX_CANDIDATE_STATIONS',300)
    station_file=tmp_path/'interim'/'stations_selected.csv'
    station_file.parent.mkdir(parents=True)
    pd.DataFrame([{'sensor_id':1,'name':'bootstrap','lat':43.2,'lon':76.9}]).to_csv(station_file,index=False)
    p=live.LiveProvider(now_fn=lambda:NOW,sleep=lambda s:None)
    p._dynamic=True
    # 1000 sensors on first page plus 4 on second; maximum candidate cap is 300.
    rows = [location(i, i+100, lat=43.22 + (i % 100) * .0002) for i in range(1004)]
    pages=[]
    def fake_get(url,params=None,headers=None):
        pages.append(params['page'])
        i=params['page']
        return {'meta':{'found':len(rows)},'results':rows[(i-1)*1000:i*1000]}
    monkeypatch.setattr(p,'_get',fake_get)
    saved=p._update_catalog(NOW)
    assert pages==[1,2]
    assert len(saved)==300  # documented safety cap, NOT the old 45-station limit


def test_station_cap_preserves_geographic_coverage():
    from app.station_catalog import spatially_balanced_subset
    near = pd.DataFrame([{'sensor_id':i,'name':str(i), 'lat':43.20+(i%5)*.0001, 'lon':76.90}
                         for i in range(100)])
    far = pd.DataFrame([{'sensor_id':200,'name':'South', 'lat':43.05,'lon':76.62},
                        {'sensor_id':201,'name':'East', 'lat':43.50,'lon':77.24}])
    selected=spatially_balanced_subset(pd.concat([near,far],ignore_index=True),10)
    assert 200 in selected.sensor_id.tolist() and 201 in selected.sensor_id.tolist()
