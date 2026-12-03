"""NASA leftovers: stars NASA's full-frame search (TESS-SPOC) flagged that never became a TOI or CTOI.

Derek, 2 Dec 2026: "incorporate small batches of these into the hunts". About 109,000 stars have a TESS-SPOC
full-frame Data Validation (DV) report but are on neither candidate list; a random 300 of them had 9 with a
planet-like signal on NASA's own numbers (3%, 95% range 1.6-5.6%). Ember (TIC 38699429) was one of these.

This module only CHOOSES stars for a hunt. It never judges a signal: the batch is searched from scratch by the
pinned DIPLO toolkit (with its upside-down run on the same stars), exactly like any other hunt.

    python3 tools/nasa_leftovers.py build            # (re)build the pool in the project folder (~5 min)
    python3 tools/nasa_leftovers.py claim --session <id>   # claim the next batch of pool rows; prints the range
    python3 tools/nasa_leftovers.py screen START END       # read NASA's reports for those rows, write the batch

Files live in POOL_DIR (bulk data, not in the repo; `build` regenerates them): pool.csv (one row per star, in a
fixed random order), pool_provenance.json, claims.csv (one line per claimed batch) and batch_<START>_<END>.json.
"""
import argparse, csv, datetime, io, json, os, random, re, sys, time, urllib.request
import xml.etree.ElementTree as ET

POOL_DIR = os.environ.get('NASA_LEFTOVERS_DIR', '/mnt/project-files/hourly-searches/nasa-leftovers')
SCRIPTS = 'https://archive.stsci.edu/hlsps/tess-spoc/download_scripts/'
TOI_URL = 'https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=pipe'
CTOI_URL = 'https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=pipe'
SEED = 20261202
BATCH_ROWS = 600            # pool rows per batch: ~13 chosen stars (3% planet-like, about half kept by STAR since 3 Dec)

# Target selection only (which stars a hunt spends time on), read off NASA's own report. Not a vetting gate:
# DIPLO re-finds and judges every signal from scratch. A star passes if any of its NASA signals has all of these.
SCREEN = dict(min_mes=10.0, min_transits=3, min_radius_re=0.5, max_radius_re=6.0, min_period_d=0.5)
# Star-level choice (3 Dec 2026, thread "Fix weak fake-planet recovery in leftovers"; selection only, judges nothing).
# Batches 1-4 picked 27 of 66 stars that NASA's report sized as the Sun only because the TIC has no radius (giants, hot
# stars, white dwarfs: NASA's planet size is then meaningless), or that are larger than 1.5 Suns. On those stars the
# toolkit's cleaning kept a median 68% of a planted dip (dwarfs: 90%) and found 17 of 33 strong fakes (dwarfs: 22 of 27).
# Stars whose strongest NASA signal is an eclipse (over 6 Earth radii) were picked for a small leftover signal beside
# it (3 of 19 in batch 1). Both kinds are now skipped.
STAR = dict(max_star_radius=1.5, max_strongest_re=6.0)


def _get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(4 * 2 ** i)


def _utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def known_tics():
    """TIC ids on the live TOI and CTOI lists, and when they were fetched. Raises on an outage."""
    out, when = set(), {}
    for name, url in (('toi', TOI_URL), ('ctoi', CTOI_URL)):
        rows = list(csv.reader(io.StringIO(_get(url).decode()), delimiter='|'))
        col = [i for i, c in enumerate(rows[0]) if c.strip() == 'TIC ID']
        if not col or len(rows) < 1000:
            raise RuntimeError(f'{name} list looks wrong ({len(rows)} rows)')
        out |= {r[col[0]].strip() for r in rows[1:] if len(r) > col[0]}
        when[name] = _utc()
    return out, when


