"""Hunt pre-filter: before a hunt searches a list of stars, drop the stars that are already on a published list.

Why (Derek, 6 Dec 2026): hunts were spending time on stars someone had already listed. The Gaia DR4 transit
shortlist was matched only against NASA's lists, and 10 of its 36 TESS dippers turned out to be on T16 or other
published lists. Then: "Gaia announced thousands of new candidates, so I don't want to spend time looking at TESS
dips if they're already on a Gaia list." So every hunt runs this on its star list first and searches the
unlisted stars first.

This is a SORTING step, not a vetting test: it decides which stars a hunt looks at, and passes or fails nothing.
A star it calls unlisted still goes through DIPLO's own known-object gate later. A listed star is not deleted:
it goes to `already_listed.csv` with the list(s) it is on, so a later run can check it on purpose (labelled as a
check of a known object) or the curiosities track can take it.

Lists read, per star (each with a second copy when the first does not answer; the copy used is recorded):
  1. NASA and published TESS lists through DIPLO (`transit.known.for_star`): TOI, CTOI, NASA confirmed planets
     (pscomppars) and T16 (Roth+2026). SPOC 2-minute TCEs are recorded but do not count as "listed" (NASA's
     automatic search logged a dip; that is not a published candidate).
  2. Gaia DR4, every candidate list: planet-like transits (vari_planetary_transit), eclipsing binaries
     (vari_eclipsing_binary), compact (dark heavy) companions (vari_compact_companion), and wobble planet or
     low-mass companion candidates (nss_masses with Gaia's exoplanet_candidate_hrd_proba or
     lowmass_candidate_hrd_proba above 0.5, the value written in Gaia's own documentation as a candidate).
     Copies: Heidelberg TAP, then ESA TAP. The small lists are cached once in the shared cache.
  3. VizieR (Harvard copy, then Strasbourg), one query a star for the KNOWN_CATALOGUES: TESS EB catalogue,
     TESS Ten Thousand, SuperWASP false positives and Gaia DR3 EBs (any row = listed); VSX, ASAS-SN, ZTF and ATLAS
     variables (listed only for eclipsing or planet-transit types; other types are notes). `--wide` also reads
     every VizieR catalogue near the star and counts tables whose title names planets, transits or eclipsing
     binaries (about 90 s a star, so off by default).
  4. SIMBAD (Strasbourg TAP, then Harvard TAP): object type planet (Pl, Pl?) or eclipsing binary (EB*, EB?).
  5. Gaia binary-star orbits (added 7 Dec 2026, finding F-0019: two curiosity follow-ups in a row, TTS-0221 and
     TTS-0227, were each settled by one Gaia orbit at the eclipse period): Gaia DR4 `nss_two_body_orbit` (every
     solution type; Heidelberg TAP, then ESA TAP, then the answers this tool saved earlier in the shared cache) and
     Gaia DR3's two-body orbits (VizieR I/357 tbo* tables, Harvard then Strasbourg, then ESA's gaiadr3 TAP). These
     go in the `known_binary` column with the orbit's period (and "same period as the signal" when the star list has
     a `period` within 1% of 1x, 2x or 1/2 of it). By default they are FLAGS ONLY: a planet can orbit a pair, so a
     planet hunt still searches the star. `--skip-binaries` (curiosity follow-ups and curiosity logging) counts a
     known binary as "listed", so the run is not spent re-identifying a known pair.

A list that could not be read on any copy makes that star's answer partly UNMEASURED: it is never treated as
"not listed". Such stars are hunted after the fully checked unlisted stars, and their status says which lists
were missing, so a survivor's novelty is re-checked before any claim.

    python3 tools/prefilter.py stars.csv --out searches/TTS-NNNN/data
    python3 tools/prefilter.py stars.csv --out searches/TTS-NNNN/data --skip-binaries   # curiosities
    # stars.csv needs a `tic` column; `ra`, `dec` (degrees) and `period` (days) are used when present.
    # Writes prefilter.csv (every star), to_hunt.csv (unlisted first), already_listed.csv, prefilter_sources.json.
"""
import argparse
import concurrent.futures as cf
import datetime
import io
import json
import os
import re
import sys

import requests

RADIUS_ARCSEC = 5.0          # about a quarter of a TESS pixel: a list entry this close is the same star for TESS
GAIA_PROBA = 0.5             # Gaia DR4 nss_masses candidate probability counted as "on Gaia's candidate list"
TIMEOUT = 90

GAIA_TAP = (('Heidelberg', 'https://gaia.ari.uni-heidelberg.de/tap/sync'),
            ('ESA', 'https://gea.esac.esa.int/tap-server/tap/sync'))
