"""Orbit calculations (Skyfield / SGP4)."""
import numpy as np
from skyfield.api import load, EarthSatellite

ts = load.timescale()
SATS = {}   # norad -> EarthSatellite


def rebuild(store):
    for n, e in store.items():
        try:
            SATS[n] = EarthSatellite(e["l1"], e["l2"], e["name"], ts)
        except Exception:
            pass


def state(sat):
    g = sat.at(ts.now()); sp = g.subpoint()
    return dict(lat=round(float(sp.latitude.degrees), 3), lon=round(float(sp.longitude.degrees), 3),
                alt_km=round(float(sp.elevation.km), 1),
                speed_kms=round(float(np.linalg.norm(g.velocity.km_per_s)), 3))


def static(sat):
    m = sat.model
    return dict(incl_deg=float(np.degrees(m.inclo)), period_min=float(2 * np.pi / m.no_kozai), ecc=float(m.ecco))


def age_days(sat):
    return float(ts.now().tt - sat.model.jdsatepoch - sat.model.jdsatepochF)


def track(sat, minutes=100, step=2):
    t0 = ts.now()
    sp = sat.at(ts.tt_jd(t0.tt + np.arange(0, minutes + step, step) / 1440.0)).subpoint()
    return [[float(o), float(a), float(h * 1000)] for a, o, h in
            zip(sp.latitude.degrees, sp.longitude.degrees, sp.elevation.km)]