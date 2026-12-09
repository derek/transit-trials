"""NOIRLab Source Catalog DR2 access through Astro Data Lab's public TAP service, with a file cache.

Rules learned on 9 Dec 2026 (hunt Q-0128):
- The service answers errors as XML with HTTP 200. Anything that is not the CSV header we asked
  for is NOT MEASURED (raise), never an empty table.
- q3c_* functions and CONTAINS() are refused by this TAP parser; use BETWEEN boxes on the
  exposure/object tables and `exposure = '...'` on meas.
- nsc_dr2.meas.mjd is the exposure START. Mid-exposure = mjd + exptime/2 (see mid_mjd()).
- One query at a time, small pause: the server refuses crowds.
"""
from __future__ import annotations
import csv, gzip, io, json, math, os, time, urllib.parse, urllib.request
from pathlib import Path

TAP = "https://datalab.noirlab.edu/tap/sync"
CACHE = Path(os.environ.get("DISTANT_CACHE", "/tmp/q128/cache"))
MEAS_COLS = ["measid", "objectid", "ccdnum", "x", "y", "ra", "dec", "mjd", "mag_auto", "magerr_auto",
             "fwhm", "class_star", "flags", "ndet"]


class NotMeasured(RuntimeError):
    """The archive did not give a usable answer. Never treat as 'no detections'."""


def adql(query: str, expect: list[str], tries: int = 4, timeout: int = 180) -> list[dict]:
    data = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query)).encode()
    last = ""
    for k in range(tries):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(TAP, data=data), timeout=timeout).read().decode()
            head = raw.split("\n", 1)[0].strip().split(",")
            if head == expect:
                return list(csv.DictReader(io.StringIO(raw)))
            last = raw[:300].replace("\n", " ")
        except Exception as e:  # network errors: retry, then not measured
            last = repr(e)
        time.sleep(2 * 2 ** k)
    raise NotMeasured(f"Data Lab TAP gave no usable answer after {tries} tries: {last}")


def exposures(ra: float, dec: float, radius: float, mjd0: float, mjd1: float, min_exptime: float = 45.0,
              filters=("g", "r", "i", "VR")) -> list[dict]:
    """DECam exposures whose centre is within `radius` deg of (ra, dec), start time in [mjd0, mjd1]."""
    key = CACHE / f"exp_{ra:.3f}_{dec:.3f}_{radius:.2f}_{mjd0:.1f}_{mjd1:.1f}.json"
    if key.exists():
        return json.loads(key.read_text())
    cols = ["exposure", "ra", "dec", "mjd", "filter", "exptime", "depth95", "fwhm", "nmeas"]
    w = radius / max(math.cos(math.radians(dec)), 0.05)
    rows = adql(f"SELECT {','.join(cols)} FROM nsc_dr2.exposure WHERE instrument='c4d' AND ra BETWEEN {ra-w} AND {ra+w} "
                f"AND dec BETWEEN {dec-radius} AND {dec+radius} AND mjd BETWEEN {mjd0} AND {mjd1} AND exptime>={min_exptime}", cols)
    out = []
    for r in rows:
        sep = math.hypot((float(r["ra"]) - ra) * math.cos(math.radians(dec)), float(r["dec"]) - dec)
        if sep <= radius and r["filter"] in filters:
            out.append({k: (r[k] if k in ("exposure", "filter") else float(r[k])) for k in cols})
    out.sort(key=lambda e: e["mjd"])
    CACHE.mkdir(parents=True, exist_ok=True)
    key.write_text(json.dumps(out))
    return out


def orphans(exposure: str, max_ndet: int = 4, pause: float = 0.4) -> list[dict]:
    """Detections on one exposure whose catalogue object was seen <= max_ndet times, all within 6 hours:
    the one-off dots. Cached per exposure; a failed download is never cached."""
    f = CACHE / "meas" / f"{exposure}.csv.gz"
    if f.exists():
        with gzip.open(f, "rt") as fh:
            return list(csv.DictReader(fh))
    q = ("SELECT m.measid,m.objectid,m.ccdnum,m.x,m.y,m.ra,m.dec,m.mjd,m.mag_auto,m.magerr_auto,m.fwhm,m.class_star,"
         "m.flags,o.ndet FROM nsc_dr2.meas AS m JOIN nsc_dr2.object AS o ON m.objectid=o.id "
         f"WHERE m.exposure='{exposure}' AND o.ndet<={max_ndet} AND o.deltamjd<0.25")
    rows = adql(q, MEAS_COLS)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as fh:
        w = csv.DictWriter(fh, MEAS_COLS)
        w.writeheader()
        w.writerows(rows)
    tmp.rename(f)
    time.sleep(pause)
    return rows


def mid_mjd(mjd_start: float, exptime: float) -> float:
    return mjd_start + exptime / 172800.0
