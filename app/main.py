"""FastAPI app: REST + WebSocket + static frontend.  Run: python -m uvicorn app.main:app"""
import asyncio, json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
from . import tle_service as tle, orbit, visibility, alerts
from .config import SATELLITES, CITIES, MIN_ELEV

BY_ID = {s["id"]: s for s in SATELLITES}
clients, latest, alert_cache = set(), {}, {}


def snapshot(compute):
    items, feed = [], []
    for s in SATELLITES:
        sat = orbit.SATS.get(s["norad"])
        if not sat:
            items.append(dict(id=s["id"], online=False))
            feed.append(dict(level="crit", text=f'{s["name"]}: no TLE data'))
            continue
        st, age = orbit.state(sat), orbit.age_days(sat)
        fr = alerts.freshness(age, s["orbit"])
        if compute and s["orbit"] == "LEO":
            alert_cache[s["id"]] = None if fr == "EXPIRED" else alerts.city_approach(sat)
        ap = alert_cache.get(s["id"])
        items.append(dict(id=s["id"], online=True, tle_age=round(age, 1), fresh=fr,
                          approach=ap and dict(city=ap[0], min=ap[1]), **st))
        if ap:
            feed.append(dict(level="info", text=f'{s["name"]} ' + (f'is over {ap[0]} now' if ap[1] < 0.5
                             else f'reaches {ap[0]} in {max(1, round(ap[1]))} min')))
        if fr in ("STALE", "EXPIRED"):
            idle = s["status"] == "INACTIVE"
            lvl = "info" if idle else "crit" if fr == "EXPIRED" else "warn"
            feed.append(dict(level=lvl, text=f'{s["name"]}: TLE is {age:.0f} days old'
                             + (" (inactive, position approximate)" if idle else " (position is an estimate)")))
    return dict(t=datetime.now(timezone.utc).isoformat(), items=items, alerts=feed)


@asynccontextmanager
async def lifespan(app):
    tle.load_cache(); orbit.rebuild(tle.store)

    async def refresher():
        while True:
            await asyncio.to_thread(tle.refresh); orbit.rebuild(tle.store)
            await asyncio.sleep(1800)

    async def broadcaster():
        k = 0
        while True:
            snap = await asyncio.to_thread(snapshot, k % 5 == 0); k += 1
            latest["snap"] = snap; gone = []
            for c in clients:
                try:
                    await c.send_text(json.dumps(snap))
                except Exception:
                    gone.append(c)
            for c in gone:
                clients.discard(c)
            await asyncio.sleep(2)

    tasks = [asyncio.create_task(refresher()), asyncio.create_task(broadcaster())]
    yield
    for t in tasks:
        t.cancel()

app = FastAPI(title="Pakistan Space Intelligence V2", lifespan=lifespan)


@app.get("/api/meta")
def meta():
    sats = []
    for s in SATELLITES:
        sat = orbit.SATS.get(s["norad"])
        sats.append({**s, **(orbit.static(sat) if sat else {})})
    return dict(satellites=sats, cities=CITIES)


@app.get("/api/track/{sid}")
def track(sid: str):
    s = BY_ID.get(sid); sat = s and orbit.SATS.get(s["norad"])
    if not sat:
        raise HTTPException(404, "unknown satellite or no TLE")
    return dict(points=orbit.track(sat))


@app.get("/api/passes/{sid}")
def passes(sid: str, city: str = "Islamabad", hours: int = 24):
    s = BY_ID.get(sid); sat = s and orbit.SATS.get(s["norad"])
    c = next((c for c in CITIES if c["name"] == city), None)
    if not sat or not c:
        raise HTTPException(404, "unknown satellite/city or no TLE")
    p = visibility.passes(sat, c["lat"], c["lon"], min(hours, 72))
    el = visibility.elevation_now(sat, c["lat"], c["lon"])
    return dict(city=city, passes=p, elev_now=round(el, 1), continuous=(not p and el > MIN_ELEV))


PAK = Path(__file__).resolve().parent.parent / "pakistan.geojson"


@app.get("/api/pakistan")
def pakistan():
    if not PAK.exists():
        import requests
        d = requests.get("https://raw.githubusercontent.com/datasets/geo-countries/master/data/countries.geojson", timeout=20).json()
        feats = [f for f in d["features"] if (f.get("properties") or {}).get("ISO_A3") == "PAK"
                 or (f.get("properties") or {}).get("ADMIN") == "Pakistan" or (f.get("properties") or {}).get("name") == "Pakistan"]
        PAK.write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    return FileResponse(PAK, media_type="application/json")


@app.websocket("/ws")
async def ws(w: WebSocket):
    await w.accept(); clients.add(w)
    if latest:
        await w.send_text(json.dumps(latest["snap"]))
    try:
        while True:
            await w.receive_text()
    except WebSocketDisconnect:
        clients.discard(w)


@app.get("/")
def index():
    return FileResponse(Path(__file__).resolve().parent.parent / "frontend" / "index.html")
