"""TLE ingestion: several sources in turn, 2 h cache on disk, works when one host is blocked."""
import json, time, pathlib, requests
from .config import SATELLITES

SOURCES = [
    ("celestrak.org", "https://celestrak.org/NORAD/elements/gp.php?CATNR={n}&FORMAT=tle", "tle"),
    ("celestrak.com", "https://celestrak.com/NORAD/elements/gp.php?CATNR={n}&FORMAT=tle", "tle"),
    ("backup-api",    "https://tle.ivanstanojevic.me/api/tle/{n}", "json"),
]
CACHE = pathlib.Path(__file__).resolve().parent.parent / "tle_cache.json"
MAX_AGE = 2 * 3600
store, dead = {}, set()          # store: norad -> {name,l1,l2,source,fetched}


def _parse(text, norad):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for i, l in enumerate(lines):
        if l.startswith("1 ") and i + 1 < len(lines) and lines[i + 1].startswith("2 ") \
                and l[2:7].strip().lstrip("0") == str(norad):
            name = lines[i - 1] if i and not lines[i - 1].startswith(("1 ", "2 ")) else str(norad)
            return name, l, lines[i + 1]


def fetch(norad):
    for label, url, kind in SOURCES:
        if label in dead:
            continue
        try:
            r = requests.get(url.format(n=norad), timeout=8)
            if r.status_code != 200:
                continue
            if kind == "json":
                d = r.json()
                if d.get("line1") and d.get("line2"):
                    return d.get("name", str(norad)), d["line1"].strip(), d["line2"].strip(), label
            else:
                p = _parse(r.text, norad)
                if p:
                    return (*p, label)
        except (requests.ConnectionError, requests.Timeout):
            dead.add(label)
        except Exception:
            pass


def load_cache():
    if CACHE.exists():
        try:
            store.update({int(k): v for k, v in json.loads(CACHE.read_text()).items()})
        except Exception:
            pass


def refresh(force=False):
    dead.clear()
    for s in SATELLITES:
        n, e = s["norad"], store.get(s["norad"])
        if e and not force and time.time() - e["fetched"] < MAX_AGE:
            continue
        r = fetch(n)
        if r:
            store[n] = dict(name=r[0], l1=r[1], l2=r[2], source=r[3], fetched=time.time())
    try:
        CACHE.write_text(json.dumps(store))
    except Exception:
        pass