def build():
    """Write pool.csv: every star with a TESS-SPOC DV report (longest sector span kept), minus TOIs and CTOIs."""
    names = sorted(set(re.findall(r'href="([^"]*_dl-dv\.sh)"', _get(SCRIPTS).decode())))
    best = {}
    for n in names:
        for u in re.findall(r"'(https://[^']*_dvr\.xml)'", _get(SCRIPTS + n).decode()):
            m = re.search(r'phot_0*(\d+)-s(\d+)-s(\d+)_', u)
            tic, span = m.group(1), int(m.group(3)) - int(m.group(2))
            if tic not in best or span > best[tic][0]:
                best[tic] = (span, u)
    known, when = known_tics()
    tics = sorted(t for t in best if t not in known)
    random.Random(SEED).shuffle(tics)
    os.makedirs(POOL_DIR, exist_ok=True)
    with open(os.path.join(POOL_DIR, 'pool.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['row', 'tic', 'dvr_url'])
        for i, t in enumerate(tics, 1):
            w.writerow([i, t, best[t][1]])
    prov = dict(built_utc=_utc(), dv_scripts=names, stars_with_dv=len(best), on_toi_or_ctoi=len(best) - len(tics),
                pool=len(tics), seed=SEED, lists_fetched_utc=when, how='python3 tools/nasa_leftovers.py build')
    json.dump(prov, open(os.path.join(POOL_DIR, 'pool_provenance.json'), 'w'), indent=1)
    print(json.dumps(prov | dict(dv_scripts=len(names)), indent=1))


def claim(session):
    """Append the next unclaimed BATCH_ROWS range to claims.csv, re-read after 10 s, print 'START END'."""
    path = os.path.join(POOL_DIR, 'claims.csv')
    for _ in range(3):
        rows = list(csv.reader(open(path))) if os.path.exists(path) else []
        start = max([int(r[1]) for r in rows if len(r) > 1] + [0]) + 1
        with open(path, 'a') as f:
            f.write(f'{start},{start + BATCH_ROWS - 1},{_utc()},{session}\n')
        time.sleep(10)                              # network folder: last write wins
        mine = [r for r in csv.reader(open(path)) if r and int(r[0]) == start]
        if len(mine) == 1 and mine[0][3] == session:
            print(start, start + BATCH_ROWS - 1)
            return start, start + BATCH_ROWS - 1
    raise SystemExit('could not claim a batch (another run kept taking the same rows)')


def dv_signals(b):
    """NASA's signals in one DV report: period, MES, transit count, eclipsing-pair flag, radius (Earth radii)."""
    tag = lambda e: e.tag.split('}')[-1]
    out = []
    for pr in ET.fromstring(b).iter():
        if tag(pr) != 'planetResults':
            continue
        pc = [c for c in pr if tag(c) == 'planetCandidate']
        if not pc:
            continue
        a, rad = pc[0].attrib, None
        for fit in pr:
            if tag(fit) == 'allTransitsFit':
                for mp in fit.iter():
                    if tag(mp) == 'modelParameter' and mp.attrib.get('name') == 'planetRadiusEarthRadii':
                        rad = float(mp.attrib['value'])
        out.append(dict(period=float(a['orbitalPeriodInDays']), mes=float(a['maxMultipleEventSigma']),
                        n_transits=int(float(a['observedTransitCount'])), radius_re=rad,
                        eb_flag=a.get('suspectedEclipsingBinary') == 'true'))
    return out


def dv_star(b):
    """The star's radius in NASA's report and where it came from ('Solar' = no TIC radius, the Sun assumed)."""
    for e in ET.fromstring(b).iter():
        if e.tag.split('}')[-1] == 'radius' and 'provenance' in e.attrib:
            return dict(radius=float(e.attrib['value']), provenance=e.attrib['provenance'])
    return dict(radius=None, provenance=None)


def star_ok(star, sig, c=STAR):
    """Why a star is skipped before its signals are looked at, or None. Selection only."""
    if star['provenance'] in (None, 'Solar') or star['radius'] is None:
        return 'no star radius (NASA assumed the Sun)'
    if star['radius'] > c['max_star_radius']:
        return f"star larger than {c['max_star_radius']} Suns"
    big = [s['radius_re'] for s in sig if s['radius_re'] is not None]
    if big and max(big) > c['max_strongest_re']:
        return f"strongest NASA signal over {c['max_strongest_re']} Earth radii (an eclipse)"
    return None


def planet_like(s, c=SCREEN):
    return (not s['eb_flag'] and s['mes'] >= c['min_mes'] and s['n_transits'] >= c['min_transits']
            and s['radius_re'] is not None and c['min_radius_re'] < s['radius_re'] < c['max_radius_re']
            and s['period'] > c['min_period_d'])


def screen(start, end):
    """Read NASA's report for pool rows START..END and write batch_START_END.json. A report that can't be
    read is listed as not measured (never dropped silently, never counted as planet-like)."""
    rows = [r for r in csv.DictReader(open(os.path.join(POOL_DIR, 'pool.csv'))) if start <= int(r['row']) <= end]
    known, when = known_tics()                      # a star may have become a TOI/CTOI since the pool was built
    def one(r):
        st = dict(row=int(r['row']), tic=int(r['tic']), dvr_url=r['dvr_url'])
        if r['tic'] in known:
            st['outcome'] = 'now a TOI or CTOI: skipped'
        else:
            try:
                b = _get(r['dvr_url'])
                sig, star = dv_signals(b), dv_star(b)
                st['nasa_signals'], st['nasa_star'] = sig, star
                why = star_ok(star, sig)
                if why:
                    st['outcome'], st['skip_reason'] = 'star skipped', why
                else:
                    st['outcome'] = 'planet-like' if any(planet_like(s) for s in sig) else 'not planet-like'
            except Exception as ex:
                st['outcome'] = f'not measured: {type(ex).__name__}'
        return st
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as pool:          # 400 reports of ~0.5 MB each: a few minutes
        stars = list(pool.map(one, rows))
    count = lambda o: sum(s['outcome'] == o for s in stars)
    out = dict(rows=[start, end], screened_utc=_utc(), lists_fetched_utc=when, screen=SCREEN, star_rules=STAR,
               counts={o: count(o) for o in ('planet-like', 'not planet-like', 'star skipped',
                                             'now a TOI or CTOI: skipped')}
               | dict(not_measured=sum(s['outcome'].startswith('not measured') for s in stars)),
               planet_like_tics=[s['tic'] for s in stars if s['outcome'] == 'planet-like'], stars=stars)
    path = os.path.join(POOL_DIR, f'batch_{start}_{end}.json')
    json.dump(out, open(path, 'w'), indent=1)
    print(json.dumps(dict(file=path, counts=out['counts'], planet_like_tics=out['planet_like_tics']), indent=1))
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('build')
    c = sub.add_parser('claim'); c.add_argument('--session', required=True)
    s = sub.add_parser('screen'); s.add_argument('start', type=int); s.add_argument('end', type=int)
    a = p.parse_args()
    if a.cmd == 'build':
        build()
    elif a.cmd == 'claim':
        claim(a.session)
    else:
        screen(a.start, a.end)
