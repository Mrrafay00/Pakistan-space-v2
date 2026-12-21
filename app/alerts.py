"""Alert engine: city proximity and TLE freshness."""
import numpy as np
from .config import CITIES, ALERT_WINDOW_MIN, ALERT_RADIUS_KM
from .orbit import ts

CLAT = np.array([c["lat"] for c in CITIES]); CLON = np.array([c["lon"] for c in CITIES])


def haversine_km(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def city_approach(sat):
    """(city, minutes) of the first city the ground point comes within the radius, else None."""
    t0 = ts.now(); steps = np.arange(0, ALERT_WINDOW_MIN + 0.001, 0.5)
    sp = sat.at(ts.tt_jd(t0.tt + steps / 1440.0)).subpoint()
    d = haversine_km(np.asarray(sp.latitude.degrees)[:, None], np.asarray(sp.longitude.degrees)[:, None],
                     CLAT[None, :], CLON[None, :])
    inside = d < ALERT_RADIUS_KM
    if not inside.any():
        return None
    first = np.where(inside.any(axis=0), inside.argmax(axis=0), 10 ** 6)
    k = int(first.min()); cands = np.where(first == k)[0]
    return CITIES[int(cands[np.argmin(d[k, cands])])]["name"], float(steps[k])


def freshness(age, orbit):
    fresh, ok, stale = (3, 14, 30) if orbit == "LEO" else (14, 60, 120)   # heuristic limits in days
    return "FRESH" if age < fresh else "OK" if age < ok else "STALE" if age < stale else "EXPIRED"