VIZIER = (('VizieR Harvard', 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'),
          ('VizieR Strasbourg', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'))
SIMBAD = (('SIMBAD Strasbourg', 'https://simbad.cds.unistra.fr/simbad/sim-tap/sync'),
          ('SIMBAD Harvard', 'https://simbad.harvard.edu/simbad/sim-tap/sync'))

# Gaia DR4 lists small enough to keep whole (source_id + period). Refreshed only if older than a year (fixed release).
GAIA_LISTS = {
    'gaia_dr4_transit': ("SELECT source_id, transit_period AS period FROM gaiadr4.vari_planetary_transit",
                         'Gaia DR4 transit candidate'),
    'gaia_dr4_compact': ("SELECT source_id, period FROM gaiadr4.vari_compact_companion",
                         'Gaia DR4 compact-companion candidate'),
    'gaia_dr4_wobble': ("SELECT source_id, m2, exoplanet_candidate_hrd_proba AS p_planet, "
                        "lowmass_candidate_hrd_proba AS p_lowmass FROM gaiadr4.nss_masses "
                        "WHERE exoplanet_candidate_hrd_proba > %g OR lowmass_candidate_hrd_proba > %g"
                        % (GAIA_PROBA, GAIA_PROBA),
                        'Gaia DR4 wobble planet/low-mass companion candidate'),
}

# Gaia DR3 two-body orbit tables on VizieR (catalogue I/357), table -> Gaia solution type. Any row = a known pair.
GAIA_DR3_ORBIT_TABLES = {
    'I/357/tbosb1': 'SB1', 'I/357/tbosb1c': 'SB1C', 'I/357/tbosb2': 'SB2', 'I/357/tbosb2c': 'SB2C',
    'I/357/tboeb': 'EclipsingBinary', 'I/357/tboes': 'EclipsingSpectro', 'I/357/tboasb1c': 'AstroSpectroSB1',
    'I/357/tbooc': 'Orbital', 'I/357/tbooac': 'OrbitalAlternative', 'I/357/tbooavc': 'OrbitalAlternativeValidated',
    'I/357/tbootsc': 'OrbitalTargetedSearch', 'I/357/tbootsvc': 'OrbitalTargetedSearchValidated',
}
SAME_PERIOD_TOL = 0.01       # a signal within 1% of 1x, 2x or 1/2 the orbit's period is "the same period"

# VizieR table titles that make a row there "already listed". Fixed once, before running on any hunt list.
LISTED_TITLE = re.compile(r'planet|transit|eclips|\bEBs?\b|\bTOIs?\b|exoplanet', re.I)
NOT_LISTED_TITLE = re.compile(r'nebula|unvetted|target list|input catalog|targets? (?:list|observed)|'
                              r'search(?:ed)? (?:sample|stars)|light ?curves? of all', re.I)
MISSION_NAME = re.compile(r'Transiting Exoplanet Survey Satellite', re.I)   # a mission name, not a list
SIMBAD_LISTED_TYPES = {'Pl', 'Pl?', 'EB*', 'EB?', 'EclBin', 'EclBin_Candidate', 'Planet', 'Planet_Candidate'}


class Unmeasured(Exception):
    """No copy of a list answered with something readable. Never means "not listed"."""


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


_FAILS = {}                  # copy name -> failures this run; a copy that failed DEAD_AFTER times is skipped
DEAD_AFTER = 2               # so one dead server costs two timeouts per run, not one per star


def _try_copies(copies, fn):
    """Call fn(url) on each copy in turn; return (result, copy name). Raise Unmeasured listing every failure."""
    errs = []
    for name, url in copies:
        if _FAILS.get(name, 0) >= DEAD_AFTER:
            errs.append(f'{name}: skipped, failed {DEAD_AFTER} times this run')
            continue
        try:
            out = fn(url)
            _FAILS[name] = 0
            return out, name
        except Exception as e:                      # any failure on one copy: try the next
            _FAILS[name] = _FAILS.get(name, 0) + 1
            errs.append(f'{name}: {type(e).__name__}: {str(e)[:100]}')
    raise Unmeasured('; '.join(errs))


def tap_csv(url, query, get=requests.post, timeout=TIMEOUT, need=()):
    """Run one ADQL query on a TAP service; return a pandas DataFrame. An error page, or an answer without the
    columns in `need`, raises."""
    import pandas as pd
    r = get(url, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': query}, timeout=timeout)
    if getattr(r, 'status_code', 200) != 200:
        raise ValueError(f'HTTP {r.status_code}')
    text = r.text
    if text.lstrip().startswith('<'):
        raise ValueError('not a CSV answer: ' + re.sub(r'\s+', ' ', text[:160]))
    df = pd.read_csv(io.StringIO(text))
    lost = [c for c in need if c not in df.columns]
    if lost:
        raise ValueError('answer lacks column(s) ' + ', '.join(lost))
    return df


# ---------------------------------------------------------------- Gaia DR4

def _cache_dir():
    base = os.environ.get('SHARED_DATA', '/mnt/project-files/shared-data')
    d = os.path.join(base, 'lists', 'gaia_dr4')
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return None


def gaia_list(name, post=requests.post, cache=True):
    """(DataFrame, source) for one of GAIA_LISTS, from the shared cache when there, else from a Gaia TAP copy."""
    import pandas as pd
    d = _cache_dir() if cache else None
    path = os.path.join(d, name + '.csv') if d else None
    if path and os.path.exists(path) and (datetime.datetime.now().timestamp() - os.path.getmtime(path)) < 365 * 86400:
        with open(path + '.source') as f:
            return pd.read_csv(path), f.read().strip()
    df, copy = _try_copies(GAIA_TAP, lambda url: tap_csv(url, GAIA_LISTS[name][0], post))
    if len(df) < 100:                       # every one of these lists has over 1,000 rows in DR4
        raise Unmeasured(f'{name}: only {len(df)} rows from {copy}')
    src = f'{copy} TAP, fetched {_now()}'
    if path:
        tmp = path + '.tmp'
        df.to_csv(tmp, index=False); os.replace(tmp, path)
        with open(path + '.source', 'w') as f:
            f.write(src)
    return df, src


_CONES = {}


def gaia_sources_near(ra, dec, radius=RADIUS_ARCSEC, post=requests.post):
    """(DataFrame of Gaia DR4 sources within radius, sorted by distance, copy name). Remembered for the run."""
    key = (round(ra, 7), round(dec, 7), radius, id(post))
    if key in _CONES:
        return _CONES[key]
    q = ("SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep "
         "FROM gaiadr4.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.7f))"
         % (ra, dec, ra, dec, radius / 3600.0))
    df, copy = _try_copies(GAIA_TAP, lambda url: tap_csv(url, q, post))
    _CONES[key] = (df.sort_values('sep').reset_index(drop=True), copy)
    return _CONES[key]


def gaia_ebs(source_ids, post=requests.post):
    """({source_id: period}, copy) for the ids that are in Gaia DR4 vari_eclipsing_binary (queried 400 at a time)."""
    ids = sorted({int(x) for x in source_ids})
    found, copies = {}, set()
    for i in range(0, len(ids), 400):
        chunk = ids[i:i + 400]
        q = ('SELECT source_id, frequency FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (%s)'
             % ', '.join(str(x) for x in chunk))
        df, copy = _try_copies(GAIA_TAP, lambda url: tap_csv(url, q, post))
        copies.add(copy)
        for s, f in zip(df['source_id'], df['frequency']):
            found[int(s)] = (1.0 / f) if f and f == f else float('nan')
    return found, '+'.join(sorted(copies)) or 'no query needed'


# ---------------------------------------------------------------- Gaia binary-star orbits

def _orbit_cache_path():
    d = _cache_dir()
    return os.path.join(d, 'nss_two_body_orbit_answers.json') if d else None


def _orbit_cache_load():
    path = _orbit_cache_path()
    if path and os.path.exists(path):
        try:
            with open(path) as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}
    return {}


def _orbit_cache_save(answers, copy):
    """Keep every DR4 orbit answer (found or not) so a later run can use it when both TAP copies are down."""
    path = _orbit_cache_path()
    if not path:
        return
    old = _orbit_cache_load()
    for sid, orbits in answers.items():
        old[str(sid)] = dict(orbits=orbits, copy=copy, fetched=_now())
    tmp = path + '.%d.tmp' % os.getpid()
    try:
        with open(tmp, 'w') as f:
            json.dump(old, f)
        os.replace(tmp, path)
    except OSError:
        pass


def gaia_dr4_orbits(source_ids, post=requests.post, cache=True):
    """({source_id: [(solution_type, period)]}, copy) from Gaia DR4 nss_two_body_orbit, 400 ids a query. When no TAP
    copy answers, ids answered before (shared cache) are used; any id still unanswered raises Unmeasured."""
    ids = sorted({int(x) for x in source_ids})
    found, copies = {i: [] for i in ids}, set()
    try:
        for i in range(0, len(ids), 400):
            chunk = ids[i:i + 400]
            q = ('SELECT source_id, solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (%s)'
                 % ', '.join(str(x) for x in chunk))
            df, copy = _try_copies(GAIA_TAP, lambda url: tap_csv(url, q, post, need=('source_id', 'solution_type', 'period')))
            copies.add(copy)
            for sid, typ, per in zip(df['source_id'], df['solution_type'], df['period']):
                found[int(sid)].append((str(typ).strip('"'), float(per) if per == per else float('nan')))
    except Unmeasured as e:
        saved = _orbit_cache_load() if cache else {}
        if ids and all(str(i) in saved for i in ids):
            return ({i: [tuple(o) for o in saved[str(i)]['orbits']] for i in ids},
                    'shared cache (answers saved by earlier runs; TAP down: %s)' % str(e)[:120])
        raise
    copy = '+'.join(sorted(copies)) or 'no query needed'
    if cache and ids:
        _orbit_cache_save(found, copy + ' TAP')
    return found, copy


def gaia_dr3_orbits(ra, dec, radius=RADIUS_ARCSEC, get=requests.get, post=requests.post):
    """([(solution_type, period)], copy) from Gaia DR3's two-body orbits within radius: VizieR I/357 (Harvard, then
    Strasbourg), then ESA's gaiadr3.nss_two_body_orbit TAP (the same DR3 table; Heidelberg serves only DR4)."""
    params = {'-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': radius, '-out.max': 5,
              '-source': ' '.join(GAIA_DR3_ORBIT_TABLES)}
    try:
        tables, copy = _vizier_query(params, get)
        out = []
        for name, cat, title, rows in tables:
            if name in GAIA_DR3_ORBIT_TABLES:
                for r in rows:
                    per = (r.get('Per') or '').strip()
                    out.append((GAIA_DR3_ORBIT_TABLES[name], float(per) if per else float('nan')))
        return out, copy
    except Unmeasured as e1:
        q = ("SELECT nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), "
             "CIRCLE('ICRS', %.7f, %.7f, %.7f))" % (ra, dec, radius / 3600.0))
        try:
            df, copy = _try_copies(GAIA_TAP[1:], lambda url: tap_csv(url, q, post, need=('nss_solution_type', 'period')))
        except Unmeasured as e2:
            raise Unmeasured(f'{e1}; {e2}')
        return [(str(t).strip('"'), float(p) if p == p else float('nan'))
                for t, p in zip(df['nss_solution_type'], df['period'])], copy + ' TAP (gaiadr3)'


def same_period(p_orbit, p_signal, tol=SAME_PERIOD_TOL):
    """True when the signal's period is within tol of 1x, 2x or 1/2 of the orbit's (an eclipsing pair shows two
    eclipses per orbit, so its dips can come every half orbit)."""
    try:
        p_orbit, p_signal = float(p_orbit), float(p_signal)
    except (TypeError, ValueError):
        return False
    if not (p_orbit > 0 and p_signal > 0):
        return False
    return any(abs(p_signal / (k * p_orbit) - 1) < tol for k in (1.0, 2.0, 0.5))


# ---------------------------------------------------------------- VizieR

def parse_vizier_all(text):
    """VizieR asu-tsv answer for every catalogue around a position -> list of (table name, catalogue title,
    table title, rows) for tables with at least one data row. Each #RESOURCE block starts with the catalogue's
    #Name/#Title, then one #Name/#Title per table, then that table's header, units and dashes lines and its rows.
    HTML (an error page) raises: an answer we cannot read is never "no catalogue"."""
    if text.lstrip().startswith('<'):
        raise ValueError('HTML, not a VizieR answer: ' + re.sub(r'\s+', ' ', text[:100]))
    out, cat_title, cur, after_resource = [], '', None, False
    for line in text.splitlines():
        if line.startswith('#RESOURCE'):
            cat_title, cur, after_resource = '', None, True
        elif line.startswith('#Name:'):
            name = line[6:].strip()
            if after_resource:
                cur, after_resource = None, False
            else:
                cur = dict(name=name, cat=cat_title, title='', head=None, body=False, rows=[])
                out.append(cur)
        elif line.startswith('#Title:'):
            if cur is None:
                cat_title = line[7:].strip()
            else:
                cur['title'] = line[7:].strip()
        elif line.startswith('#') or not line.strip() or cur is None:
            continue
        else:
            cells = [c.strip() for c in line.split('\t')]
            if cur['head'] is None:
                cur['head'] = cells
            elif not cur['body']:
                cur['body'] = set(line.replace('\t', '').replace(' ', '')) <= set('-')
            elif len(cells) == len(cur['head']):
                cur['rows'].append(dict(zip(cur['head'], cells)))
    return [(t['name'], t['cat'], t['title'], t['rows']) for t in out if t['rows']]


# Published lists of known eclipsing binaries, false positives and variables, read in ONE VizieR query per star
# (about half a second). Table name -> (label, type column or None). With no type column any row means "listed";
# with one, only eclipsing or transit types do (other variable types become notes).
KNOWN_CATALOGUES = {
    'J/ApJS/258/16/tess-ebs': ('TESS eclipsing binary catalogue (Prsa+2022)', None),
    'J/ApJS/279/50/table3': ('TESS Ten Thousand vetted eclipsing binary (Kostov+2025)', None),
    'J/MNRAS/488/4905/table2': ('SuperWASP transit false-positive catalogue (Schanche+2019)', None),
    'I/358/veb': ('Gaia DR3 eclipsing binary', None),
    'B/vsx/vsx': ('VSX', 'Type'),
    'II/366/catalog': ('ASAS-SN variable', 'Type'),
    'J/ApJS/249/18/table2': ('ZTF periodic variable (Chen+2020)', 'Type'),
    'J/AJ/156/241/table4': ('ATLAS variable (Heinze+2018)', 'Class'),
}
ECLIPSING_TYPES = {'E', 'EA', 'EB', 'EW', 'EP', 'EC', 'ED', 'ESD', 'EL', 'EA/RS', 'EB/RS', 'EW/RS',   # VSX, ASAS-SN, ZTF
                   'CBF', 'CBH', 'DBF', 'DBH'}                                                  # ATLAS close/detached binary


def _is_eclipsing(typ):
    return bool({t.strip(':').strip() for t in re.split(r'[|+]', typ)} & ECLIPSING_TYPES)


def _vizier_query(params, get):
    def one(url):
        r = get(url, params=params, timeout=TIMEOUT)
        if getattr(r, 'status_code', 200) != 200:
            raise ValueError(f'HTTP {r.status_code}')
        return parse_vizier_all(r.text)
    try:
        return _try_copies(VIZIER, one)
    except Unmeasured:                                   # a big answer sometimes breaks off: one more try
        return _try_copies(VIZIER, one)


def vizier_lists(ra, dec, radius=RADIUS_ARCSEC, get=requests.get, wide=False):
    """(listed reasons, notes, copy) from the KNOWN_CATALOGUES within radius. wide=True also reads EVERY VizieR
    catalogue there (about 90 s a star on 6 Dec 2026) and counts a table whose title names planets, transits or
    eclipsing binaries."""
    pos = {'-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': radius, '-out.max': 5}
    tables, copy = _vizier_query(dict(pos, **{'-source': ' '.join(KNOWN_CATALOGUES)}), get)
    listed, notes, seen = [], [], set()
    for name, cat, title, rows in tables:
        if name not in KNOWN_CATALOGUES:
            continue
        seen.add(name)
        label, tcol = KNOWN_CATALOGUES[name]
        for r in rows:
            if tcol is None:
                listed.append(label); break
            typ = (r.get(tcol) or '').strip()
            ident = (r.get('Name') or r.get('ASASSN-V') or r.get('ID') or r.get('ATOID') or '').strip()
            per = (r.get('Period') or r.get('Per') or r.get('fp-period') or r.get('ls-Pday') or '').strip()
            (listed if _is_eclipsing(typ) else notes).append(f'{label} {ident} [{typ}] P={per}')
    if wide:
        all_tables, copy2 = _vizier_query(pos, get)
        copy = copy if copy == copy2 else f'{copy}+{copy2}'
        for name, cat, title, rows in all_tables:
            if name in KNOWN_CATALOGUES or name in seen:
                continue
            both = MISSION_NAME.sub('', f'{cat} {title}')
            if LISTED_TITLE.search(both) and not NOT_LISTED_TITLE.search(both):
                listed.append(f'{name} ({cat or title})')
            elif re.search(r'variab', both, re.I):
                notes.append(f'{name} ({cat or title})')
    return listed, notes, copy


# ---------------------------------------------------------------- SIMBAD

def simbad_types(ra, dec, radius=RADIUS_ARCSEC, post=requests.post):
    """(list of (main_id, otype) within radius, copy)."""
    q = ("SELECT main_id, otype FROM basic WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.7f))"
         % (ra, dec, radius / 3600.0))
    df, copy = _try_copies(SIMBAD, lambda url: tap_csv(url, q, post, timeout=60))
    return [(str(a).strip(), str(b).strip()) for a, b in zip(df['main_id'], df['otype'])], copy


# ---------------------------------------------------------------- positions

def tic_positions(tics, get=requests.get, workers=4):
    """({tic: (ra, dec)}, copies used) from TIC 8.2 on VizieR (IV/39/tic82), Harvard copy then Strasbourg,
    one star per query (VizieR takes no list of TIC numbers). A star no copy answered for is left out."""
    def one(tic):
        def q(url):
            r = get(url, params={'-source': 'IV/39/tic82', 'TIC': str(int(tic)), '-out': 'TIC,RAJ2000,DEJ2000'},
                    timeout=TIMEOUT)
            if getattr(r, 'status_code', 200) != 200:
                raise ValueError(f'HTTP {r.status_code}')
            if r.text.lstrip().startswith('<'):
                raise ValueError('HTML answer')
            for line in r.text.splitlines():
                c = line.split('\t')
                if len(c) == 3 and c[0].strip() == str(int(tic)):
                    return float(c[1]), float(c[2])
            raise ValueError('TIC %d not in the answer' % tic)
        try:
            return tic, _try_copies(VIZIER, q)
        except Unmeasured:
            return tic, (None, None)
    out, used = {}, set()
    with cf.ThreadPoolExecutor(workers) as ex:
        for tic, (pos, copy) in ex.map(one, [int(t) for t in tics]):
            if pos is not None:
                out[tic] = pos; used.add(copy)
    return out, '+'.join(sorted(used)) or 'no copy answered'


# ---------------------------------------------------------------- one star

def check_star(tic, ra, dec, gaia, known_for_star=None, get=requests.get, post=requests.post, radius=RADIUS_ARCSEC,
               wide=False, period=None, skip_binaries=False):
    """Every list for one star. `gaia` = dict(transit=df, compact=df, wobble=df, ebs=dict or None) from prepare_gaia.
    Returns dict(tic, ra, dec, listed: list, notes: list, unmeasured: list, sources: dict)."""
    out = dict(tic=int(tic), ra=ra, dec=dec, listed=[], notes=[], unmeasured=[], sources={}, gaia_source_id='',
               binary=[])
    # 1. NASA + published TESS lists through DIPLO
    if known_for_star is None:
        out['unmeasured'].append('NASA/TOI/CTOI/T16 (DIPLO not importable)')
    else:
        try:
            k = known_for_star(int(tic))
            if k.get('names') is None:
                out['unmeasured'].append('NASA/TOI/CTOI/T16 (a list was unavailable)')
            else:
                out['listed'] += [str(n) for n in k['names']]
            if k.get('tce_periods'):
                out['notes'].append('SPOC 2-min TCE P=' + ','.join('%.4f' % p for p in k['tce_periods'][:5]))
            out['sources']['nasa'] = 'DIPLO known.for_star ' + json.dumps(k.get('fetched', {}), default=str)
        except Exception as e:
            out['unmeasured'].append(f'NASA/TOI/CTOI/T16 ({type(e).__name__}: {str(e)[:80]})')
    if ra is None or dec is None or ra != ra or dec != dec:
        out['unmeasured'].append('Gaia DR4, VizieR, SIMBAD (no position)')
        return out
    # 2. Gaia DR4 candidate lists
    try:
        near, copy = gaia_sources_near(ra, dec, radius, post)
        out['sources']['gaia_cone'] = copy
        if len(near):
            sid = int(near['source_id'].astype('int64').iloc[0]); out['gaia_source_id'] = str(sid)
            # zip, not iterrows: iterrows turns a row into floats and garbles 19-digit source ids
            for s, sep, gmag in zip(near['source_id'].astype('int64'), near['sep'], near['phot_g_mean_mag']):
                s = int(s)
                tag = '' if s == sid else f' (neighbour {s}, {sep:.1f}", G {gmag:.1f})'
                hits = []
                for key, label in (('transit', 'Gaia DR4 transit candidate'), ('compact', 'Gaia DR4 compact-companion candidate')):
                    df = gaia.get(key)
                    if df is not None:
                        m = df[df['source_id'] == s]
                        hits += [f'{label} P={p:.5g} d' for p in m['period']]
                wb = gaia.get('wobble')
                if wb is not None:
                    w = wb[wb['source_id'] == s]
                    for pp, pl in zip(w['p_planet'], w['p_lowmass']):
                        hits.append('Gaia DR4 wobble candidate (planet p=%.2f, low-mass p=%.2f)' % (pp, pl))
                ebs = gaia.get('ebs')
                if ebs is not None and s in ebs:
                    hits.append('Gaia DR4 eclipsing binary P=%.5g d' % ebs[s])
                for h in hits:
                    (out['listed'] if s == sid else out['notes']).append(h + tag)
        for key in ('transit', 'compact', 'wobble', 'ebs'):
            if gaia.get(key) is None:
                out['unmeasured'].append(f'Gaia DR4 {key} list')
    except Unmeasured as e:
        out['unmeasured'].append(f'Gaia DR4 ({str(e)[:160]})')
    # 3. VizieR, every catalogue
    try:
        listed, notes, copy = vizier_lists(ra, dec, radius, get, wide)
        out['listed'] += listed; out['notes'] += notes; out['sources']['vizier'] = copy
    except Unmeasured as e:
        out['unmeasured'].append(f'VizieR ({str(e)[:160]})')
    # 4. SIMBAD
    try:
        objs, copy = simbad_types(ra, dec, radius, post)
        out['sources']['simbad'] = copy
        for mid, ot in objs:
            if ot in SIMBAD_LISTED_TYPES:
                out['listed'].append(f'SIMBAD {mid} [{ot}]')
    except Unmeasured as e:
        out['unmeasured'].append(f'SIMBAD ({str(e)[:160]})')
    # 5. Gaia binary-star orbits (a flag; "listed" only with skip_binaries)
    def orbit_label(release, typ, per):
        lab = f'Gaia {release} {typ} orbit P={per:.5g} d'
        if period is not None and same_period(per, period):
            lab += ' (same period as the signal)'
        return lab
    missing = []
    orbits = gaia.get('orbits')
    if orbits is None:
        missing.append('Gaia DR4 orbits')
    elif out['gaia_source_id']:
        out['binary'] += [orbit_label('DR4', t, p) for t, p in orbits.get(int(out['gaia_source_id']), [])]
    try:
        o3, copy = gaia_dr3_orbits(ra, dec, radius, get, post)
        out['sources']['gaia_dr3_orbits'] = copy
        out['binary'] += [orbit_label('DR3', t, p) for t, p in o3]
    except Unmeasured as e:
        missing.append(f'Gaia DR3 orbits ({str(e)[:120]})')
    if skip_binaries:
        out['listed'] += out['binary']
        out['unmeasured'] += missing
    elif missing:
        out['notes'] += ['known-binary check not measured: ' + m for m in missing]
    return out


def prepare_gaia(post=requests.post, cache=True):
    """Load the whole small Gaia DR4 lists (None for a list no copy could give) and where each came from."""
    gaia, src = {}, {}
    for key, name in (('transit', 'gaia_dr4_transit'), ('compact', 'gaia_dr4_compact'), ('wobble', 'gaia_dr4_wobble')):
        try:
            gaia[key], src[name] = gaia_list(name, post, cache)
        except Unmeasured as e:
            gaia[key], src[name] = None, 'UNMEASURED ' + str(e)[:200]
    return gaia, src


def status_of(r):
    if r['listed']:
        return 'listed'
    return 'unlisted' if not r['unmeasured'] else 'unlisted, partly unmeasured'


def run(stars, known_for_star=None, get=requests.get, post=requests.post, workers=4, cache=True, wide=False,
        skip_binaries=False):
    """stars: DataFrame with tic (+ ra, dec, period when known). Returns (results DataFrame, sources dict)."""
    import pandas as pd
    _FAILS.clear(); _CONES.clear()
    stars = stars.copy()
    stars['tic'] = stars['tic'].astype(int)
    sources = {'run_utc': _now(), 'radius_arcsec': RADIUS_ARCSEC}
    if 'ra' not in stars or 'dec' not in stars or stars[['ra', 'dec']].isna().any().any():
        need = stars['tic'] if 'ra' not in stars else stars.loc[stars[['ra', 'dec']].isna().any(axis=1), 'tic']
        try:
            pos, copy = tic_positions(list(need), get)
            sources['tic_positions'] = copy + ' IV/39/tic82'
            for c in ('ra', 'dec'):
                if c not in stars:
                    stars[c] = float('nan')
            for i, t in stars['tic'].items():
                if t in pos and (stars.at[i, 'ra'] != stars.at[i, 'ra']):
                    stars.at[i, 'ra'], stars.at[i, 'dec'] = pos[t]
        except Unmeasured as e:
            sources['tic_positions'] = 'UNMEASURED ' + str(e)[:200]
            for c in ('ra', 'dec'):
                if c not in stars:
                    stars[c] = float('nan')
    gaia, gsrc = prepare_gaia(post, cache)
    sources.update(gsrc)
    # Gaia DR4 eclipsing binaries: one batch query for every Gaia source near every star
    near_ids = set()
    try:
        pos = [(ra, dec) for ra, dec in zip(stars['ra'], stars['dec']) if ra == ra and dec == dec]
        with cf.ThreadPoolExecutor(workers) as ex:
            for df, _ in ex.map(lambda p: gaia_sources_near(p[0], p[1], RADIUS_ARCSEC, post), pos):
                near_ids |= set(int(x) for x in df['source_id'])
        gaia['ebs'], sources['gaia_dr4_eclipsing_binary'] = gaia_ebs(near_ids, post)
    except Unmeasured as e:
        gaia['ebs'], sources['gaia_dr4_eclipsing_binary'] = None, 'UNMEASURED ' + str(e)[:200]
    try:
        gaia['orbits'], sources['gaia_dr4_orbits'] = gaia_dr4_orbits(near_ids, post, cache)
    except Unmeasured as e:
        gaia['orbits'], sources['gaia_dr4_orbits'] = None, 'UNMEASURED ' + str(e)[:200]
    sources['skip_binaries'] = skip_binaries
    periods = stars['period'] if 'period' in stars else [None] * len(stars)
    rows = []
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(check_star, t, ra, dec, gaia, known_for_star, get, post, RADIUS_ARCSEC, wide,
                          (None if p is None or p != p else p), skip_binaries)
                for t, ra, dec, p in zip(stars['tic'], stars['ra'], stars['dec'], periods)]
        for f in futs:
            rows.append(f.result())
    res = pd.DataFrame([dict(tic=r['tic'], status=status_of(r), listed_on=' | '.join(r['listed']),
                             notes=' | '.join(r['notes']), unmeasured=' | '.join(r['unmeasured']),
                             known_binary=' | '.join(r['binary']),
                             gaia_dr4_source_id=r['gaia_source_id'],
                             copies_used=json.dumps({k: v for k, v in r['sources'].items() if k != 'nasa'}))
                        for r in rows])
    keep = [c for c in stars.columns if c != 'tic']
    res = stars[['tic'] + keep].merge(res, on='tic', how='left')
    return res, sources


def write(res, sources, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    order = {'unlisted': 0, 'unlisted, partly unmeasured': 1, 'listed': 2}
    res = res.assign(_o=res['status'].map(order)).sort_values('_o', kind='stable').drop(columns='_o')
    res.to_csv(os.path.join(out_dir, 'prefilter.csv'), index=False)
    res[res['status'] != 'listed'].to_csv(os.path.join(out_dir, 'to_hunt.csv'), index=False)
    res[res['status'] == 'listed'].to_csv(os.path.join(out_dir, 'already_listed.csv'), index=False)
    with open(os.path.join(out_dir, 'prefilter_sources.json'), 'w') as f:
        json.dump(sources, f, indent=1, default=str)
    return res


def _known_for_star():
    try:
        from transit import known
        return known.for_star
    except Exception as e:                             # DIPLO missing: that list is unmeasured, never "not listed"
        print('prefilter: DIPLO not importable (%s); NASA/TOI/CTOI/T16 lists will be UNMEASURED' % e, file=sys.stderr)
        return None


def main(argv=None):
    import pandas as pd
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('stars', help='CSV with a tic column (ra, dec, period used when present)')
    ap.add_argument('--out', required=True, help='folder for prefilter.csv, to_hunt.csv, already_listed.csv')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--wide', action='store_true', help='also read every VizieR catalogue near each star (~90 s a star)')
    ap.add_argument('--skip-binaries', action='store_true',
                    help='count a Gaia DR3/DR4 binary-star orbit as "listed" (curiosities); default: flag only')
    a = ap.parse_args(argv)
    stars = pd.read_csv(a.stars)
    if 'tic' not in stars:
        for c in ('TIC', 'tic_id', 'TIC ID'):
            if c in stars:
                stars = stars.rename(columns={c: 'tic'}); break
    stars = stars[pd.to_numeric(stars['tic'], errors='coerce').notna()]
    res, sources = run(stars, _known_for_star(), workers=a.workers, wide=a.wide, skip_binaries=a.skip_binaries)
    sources['vizier_wide'] = a.wide
    res = write(res, sources, a.out)
    n = res['status'].value_counts().to_dict()
    print('prefilter: %d stars: %d unlisted, %d unlisted but partly unmeasured, %d already listed -> %s'
          % (len(res), n.get('unlisted', 0), n.get('unlisted, partly unmeasured', 0), n.get('listed', 0), a.out))
    nb = int((res['known_binary'].fillna('') != '').sum())
    print('  known binary (Gaia orbit): %d star(s)%s' % (nb, ', counted as listed' if a.skip_binaries else ', flagged only'))
    for k, v in sources.items():
        print('  %s: %s' % (k, v))


if __name__ == '__main__':
    main()
