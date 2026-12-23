"""API tests. They use the real model and the replay data (models/ and data/ must be in place)."""
from fastapi.testclient import TestClient

from app.main import app

PROFILE = {"age": 67, "heart_disease": True, "takes_medication": True, "feeling": "worried"}


def test_api_flow():
    with TestClient(app) as c:
        h = c.get("/health").json()
        assert h["status"] == "ok" and h["languages"] == ["en", "ru", "kk"]
        f = c.get("/forecast").json()
        assert len(f["stations"]) > 20
        s = f["stations"][0]
        assert 0 <= s["pm25_forecast"] < 1000 and s["category"] and s["category_name"]
        # by station id and by coordinates
        r1 = c.post("/predict", json={"sensor_id": s["sensor_id"]})
        r2 = c.post("/predict", json={"lat": s["lat"], "lon": s["lon"]})
        assert r1.status_code == r2.status_code == 200
        assert r1.json()["sensor_id"] == r2.json()["sensor_id"] == s["sensor_id"]
        # errors
        assert c.post("/predict", json={}).status_code == 422
        assert c.post("/predict", json={"sensor_id": 1}).status_code == 404
        assert c.get("/forecast", params={"as_of": "2030-01-01"}).status_code == 422


def test_category_agrees_with_score():
    """The category and the risk score come from the same forecast value and the same limits."""
    with TestClient(app) as c:
        f = c.get("/forecast").json()
        limits = [9.0, 35.4, 55.4, 125.4, 225.4]
        for s in f["stations"]:
            expected = sum(1 for u in limits if round(s["pm25_forecast"], 1) > u)
            assert s["category_index"] == expected, s


def test_languages_give_same_numbers_and_different_texts():
    with TestClient(app) as c:
        sid = c.get("/stations").json()[0]["sensor_id"]
        out = {}
        for lang in ("en", "ru", "kk"):
            r = c.post("/risk", params={"lang": lang}, json={"sensor_id": sid, "profile": PROFILE})
            assert r.status_code == 200, r.text
            out[lang] = r.json()
        assert out["en"]["risk"]["score"] == out["ru"]["risk"]["score"] == out["kk"]["risk"]["score"]
        assert out["en"]["risk"]["level_name"] != out["ru"]["risk"]["level_name"]
        assert out["ru"]["risk"]["advice"][0]["text"] != out["kk"]["risk"]["advice"][0]["text"]
        assert out["en"]["risk"]["sources"] and out["en"]["risk"]["disclaimer"]
        names = [c.get(f"/i18n/{lang}").json()["ui.btn"] for lang in ("en", "ru", "kk")]
        assert len(set(names)) == 3


def test_risk_map_and_errors():
    with TestClient(app) as c:
        m = c.post("/risk/map", params={"lang": "kk"}, json={"age": 30}).json()
        assert len(m["stations"]) > 20
        assert {"score", "level", "level_name"} <= set(m["stations"][0])
        assert c.post("/risk/map", json={"age": 121}).status_code == 422
        assert c.post("/risk/map", json={"age": 30, "feeling": "angry"}).status_code == 422
        assert c.post("/risk/map", params={"lang": "de"}, json={"age": 30}).status_code == 422
        assert c.get("/i18n/de").status_code == 422
        assert c.post("/risk", json={"profile": PROFILE}).status_code == 422       # no place given
        assert c.get("/").status_code == 200


def test_compare_and_distance():
    with TestClient(app) as c:
        st = c.get("/stations").json()[0]
        r = c.post("/risk/compare", params={"lang": "ru"}, json={"sensor_id": st["sensor_id"]})
        assert r.status_code == 200
        people = r.json()["people"]
        assert [p["id"] for p in people] == ["healthy", "child", "pregnant", "older_heart", "asthma"]
        assert all(p["advice"] and p["name"] for p in people)
        assert c.post("/risk/compare", params={"lang": "de"}, json={"sensor_id": st["sensor_id"]}).status_code == 422
        # a point instead of a station: the answer says how far the nearest station is
        near = c.post("/risk", json={"lat": st["lat"] + 0.001, "lon": st["lon"], "profile": {"age": 30}}).json()
        assert near["station"]["distance_km"] < 1
        far = c.post("/risk", json={"lat": 44.6, "lon": 78.2, "profile": {"age": 30}}).json()
        assert far["station"]["distance_km"] > 50
        assert c.post("/risk", json={"sensor_id": st["sensor_id"], "profile": {"age": 30}}).json()["station"]["distance_km"] is None


def test_nearest_station_and_address_map_consistency():
    """Map point and prediction must use the same available sensor."""
    with TestClient(app) as c:
        st = c.get("/forecast").json()["stations"][0]
        q = c.get("/nearest", params={"lat": st["lat"], "lon": st["lon"]})
        assert q.status_code == 200
        got = q.json()
        assert got["nearest"]["sensor_id"] == st["sensor_id"]
        assert got["nearest"]["distance_km"] <= 0.01
        assert len(got["alternatives"]) == 3
        assert not got["coverage_warning"]
        far = c.get("/nearest", params={"lat": 44.5, "lon": 78.0}).json()
        assert far["coverage_warning"] and far["nearest"]["distance_km"] > 50
        assert c.get("/nearest", params={"lat": 100, "lon": 76.9}).status_code == 422


def test_address_search_attaches_nearest_available_station(monkeypatch):
    """The address is grounded in a geocoder, and nearest uses model-eligible stations."""
    import app.main as main_module
    fake = lambda q, lang: [{"name": "Test address, Алматы", "lat": 43.238, "lon": 76.945}]
    monkeypatch.setattr(main_module, "geocode_search", fake)
    with TestClient(app) as c:
        res = c.get("/geocode", params={"q": "Абая 150", "lang": "ru"})
        assert res.status_code == 200, res.text
        loc = res.json()["results"][0]
        near = c.get("/nearest", params={"lat": loc["lat"], "lon": loc["lon"]}).json()["nearest"]
        assert loc["nearest_station"] == {"sensor_id": near["sensor_id"],
                                         "name": near["name"], "distance_km": near["distance_km"]}
