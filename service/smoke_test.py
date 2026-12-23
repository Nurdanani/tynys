"""One-minute check of the whole service. Run from the service/ folder:  python smoke_test.py
Prints a short report in English, Russian and Kazakh and stops with an error if something is wrong."""
import sys

from fastapi.testclient import TestClient

from app.main import app

PROFILE = {"age": 67, "heart_disease": True, "diabetes": True, "takes_medication": True,
           "feeling": "stressed", "with_children": False}


def main() -> int:
    with TestClient(app) as c:
        h = c.get("/health").json()
        print("health:", h["status"], "| mode:", h["data_mode"], "| model:", h["model_version"])
        sid = c.get("/stations").json()[0]["sensor_id"]
        for lang in ("en", "ru", "kk"):
            r = c.post("/risk", params={"lang": lang}, json={"sensor_id": sid, "profile": PROFILE})
            assert r.status_code == 200, (lang, r.status_code, r.text)
            d = r.json()
            k = d["risk"]
            blocks = [b["id"] for b in k["wellbeing"]["blocks"]] if k["wellbeing"] else []
            print(f"\n[{lang}] {d['station']['name']}: PM2.5 {d['station']['pm25_forecast']} -> score {k['score']} "
                  f"({k['level_name']}, {k['category_name']})")
            print("  advice:", len(k["advice"]), "| wellbeing blocks:", blocks, "| sources:", [s["id"] for s in k["sources"]])
            print("  first advice:", k["advice"][0]["text"])
        m = c.post("/risk/map", json={"age": 30}).json()
        print("\nmap points:", len(m["stations"]), "| forecast for:", m["forecast_for_local"])
        assert c.get("/").status_code == 200
    print("\nSMOKE TEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
