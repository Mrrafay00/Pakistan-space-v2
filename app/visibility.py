"""Visibility engine: passes and elevation over a ground point."""
from datetime import timedelta
from skyfield.api import wgs84
from .orbit import ts
from .config import MIN_ELEV


def elevation_now(sat, lat, lon):
    alt, _, _ = (sat - wgs84.latlon(lat, lon)).at(ts.now()).altaz()
    return float(alt.degrees)


def passes(sat, lat, lon, hours=24):
    obs = wgs84.latlon(lat, lon)
    t0 = ts.now(); t1 = ts.from_datetime(t0.utc_datetime() + timedelta(hours=hours))
    times, events = sat.find_events(obs, t0, t1, altitude_degrees=MIN_ELEV)
    out, cur = [], {}
    for t, e in zip(times, events):
        if e == 0:
            cur = {"rise": t.utc_iso()}
        elif e == 1:
            alt, _, _ = (sat - obs).at(t).altaz()
            cur.update(peak=t.utc_iso(), max_elev=round(float(alt.degrees), 1))
        elif e == 2 and "rise" in cur and "peak" in cur:
            cur["set"] = t.utc_iso(); out.append(cur); cur = {}
    return out