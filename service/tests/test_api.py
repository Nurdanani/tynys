from fastapi.testclient import TestClient
from app.main import app


def test_api_flow():
    with TestClient(app) as c:
        h = c.get("/health").json()
        assert h["status"] == "ok"
        f = c.get("/forecast").json()
        assert len(f["stations"]) > 20
        s = f["stations"][0]
        assert 0 <= s["pm25_forecast"] < 1000 and s["category"]
        # by station id and by coordinates
        r1 = c.post("/predict", json={"sensor_id": s["sensor_id"]})
        r2 = c.post("/predict", json={"lat": s["lat"], "lon": s["lon"]})
        assert r1.status_code == r2.status_code == 200
        assert r1.json()["sensor_id"] == r2.json()["sensor_id"] == s["sensor_id"]
        # errors
        assert c.post("/predict", json={}).status_code == 422
        assert c.post("/predict", json={"sensor_id": 1}).status_code == 404
        assert c.get("/forecast", params={"as_of": "2030-01-01"}).status_code == 422
