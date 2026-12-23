"""Privacy-preserving forecast verification against subsequently observed OpenAQ PM2.5.

Logs only station identifiers, UTC timestamps and environmental measurements.
No address, GPS coordinate of users, profile, or personal health data is stored.
Verification is only possible after the future target hour has actually arrived.
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
import math
import pandas as pd
from .config import DATA_DIR

DB = DATA_DIR/'runtime'/'forecasts.sqlite'


@contextmanager
def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    db=sqlite3.connect(DB,timeout=10)
    db.execute('''CREATE TABLE IF NOT EXISTS predictions (
      sensor_id INTEGER NOT NULL,
      origin_utc TEXT NOT NULL,
      target_utc TEXT NOT NULL,
      predicted REAL NOT NULL,
      observed REAL,
      verified_utc TEXT,
      PRIMARY KEY(sensor_id, origin_utc, target_utc)
    )''')
    try:
        yield db
        db.commit()
    finally:
        db.close()


def log_forecasts(origin_utc, target_utc, stations):
    """Run on each new model forecast, idempotent for the same station/hour."""
    with _connect() as db:
        db.executemany('''INSERT OR IGNORE INTO predictions
            (sensor_id,origin_utc,target_utc,predicted) VALUES (?,?,?,?)''',
            [(int(s.sensor_id),pd.Timestamp(origin_utc).isoformat(),pd.Timestamp(target_utc).isoformat(),float(s.pm25_forecast))
             for s in stations])


def verify_observed(pm):
    """Evaluate due predictions against *measured* hourly PM2.5, never future forecasts.
    Observation timestamp must match target hour exactly (UTC). Ingestions may
    arrive late; pending rows are retained until a later synchronization.
    """
    if not DB.exists() or pm.empty:
        return 0
    df=pm[['sensor_id','datetime_utc','pm25']].copy()
    df['datetime_utc']=pd.to_datetime(df['datetime_utc'],utc=True,errors='coerce').dt.floor('h')
    df['pm25']=pd.to_numeric(df['pm25'],errors='coerce')
    df=df.dropna().query('pm25>=0 and pm25<=1000')
    if df.empty:return 0
    observed={(int(r.sensor_id),r.datetime_utc.isoformat()):float(r.pm25)
              for r in df.groupby(['sensor_id','datetime_utc'],as_index=False)['pm25'].mean().itertuples()}
    now=pd.Timestamp.now(tz='UTC').floor('h')
    count=0
    with _connect() as db:
        pending=db.execute('SELECT sensor_id,origin_utc,target_utc FROM predictions WHERE observed IS NULL').fetchall()
        for sid,origin,target in pending:
            target_ts=pd.Timestamp(target)
            if target_ts>now:continue
            key=(int(sid),target_ts.isoformat())
            if key not in observed:continue
            db.execute('''UPDATE predictions SET observed=?, verified_utc=?
                     WHERE sensor_id=? AND origin_utc=? AND target_utc=?''',
                     (observed[key],pd.Timestamp.now(tz='UTC').isoformat(),sid,origin,target))
            count+=1
    return count


def quality():
    if not DB.exists():
        return {'status':'pending','evaluated':0,'message':'Live validation begins after fresh live forecasts reach their target and OpenAQ reports the actual PM2.5.'}
    with _connect() as db:
        rows=db.execute('SELECT predicted, observed FROM predictions WHERE observed IS NOT NULL').fetchall()
        pending=db.execute('SELECT COUNT(*) FROM predictions WHERE observed IS NULL').fetchone()[0]
    if not rows:
        return {'status':'pending','evaluated':0,'pending':pending,'message':'No verified live predictions yet. Keep the service running and revisit after +24 h.'}
    errors=[float(pred)-float(actual) for pred,actual in rows]
    return {'status':'verified','evaluated':len(errors),'pending':pending,
            'MAE':round(sum(abs(e) for e in errors)/len(errors),2),
            'RMSE':round(math.sqrt(sum(e*e for e in errors)/len(errors)),2),
            'message':'Verification uses matched later OpenAQ sensor observations; it is not cross-validation and may have selection bias.'}
