"""Shared helpers for TTS-0251: ESA Gaia archive queries (same DR4 release on both copies)."""
import csv, io, math, time, requests

TAPS = (('ESA Gaia archive', 'https://gea.esac.esa.int/tap-server/tap/sync'),
        ('Heidelberg ARI copy', 'https://gaia.ari.uni-heidelberg.de/tap/sync'))
RADIUS_DEG = 30.0 / 3600.0     # pairing ring, 30 arcsec
PLX_FRAC = 0.15                # distances agree within 15%
DV_TAN_KMS = 5.0               # sideways speed difference under 5 km/s
KMS = 4.740470463533349        # 1 AU/yr in km/s
BASELINE_D = 2008.0            # Gaia DR4 time span, 66 months


def tap(query, timeout=600):
    """Run ADQL on the first copy that answers. Returns (rows, source name). Raises if every copy fails."""
    last = None
    for name, url in TAPS:
        try:
            r = requests.post(url, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': query},
                              timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith('<'):
                return list(csv.DictReader(io.StringIO(r.text))), name
            last = f'{name}: HTTP {r.status_code} {r.text[:200]}'
        except Exception as e:      # noqa: BLE001
            last = f'{name}: {e}'
        time.sleep(2)
    raise RuntimeError(f'every Gaia copy failed: {last}')


def f(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def sep_arcsec(ra1, dec1, ra2, dec2):
    return 3600.0 * math.hypot((ra1 - ra2) * math.cos(math.radians(0.5 * (dec1 + dec2))), dec1 - dec2)


def comoving(plx1, pmra1, pmdec1, plx2, pmra2, pmdec2):
    """The pairing rule. Returns (keep, sideways speed difference km/s). Missing value -> not kept."""
    if None in (plx1, pmra1, pmdec1, plx2, pmra2, pmdec2) or plx1 <= 0 or plx2 <= 0:
        return False, None
    if abs(plx1 - plx2) / max(plx1, plx2) > PLX_FRAC:
        return False, None
    dv = KMS * math.hypot(pmra1 - pmra2, pmdec1 - pmdec2) / (0.5 * (plx1 + plx2))
    return dv < DV_TAN_KMS, dv


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def tap_async(query, timeout=3000, poll=10):
    """ESA asynchronous job: no 2-minute limit. Falls back to the sync route on the other copy."""
    import xml.etree.ElementTree as ET
    base = TAPS[0][1].replace('/sync', '/async')
    r = requests.post(base, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'PHASE': 'RUN', 'QUERY': query},
                      allow_redirects=False, timeout=120)
    job = r.headers.get('Location') or r.headers.get('location')
    if not job:
        raise RuntimeError(f'async submit failed: {r.status_code} {r.text[:200]}')
    t0 = time.time()
    while time.time() - t0 < timeout:
        ph = requests.get(job + '/phase', timeout=60).text.strip()
        if ph == 'COMPLETED':
            res = requests.get(job + '/results/result', timeout=600).text
            return list(csv.DictReader(io.StringIO(res))), 'ESA Gaia archive (async)'
        if ph in ('ERROR', 'ABORTED'):
            raise RuntimeError(f'async job {ph}: {requests.get(job, timeout=60).text[:300]}')
        time.sleep(poll)
    raise RuntimeError('async job timed out')
