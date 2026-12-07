"""Blind-test kit: read only what a blind test may see, seal the prediction, score it by a rule fixed in advance,
and keep a calibration log. The protocol in plain words is docs/BLIND_TESTS.md; this file is the machinery.

    python3 tools/blindkit.py fetch-dr4 <DR4 source_id> --test NAME --out DIR  # allowlisted DR4 tables, only once NAME is sealed on main
    python3 tools/blindkit.py resolve <DR3 source_id> --out DIR              # DR4 id, DR2 id, close neighbours (units shown)
    python3 tools/blindkit.py fetch-prior <DR3 source_id> --out DIR          # DR3 / DR2 / Hipparcos, names stripped
    python3 tools/blindkit.py seal STAGE1.md --test NAME [--note TEXT]       # hash it, append a row to SEALS.csv
    python3 tools/blindkit.py verify STAGE1.md                               # does the file still match its seal?
    python3 tools/blindkit.py proof NAME                                     # are NAME's seals on main, and since when?
    python3 tools/blindkit.py hashes DIR                                     # HASHES.txt for a multi-star set
    python3 tools/blindkit.py score predictions.json truth.json [--log TEST] # pre-registered scoring
    python3 tools/blindkit.py calibration                                    # Brier score and stated-vs-hit table

Why a reader that refuses things: on 2 Dec 2026 the "all tables for this star" query also pulled ESA's list of
exoplanet candidates (Performance_verification/GaiaExoplanetCandidates) and the Hipparcos rows carried an HD name and
a spectral type, so a test meant to be blind was not. Here every web address passes through `guard_url`, which has
a short allow-list and refuses everything else, and every read is written to `access_log.jsonl`.

Never reads or writes an answer key. Needs numpy, pandas and pyarrow for the DR4 bulk reader; the rest is standard library.
"""
import argparse, csv, datetime, gzip, hashlib, io, json, math, os, re, sys, time
import urllib.parse
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEALS = os.path.join(ROOT, 'docs', 'blind_tests', 'SEALS.csv')
CALIBRATION = os.path.join(ROOT, 'docs', 'blind_tests', 'CALIBRATION.csv')

CDN = 'https://cdn.gea.esac.esa.int/Gaia/'
DATALINK = 'https://gea.esac.esa.int/data-server/data'

# ---- what a blind test may open -------------------------------------------------------------------------------------
# DR4 bulk tables: our name -> folder under gdr4/. Only the tables a prediction can be checked against.
DR4_ALLOWED = {
    'nss_two_body_orbit': 'Non-single_stars/NssTwoBodyOrbit',
    'nss_multiple_orbits': 'Non-single_stars/NssMultipleOrbits',
    'nss_masses': 'Non-single_stars/NssMasses',
    'nss_acceleration_astro': 'Non-single_stars/NssAccelerationAstro',
    'all_source_astrometry': 'All-source/AllSourceAstrometry',
    'all_source_photometry': 'All-source/AllSourcePhotometry',
    'all_source_rvs': 'All-source/AllSourceRvs',
    'ap_xp': 'Astrophysical_parameters/ApXp',
    # an id cross-match only (DR3 number -> DR4 number): no names, no labels. Needed because ids can change between releases.
    'dr3_neighbourhood': 'Cross_match/Dr3Neighbourhood',
}
SPARSE = {'nss_masses', 'nss_acceleration_astro', 'nss_multiple_orbits'}   # no file for a sky region = no rows
DATALINK_ALLOWED = {'EPOCH_ASTROMETRY', 'EPOCH_PHOTOMETRY', 'EPOCH_RV'}
# Second source for the epoch data itself, used only when DataLink fails (5 Dec 2026: DataLink answered HTTP 500 while this
# copy served the same rows). Only epoch astrometry is in the bulk tree; the golden sample holds most, not all, stars.
EPOCH_BULK = {'EPOCH_ASTROMETRY': 'Golden_sample/EpochAstrometryGoldenSample'}
# Two copies of the Gaia archive's query service. Used for one fixed question only: the DR3 -> DR2 id cross-match
# (`dr2_neighbourhood`: ids, angular distance and magnitude difference; no names, no labels).
GAIA_TAPS = ('https://gaia.ari.uni-heidelberg.de/tap/sync', 'https://gea.esac.esa.int/tap-server/tap/sync')
_TAP_QUERY = re.compile(r'^select [a-z0-9_, ]+ from gaiadr3\.dr2_neighbourhood where dr3_source_id = \d+$')
# Pre-DR4 inputs: fall-backs for when ESA's TAP returns 429 or CDS is down.
DR3_SOURCE_DIR = 'gdr3/gaia_source/'                       # files named by level-8 HEALPix range: source_id >> 43
DR3_NSS_DIR = 'gdr3/Non-single_stars/nss_two_body_orbit/'
DR2_RV_DIR = 'gdr2/gaia_source_with_rv/csv/'               # files named by source_id range
HEASARC_CONE = 'https://heasarc.gsfc.nasa.gov/xamin/vo/cone'
HEASARC_TABLES = {'hipparcos', 'hipnewcat'}

# Never, in a blind test: ESA's candidate and verification lists, and anything else that is not on the lists above.
REFUSED_WORDS = ('performance_verification', 'exoplanetcandidates', 'exoplanet_candidates', 'bhtwobodyorbit',
                 'candidate', 'highlight', 'simbad', 'vizier', 'wikipedia', 'ads.harvard', 'arxiv')


class Blocked(Exception):
    """The blind-mode reader refused: the address or table is not on the allow-list."""


def check_table(name):
    key = str(name).strip().lower()
    for w in REFUSED_WORDS:
        if w in key.replace(' ', '_'):
            raise Blocked(f'table "{name}" is refused in a blind test (matches "{w}")')
    if key not in DR4_ALLOWED:
        raise Blocked(f'table "{name}" is not on the blind-test allow-list {sorted(DR4_ALLOWED)}')
    return key


def guard_url(url):
    """Every address the kit opens goes through here. Returns the url, or raises Blocked."""
    low = url.lower()
    for w in REFUSED_WORDS:
        if w in low:
            raise Blocked(f'refused (matches "{w}"): {url}')
    if url.startswith(CDN + 'gdr4/'):
        rest = url[len(CDN + 'gdr4/'):]
        if not any(rest.startswith(d + '/') for d in list(DR4_ALLOWED.values()) + list(EPOCH_BULK.values())):
            raise Blocked(f'DR4 folder not on the allow-list: {rest.split("/")[0]}/{rest.split("/")[1] if "/" in rest else ""}')
        return url
    if url.startswith(CDN + DR3_SOURCE_DIR) or url.startswith(CDN + DR3_NSS_DIR) or url.startswith(CDN + DR2_RV_DIR):
        return url
    if url.startswith(DATALINK):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        rt = (q.get('RETRIEVAL_TYPE') or [''])[0]
        if rt not in DATALINK_ALLOWED:
            raise Blocked(f'DataLink retrieval type "{rt}" is not on the allow-list {sorted(DATALINK_ALLOWED)}')
        return url
    if any(url.startswith(t + '?') for t in GAIA_TAPS):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        adql = ' '.join(((q.get('QUERY') or [''])[0]).lower().split())
        if not _TAP_QUERY.match(adql):
            raise Blocked(f'TAP query is not the dr2_neighbourhood id look-up: {adql[:80]}')
        return url
    if url.startswith(HEASARC_CONE):
        t = (urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get('table') or [''])[0]
        if t not in HEASARC_TABLES:
            raise Blocked(f'HEASARC table "{t}" is not on the allow-list {sorted(HEASARC_TABLES)}')
        return url
    raise Blocked(f'address is not on the blind-test allow-list: {url}')


# ---- names and ids out of pre-DR4 inputs ----------------------------------------------------------------------------
_ID_COLUMN = re.compile(r'(^|_)(name|names|desig|designation|hd|hip|hic|hr|bd|cd|cpd|gj|gl|sao|tyc|tyc1|tyc2|tyc3|ccdm|simbad|'
                        r'sptype|spect|spectral|spec_type|sp|otype|objtype|obj_type|ucac4|twomass|2mass|wise|hd_number|hip_number)(_|$)', re.I)
_ID_VALUE = re.compile(r'\b(HD|HIP|HR|BD|CD|CPD|GJ|GL|TYC|SAO|HIC|CCDM)[\s_-]?\d')


def strip_identifiers(rows, drop_source_id=False):
    """rows: list of dicts (or a pandas DataFrame). Drops every column that names the star or its spectral type (HD, HIP,
    Tycho, SIMBAD name, spectral type, ...) and any column whose text values contain a catalogue name. Returns (rows, dropped)."""
    if hasattr(rows, 'to_dict'):
        rows = rows.to_dict('records')
    if not rows:
        return [], []
    dropped = []
    for c in list(rows[0]):
        low = str(c).lower()
        if (drop_source_id and low in ('source_id', 'solution_id', 'dr3_source_id')) or _ID_COLUMN.search(low):
            dropped.append(c)
            continue
        if any(isinstance(r.get(c), str) and _ID_VALUE.search(r[c]) for r in rows):
            dropped.append(c)
    keep = [{k: v for k, v in r.items() if k not in dropped} for r in rows]
    return keep, dropped


# ---- the access log -------------------------------------------------------------------------------------------------
class Log:
    """One JSON line per read, so the report can list exactly what was opened."""
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.path = os.path.join(folder, 'access_log.jsonl')

    def add(self, what, **kw):
        rec = dict(utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), what=what, **kw)
        with open(self.path, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(rec) + '\n')


# ---- HTTP -----------------------------------------------------------------------------------------------------------
def _get(url, headers=None, stream=False, timeout=120, tries=4):
    import requests
    guard_url(url)
    for t in range(tries):
        try:
            r = requests.get(url, headers=headers or {}, stream=stream, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                raise IOError(f'HTTP {r.status_code}')
            r.raise_for_status()
            return r
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(2 * (t + 1))


class _RangeFile:
    """Seekable read-only file over HTTP range requests, for pyarrow."""
    def __init__(self, url, size):
        self.url, self.size, self.pos = url, size, 0
    def seekable(self): return True
    def readable(self): return True
    def writable(self): return False
    def tell(self): return self.pos
    def seek(self, off, wh=0):
        self.pos = off if wh == 0 else (self.pos + off if wh == 1 else self.size + off)
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.pos + n, self.size) - 1
        b = _get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}).content
        if len(b) != end - self.pos + 1: raise IOError('short range read')
        self.pos += len(b); return b
    def readinto(self, buf):
        d = self.read(len(buf)); buf[:len(d)] = d; return len(d)
    def close(self): pass
    closed = False


_HP = '0123456789AB'


def _dr4_files(folder):
    txt = _get(CDN + 'gdr4/' + folder + '/_data_file_sizes.txt').text
    reg = {}
    for line in txt.splitlines():
        if 'parquet' not in line: continue
        f, n = line.split('\t')[0][2:], int(line.split('\t')[1])
        reg.setdefault(f.split('region=')[1].split('/')[0] if 'region=' in f else '', []).append((folder + '/' + f, n))
    if not reg: raise IOError(f'no bulk files listed for {folder}')
    return reg


def _region(hp12, reg):
    s = _HP[hp12 >> 24] + ''.join(str((hp12 >> 2 * (12 - k)) & 3) for k in range(1, 13))
    m = [r for r in reg if s.startswith(r)]
    if len(m) != 1: raise LookupError(f'no region file for pixel {hp12}')
    return m[0]


def read_dr4(table, source_ids, log=None):
    """Rows of one allow-listed DR4 table for these DR4 source ids (HTTP range reads of ESA's Parquet files).
    Several rows per star are real in the NSS tables. For dr3_neighbourhood use `dr3_to_dr4` instead."""
    import pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    key = check_table(table)
    df = _read_folder(DR4_ALLOWED[key], source_ids, sparse=key in SPARSE)
    if log: log.add('dr4_table', table=key, ids=sorted({int(i) for i in source_ids}), rows=len(df), columns=list(df.columns))
    return df


def _read_folder(folder, source_ids, sparse=False):
    import pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    ids = sorted({int(i) for i in source_ids})
    reg = _dr4_files(folder)
    paths = set(reg['']) if '' in reg else set()
    if not paths:
        for i in ids:
            try:
                paths.update(reg[_region(i >> 35, reg)])
            except LookupError:
                if not sparse: raise
    out = []
    for path, size in sorted(paths):
        pf = pq.ParquetFile(_RangeFile(CDN + 'gdr4/' + path, size))
        md = pf.metadata
        names = pf.schema_arrow.names
        ci = [n.lower() for n in names].index('source_id')
        for g in range(md.num_row_groups):
            st = md.row_group(g).column(ci).statistics
            if st is not None and st.has_min_max and not any(st.min <= i <= st.max for i in ids):
                continue
            t = pf.read_row_group(g)
            t = t.filter(pc.is_in(t.column(names[ci]), value_set=pa.array(ids, pa.int64())))
            if t.num_rows: out.append(t.to_pandas())
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def epoch_astrometry_bulk(source_id, log=None):
    """DR4 epoch astrometry from ESA's bulk Parquet (the golden-sample folder): the same rows DataLink serves. A star that is
    not in the golden sample returns an empty table: that is *not measured*, never "no epochs"."""
    df = _read_folder(EPOCH_BULK['EPOCH_ASTROMETRY'], [source_id], sparse=True)
    if log: log.add('epoch_bulk', retrieval_type='EPOCH_ASTROMETRY', source=CDN + 'gdr4/' + EPOCH_BULK['EPOCH_ASTROMETRY'],
                    source_id=int(source_id), rows=len(df))
    return df


def dr3_to_dr4(dr3_id, log=None):
    """DR4 source id for a DR3 id, through DR4's own cross-match table (never assume the numbers are equal)."""
    import healpy as hp
    import pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    folder = DR4_ALLOWED['dr3_neighbourhood']
    reg = _dr4_files(folder)
    p = int(dr3_id) >> 35
    pix = {p} | {int(x) for x in hp.get_all_neighbours(4096, p, nest=True) if x >= 0}
    out = []
    files = {pf_ for q in pix for pf_ in reg[_region(q, reg)]}        # neighbouring pixels often share a file: read each once
    for path, size in sorted(files):
        pf = pq.ParquetFile(_RangeFile(CDN + 'gdr4/' + path, size))
        names = pf.schema_arrow.names
        low = [n.lower() for n in names]
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g)
            t = t.filter(pc.equal(t.column(names[low.index('dr3_source_id')]), int(dr3_id)))
            if t.num_rows: out.append(t.to_pandas())
    df = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    if log: log.add('dr3_neighbourhood', dr3_id=int(dr3_id), rows=len(df))
    return df


def datalink(source_id, retrieval_type, release='DR4', log=None):
    """Epoch data for one source from ESA DataLink (VOTable text)."""
    url = DATALINK + '?' + urllib.parse.urlencode(dict(RETRIEVAL_TYPE=retrieval_type, ID=f'Gaia {release} {int(source_id)}',
          RELEASE=f'Gaia {release}', FORMAT='votable', VALID_DATA='false', DATA_STRUCTURE='DATAMODEL_STANDARD'))   # 'INDIVIDUAL' is deprecated: ESA answers HTTP 500
    body = _get(url, timeout=300).content
    if not body.strip() or body.lstrip()[:5].lower() in (b'<!doc', b'<html'):
        raise IOError(f'DataLink {retrieval_type} for {source_id}: empty or an HTML page (not measured)')
    if log: log.add('datalink', retrieval_type=retrieval_type, release=release, source_id=int(source_id), bytes=len(body))
    return body


def dr2_neighbourhood(dr3_id, log=None):
    """Every DR2 source near a DR3 star, from Gaia's own cross-match (`gaiadr3.dr2_neighbourhood`), tried on each copy of
    the archive in turn. `angular_distance` in that table is in MILLIARCSECONDS (a 1.9 arcsec neighbour shows as 1920):
    each row here carries both units. Rows are sorted nearest first; the nearest is the usual DR2 id of the star itself,
    but check the list: a close companion can have a similar number. Raises IOError if every copy fails (not measured)."""
    import io as _io, pandas as pd
    adql = ('SELECT dr3_source_id,dr2_source_id,angular_distance,magnitude_difference FROM gaiadr3.dr2_neighbourhood '
            f'WHERE dr3_source_id = {int(dr3_id)}')
    errors = []
    for tap in GAIA_TAPS:
        url = tap + '?' + urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=adql))
        try:
            body = _get(url, timeout=60, tries=2).content
            if body.lstrip()[:1] == b'<':
                raise IOError('HTML page instead of CSV')
            df = pd.read_csv(_io.BytesIO(body), dtype={'dr3_source_id': 'int64', 'dr2_source_id': 'int64'})
        except Blocked:
            raise
        except Exception as e:
            errors.append(f'{tap}: {str(e)[:100]}')
            continue
        df = df.rename(columns={'angular_distance': 'angular_distance_mas'}).sort_values('angular_distance_mas')
        df['angular_distance_arcsec'] = df['angular_distance_mas'] / 1000.0
        rows = df[['dr2_source_id', 'angular_distance_mas', 'angular_distance_arcsec', 'magnitude_difference']].to_dict('records')
        if log: log.add('dr2_neighbourhood', dr3_id=int(dr3_id), source=tap, rows=len(rows), failed_copies=errors)
        return rows, tap
    raise IOError('dr2_neighbourhood not measured, every copy failed: ' + '; '.join(errors))


def resolve_ids(dr3_id, log=None):
    """All the id work in one place: the star's DR4 id, its DR2 id, and the DR2 neighbour list with units."""
    nb, tap = dr2_neighbourhood(dr3_id, log)
    dr4 = dr3_to_dr4(dr3_id, log)
    dr4_nb = []
    if len(dr4):
        d = dr4.rename(columns={'source_id': 'dr4_source_id', 'angular_distance': 'angular_distance_mas'})
        d = d.sort_values('angular_distance_mas')
        d['angular_distance_arcsec'] = d['angular_distance_mas'] / 1000.0
        keep = [c for c in ('dr4_source_id', 'angular_distance_mas', 'angular_distance_arcsec', 'magnitude_difference',
                            'probable_match') if c in d]
        dr4_nb = [{k: (bool(v) if k == 'probable_match' else v) for k, v in r.items()} for r in d[keep].to_dict('records')]
    dr4_ids = [int(r['dr4_source_id']) for r in dr4_nb if r.get('probable_match')]
    return dict(dr3_source_id=int(dr3_id), dr4_source_ids=dr4_ids, dr2_source_id=nb[0]['dr2_source_id'] if nb else None,
                dr2_neighbours=nb, dr4_neighbours=dr4_nb,
                units=dict(angular_distance_mas='milliarcseconds (as in both Gaia cross-match tables)',
                           angular_distance_arcsec='arcseconds', magnitude_difference='magnitudes (G), as given by Gaia'),
                source=tap,
                note='DR2: the nearest row is taken as the star itself; DR4: the row Gaia marks probable_match. '
                     'Every other row is a separate source at that distance: read it as a possible companion.')


# ---- pre-DR4 fall-backs ---------------------------------------------------------------------------------------------
def scan_csv_gz(stream, wanted, id_column='source_id'):
    """Rows whose id is in `wanted` from a gzip CSV stream (file object). Streams, so it never holds a whole file."""
    wanted = {int(w) for w in wanted}
    rows = []
    with gzip.open(stream, 'rt', encoding='utf-8', newline='') as fh:
        rd = csv.reader(l for l in fh if not l.startswith('#'))
        head = next(rd)
        k = head.index(id_column)
        for r in rd:
            if len(r) > k and r[k].isdigit() and int(r[k]) in wanted:
                rows.append(dict(zip(head, r)))
    return rows


def _listing(directory):
    txt = _get(CDN + directory + ('_MD5SUM.txt' if directory.startswith('gdr3') else 'MD5SUM.txt')).text
    if txt.lstrip().startswith('<'):
        raise IOError(f'no file list at {directory}')
    return [l.split()[-1] for l in txt.splitlines() if l.strip().endswith('.csv.gz')]


def dr3_gaia_source(dr3_id, log=None):
    """The DR3 gaia_source row, from ESA's bulk CSV (for when ESA TAP answers 429). Reads one file, streaming."""
    hp8 = int(dr3_id) >> 43
    for f in _listing(DR3_SOURCE_DIR):
        m = re.search(r'_(\d+)-(\d+)\.csv\.gz$', f)
        if m and int(m.group(1)) <= hp8 <= int(m.group(2)):
            r = _get(CDN + DR3_SOURCE_DIR + f, stream=True, timeout=600)
            rows = scan_csv_gz(r.raw, [dr3_id])
            if log: log.add('dr3_gaia_source', file=f, rows=len(rows))
            return rows
    raise LookupError('no DR3 file holds that id')


def dr3_nss_two_body(dr3_id, log=None):
    """The DR3 nss_two_body_orbit row (the whole table is a few files), from ESA's bulk CSV."""
    rows = []
    for f in _listing(DR3_NSS_DIR):
        r = _get(CDN + DR3_NSS_DIR + f, stream=True, timeout=600)
        rows += scan_csv_gz(r.raw, [dr3_id])
    if log: log.add('dr3_nss_two_body_orbit', rows=len(rows))
    return rows


def dr2_with_rv(dr2_id, log=None):
    for f in _listing(DR2_RV_DIR):
        m = re.search(r'_(\d+)_(\d+)\.csv\.gz$', f)
        if m and int(m.group(1)) <= int(dr2_id) <= int(m.group(2)):
            r = _get(CDN + DR2_RV_DIR + f, stream=True, timeout=600)
            rows = scan_csv_gz(r.raw, [dr2_id])
            if log: log.add('dr2_with_rv', file=f, rows=len(rows))
            return rows
    return []


def votable_rows(xml_bytes):
    """Minimal VOTable reader (standard library): list of dicts."""
    root = ET.fromstring(xml_bytes)
    ns = {'v': root.tag.split('}')[0][1:]} if root.tag.startswith('{') else {}
    q = (lambda t: f'.//v:{t}') if ns else (lambda t: f'.//{t}')
    names = [f.get('name') for f in root.findall(q('FIELD'), ns)]
    return [dict(zip(names, [td.text for td in tr.findall('v:TD' if ns else 'TD', ns)])) for tr in root.findall(q('TR'), ns)]


def hipparcos(ra, dec, radius_deg=0.01, table='hipparcos', log=None):
    """HEASARC copy of Hipparcos near a position (for when CDS VizieR is down). The caller must strip identifiers:
    this table prints HD numbers and spectral types."""
    url = HEASARC_CONE + '?' + urllib.parse.urlencode(dict(table=table, RA=ra, DEC=dec, SR=radius_deg))
    rows = votable_rows(_get(url).content)
    if log: log.add('hipparcos', table=table, rows=len(rows))
    return rows


# ---- sealing ---------------------------------------------------------------------------------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


SEAL_FIELDS = ['test', 'file', 'sha256', 'sealed_utc', 'note']


def _read_seals(path=None):
    path = path or SEALS
    if not os.path.exists(path): return []
    with open(path, newline='', encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


def seal(path, test, note='', seals=None, now=None):
    """Append (test, file, sha256, time) to the registry. Refuses a second seal of the same file name for the same test:
    a changed file is a new, visible row (new file name), never a quiet replacement."""
    seals = seals or SEALS
    name = os.path.basename(path)
    for r in _read_seals(seals):
        if r['test'] == test and r['file'] == name:
            raise ValueError(f'{test}/{name} is already sealed ({r["sha256"][:12]}); seal a new file name instead')
    row = dict(test=test, file=name, sha256=sha256_file(path), note=note,
               sealed_utc=(now or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%MZ'))
    new = not os.path.exists(seals)
    os.makedirs(os.path.dirname(seals), exist_ok=True)
    with open(seals, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, SEAL_FIELDS)
        if new: w.writeheader()
        w.writerow(row)
    return row


def verify(path, seals=None):
    """(ok, message). The file's current hash must equal the registered one."""
    name, h = os.path.basename(path), sha256_file(path)
    rows = [r for r in _read_seals(seals) if r['file'] == name]
    if not rows: return False, f'{name} has no seal in the registry'
    if any(r['sha256'] == h for r in rows): return True, f'{name} matches its seal ({h[:12]})'
    return False, f'{name} CHANGED since it was sealed (now {h[:12]}, sealed {rows[-1]["sha256"][:12]})'


def _git(*args):
    import subprocess
    r = subprocess.run(['git', '-C', ROOT, *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def seal_on_main(test, seals=None, ref='origin/main', fetch=True):
    """(ok, lines). Every seal of `test` must already be in docs/blind_tests/SEALS.csv on the main branch of the
    repository, not only in a local file (audit gap 6, 6 Dec 2026: two seals were written into the registry after the
    answers were opened). The time that counts is the first commit on main that holds the row, which GitHub writes when
    it merges, so it cannot be set by whoever ran the test. fetch: refresh `ref` from GitHub first (best effort)."""
    rows = [r for r in _read_seals(seals) if r['test'] == test]
    if not rows:
        return False, [f'{test} has no seal in the registry: seal the prediction first (blindkit.py seal ... --test {test})']
    if fetch:
        _git('fetch', '-q', 'origin', ref.split('/', 1)[-1])
    rel = os.path.relpath(seals or SEALS, ROOT)
    commits = (_git('log', '--first-parent', '--reverse', '--format=%H %cI %cn', ref, '--', rel) or '').split('\n')
    ok, lines = True, []
    if (_git('rev-parse', '--is-shallow-repository') or '').strip() == 'true':
        lines.append('(shallow copy of the repository: a seal older than its oldest commit shows that commit\'s time)')
    for r in rows:
        first = None
        for c in filter(None, commits):
            sha, when, who = c.split(' ', 2)
            if r['sha256'] in (_git('show', f'{sha}:{rel}') or ''):
                first = (sha, when, who); break
        if first:
            lines.append(f"{r['file']} ({r['sha256'][:12]}): on {ref} since {first[1]} (commit {first[0][:9]} by {first[2]})")
        else:
            ok = False
            lines.append(f"{r['file']} ({r['sha256'][:12]}): NOT on {ref} yet. Push SEALS.csv and let its pull request merge, "
                         f"then post the hash in the chat, before anything with the answers is opened.")
    return ok, lines


def write_hashes(folder, out='HASHES.txt'):
    """sha256sum-style list of every file under `folder` (relative paths, sorted), for a multi-star set. Skips the output
    file itself. The answer key is hashed like any other file; its contents are never read here beyond the hash."""
    lines = []
    for dp, dn, fn in os.walk(folder):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, folder)
            if rel != out:
                lines.append(f'{sha256_file(p)}  {rel}')
    lines.sort(key=lambda l: l.split('  ', 1)[1])
    with open(os.path.join(folder, out), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    return len(lines)


# ---- pre-registered scoring ------------------------------------------------------------------------------------------
NEAR_FRACTION = 0.10      # a miss within 10% of the nearest edge of the range is "near" ...
NEAR_SIGMAS = 1.0         # ... or within this many DR4 errors of it. Fixed here; change it only with a new version of this file.
# A prediction may set its own tighter "near_fraction" (for a period measured to 0.01%, 10% is far too generous); it is sealed with the rest.


def validate_predictions(preds):
    """Every prediction must say what it is, how sure we are, and which DR4 column will decide it. Returns problems."""
    bad, seen = [], set()
    for i, p in enumerate(preds):
        w = f'prediction {p.get("id", i)}'
        if not p.get('id') or p['id'] in seen: bad.append(f'{w}: needs a unique id')
        seen.add(p.get('id'))
        if not str(p.get('dr4_column', '')).strip(): bad.append(f'{w}: names no DR4 column to be checked against')
        pr = p.get('p')
        if not isinstance(pr, (int, float)) or not 0 < pr < 1: bad.append(f'{w}: p must be a probability strictly between 0 and 1')
        if p.get('kind') == 'interval':
            lo, hi = p.get('lo'), p.get('hi')
            if not all(isinstance(x, (int, float)) for x in (lo, hi)) or not lo < hi: bad.append(f'{w}: needs numbers lo < hi')
        elif p.get('kind') == 'event':
            if 'expected' not in p: bad.append(f'{w}: needs "expected"')
        else:
            bad.append(f'{w}: kind must be "interval" or "event"')
    return bad


def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def score_one(pred, truth):
    """Outcome of one prediction against the DR4 value. truth: {"value": ..., "sigma": ...} or None.
    Interval: hit = inside [lo, hi]; near = outside by no more than 1 DR4 sigma or 10% of the nearest edge; miss otherwise.
    Event: hit if the value equals `expected`, else miss. No DR4 value (or not a number) = unmeasured, never a hit or a miss."""
    if not truth or truth.get('value') is None:
        return 'unmeasured'
    if pred['kind'] == 'event':
        return 'hit' if truth['value'] == pred['expected'] else 'miss'
    v = _num(truth['value'])
    if v is None: return 'unmeasured'
    lo, hi = pred['lo'], pred['hi']
    if lo <= v <= hi: return 'hit'
    edge = lo if v < lo else hi
    gap = abs(v - edge)
    sig = _num(truth.get('sigma'))
    if gap <= pred.get('near_fraction', NEAR_FRACTION) * abs(edge) or (sig is not None and gap <= NEAR_SIGMAS * sig):
        return 'near'
    return 'miss'


def score(preds, truths):
    bad = validate_predictions(preds)
    if bad: raise ValueError('; '.join(bad))
    res = []
    for p in preds:
        o = score_one(p, truths.get(p['id']))
        res.append(dict(id=p['id'], p=p['p'], outcome=o, brier_o=None if o == 'unmeasured' else (1 if o == 'hit' else 0),
                        dr4_column=p['dr4_column'], claim=p.get('claim', '')))
    return res


def brier(rows):
    """Mean of (stated p - outcome)^2 over scored rows (hit = 1; near, miss = 0). 0.25 is what always saying 50% gets."""
    r = [(float(x['p'] if 'p' in x else x['stated_p']) - int(x['brier_o'])) ** 2 for x in rows if str(x.get('brier_o', '')) in ('0', '1')]
    return (sum(r) / len(r), len(r)) if r else (None, 0)


def wilson(k, n, z=1.96):
    """95% range for k of n (project rule: quote it for any fraction from fewer than about 200 trials)."""
    if n == 0: return (0.0, 1.0)
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def log_results(test, results, date=None, path=None):
    path = path or CALIBRATION
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, ['test', 'date', 'id', 'stated_p', 'outcome', 'brier_o', 'dr4_column'])
        if new: w.writeheader()
        for r in results:
            if r['outcome'] == 'unmeasured': continue
            w.writerow(dict(test=test, date=date or datetime.date.today().isoformat(), id=r['id'], stated_p=r['p'],
                            outcome=r['outcome'], brier_o=r['brier_o'], dr4_column=r['dr4_column']))


def calibration_table(path=None):
    path = path or CALIBRATION
    if not os.path.exists(path): return []
    with open(path, newline='', encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh))
    bins = [('stated under 50%', 0, .5), ('stated 50-80%', .5, .8), ('stated over 80%', .8, 1.01)]
    out = []
    for name, lo, hi in bins:
        sel = [r for r in rows if lo <= float(r['stated_p']) < hi]
        k = sum(int(r['brier_o']) for r in sel)
        out.append(dict(bin=name, n=len(sel), stated=(sum(float(r['stated_p']) for r in sel) / len(sel)) if sel else None,
                        hit_rate=(k / len(sel)) if sel else None, range95=wilson(k, len(sel)) if sel else None))
    return out


def _fetch_epoch(source_id, rt, out, how, log):
    """Epoch data for one star. DataLink first; if it fails, ESA bulk Parquet for EPOCH_ASTROMETRY only (the same rows).
    Which source answered is written to the access log and to epoch_source.json. Both failing = not measured."""
    used, errors = None, []
    if how in ('auto', 'datalink'):
        try:
            body = datalink(source_id, rt, 'DR4', log)
            open(os.path.join(out, f'dr4_{rt.lower()}.xml'), 'wb').write(body)
            used = 'ESA DataLink'
            print(f'{rt}: {len(body)} bytes (DataLink)')
        except Blocked:
            raise
        except Exception as e:
            errors.append(f'DataLink: {str(e)[:120]}')
    if used is None and how in ('auto', 'bulk') and rt in EPOCH_BULK:
        try:
            df = epoch_astrometry_bulk(source_id, log)
            if len(df):
                df.to_csv(os.path.join(out, f'dr4_{rt.lower()}_bulk.csv'), index=False)
                used = 'ESA bulk Parquet ' + EPOCH_BULK[rt]
                print(f'{rt}: {len(df)} row(s) (bulk Parquet; DataLink failed: {errors[0] if errors else "not asked"})')
            else:
                errors.append('bulk Parquet: star not in the golden sample')
        except Blocked:
            raise
        except Exception as e:
            errors.append(f'bulk Parquet: {str(e)[:120]}')
    path = os.path.join(out, 'epoch_source.json')
    rec = json.load(open(path)) if os.path.exists(path) else {}
    rec[rt] = dict(source=used or 'NOT MEASURED', failures=errors)
    json.dump(rec, open(path, 'w'), indent=1)
    if used is None:
        print(f'{rt}: NOT MEASURED ({"; ".join(errors)})')
    else:
        log.add('epoch_source', retrieval_type=rt, source=used, failures=errors)


# ---- command line ----------------------------------------------------------------------------------------------------
def _main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('fetch-dr4'); s.add_argument('source_id', type=int); s.add_argument('--out', required=True)
    s.add_argument('--test', required=True, help='the blind test this is for: its seals must already be on main')
    s.add_argument('--tables', nargs='*', default=[t for t in DR4_ALLOWED if t != 'dr3_neighbourhood'])
    s.add_argument('--epoch', nargs='*', default=[], help='DataLink types: EPOCH_ASTROMETRY EPOCH_PHOTOMETRY EPOCH_RV')
    s.add_argument('--epoch-source', choices=['auto', 'datalink', 'bulk'], default='auto',
                   help='auto: DataLink first, then (EPOCH_ASTROMETRY only) ESA bulk Parquet; the source used is logged')
    s = sub.add_parser('resolve'); s.add_argument('dr3_id', type=int); s.add_argument('--out', required=True)
    s = sub.add_parser('fetch-prior'); s.add_argument('dr3_id', type=int); s.add_argument('--out', required=True)
    s.add_argument('--dr2-id', type=int, help='DR2 id, to override the one found through dr2_neighbourhood')
    s = sub.add_parser('seal'); s.add_argument('file'); s.add_argument('--test', required=True); s.add_argument('--note', default='')
    s = sub.add_parser('verify'); s.add_argument('file')
    s = sub.add_parser('hashes'); s.add_argument('folder')
    s = sub.add_parser('score'); s.add_argument('predictions'); s.add_argument('truth'); s.add_argument('--log', metavar='TEST')
    s = sub.add_parser('proof'); s.add_argument('test')
    sub.add_parser('calibration')
    a = ap.parse_args(argv)

    if a.cmd in ('fetch-dr4', 'proof') or (a.cmd == 'score' and a.log):
        ok, lines = seal_on_main(a.test if a.cmd != 'score' else a.log)
        print('\n'.join(lines))
        if not ok:
            print('Refused: a blind test opens its answers only after its seal is on main (docs/BLIND_TESTS.md).')
            sys.exit(2)
        if a.cmd == 'proof':
            return
    if a.cmd == 'fetch-dr4':
        log = Log(a.out)
        for t in a.tables:
            df = read_dr4(t, [a.source_id], log)
            df.to_csv(os.path.join(a.out, f'dr4_{check_table(t)}.csv'), index=False)
            print(f'{t}: {len(df)} row(s)')
        for rt in a.epoch:
            _fetch_epoch(a.source_id, rt, a.out, a.epoch_source, log)
    elif a.cmd == 'resolve':
        log = Log(a.out)
        r = resolve_ids(a.dr3_id, log)
        json.dump(r, open(os.path.join(a.out, 'resolve.json'), 'w'), indent=1)
        print(f'DR3 {r["dr3_source_id"]}: DR4 id(s) {r["dr4_source_ids"] or "none found"}; DR2 id {r["dr2_source_id"]} (source: {r["source"]})')
        print('DR2 neighbours (angular_distance_mas is MILLIARCSECONDS; arcsec = mas / 1000):')
        for n in r['dr2_neighbours']:
            print(f'  {n["dr2_source_id"]}  {n["angular_distance_mas"]:>10.1f} mas = {n["angular_distance_arcsec"]:7.3f} arcsec  dmag {n["magnitude_difference"]:+.2f}')
        print('DR4 neighbours (same units):')
        for n in r['dr4_neighbours']:
            print(f'  {n["dr4_source_id"]}  {n["angular_distance_mas"]:>10.1f} mas = {n["angular_distance_arcsec"]:7.3f} arcsec  '
                  f'dmag {n.get("magnitude_difference", float("nan")):+.2f}  {"<- this star" if n.get("probable_match") else ""}')
    elif a.cmd == 'fetch-prior':
        os.makedirs(a.out, exist_ok=True)
        log = Log(a.out)
        src = dr3_gaia_source(a.dr3_id, log)
        dr2_id = a.dr2_id
        if not dr2_id:
            nb, _ = dr2_neighbourhood(a.dr3_id, log)
            dr2_id = nb[0]['dr2_source_id'] if nb else None
            print('DR2 id from dr2_neighbourhood (nearest of %d; distances in mas): %s' % (len(nb), dr2_id))
        for name, rows in (('dr3_gaia_source', src), ('dr3_nss_two_body_orbit', dr3_nss_two_body(a.dr3_id, log)),
                           ('dr2_with_rv', (dr2_with_rv(dr2_id, log) if dr2_id else []))):
            rows, dropped = strip_identifiers(rows)
            json.dump(rows, open(os.path.join(a.out, name + '.json'), 'w'), indent=1)
            print(f'{name}: {len(rows)} row(s); dropped columns: {dropped or "none"}')
        if src:
            hip, dropped = strip_identifiers(hipparcos(float(src[0]['ra']), float(src[0]['dec']), 0.01, log=log))
            json.dump(hip, open(os.path.join(a.out, 'hipparcos.json'), 'w'), indent=1)
            print(f'hipparcos: {len(hip)} row(s); dropped columns: {dropped}')
    elif a.cmd == 'seal':
        row = seal(a.file, a.test, a.note)
        print('Sealed. Post this line in the chat BEFORE the go-ahead, and commit docs/blind_tests/SEALS.csv:')
        print(f'  {row["sha256"]}  {row["file"]}  ({row["test"]}, {row["sealed_utc"]} UTC)')
    elif a.cmd == 'verify':
        ok, msg = verify(a.file); print(msg); sys.exit(0 if ok else 1)
    elif a.cmd == 'hashes':
        print(f'{write_hashes(a.folder)} files hashed into {a.folder}/HASHES.txt')
    elif a.cmd == 'score':
        res = score(json.load(open(a.predictions)), json.load(open(a.truth)))
        for r in res: print(f'{r["id"]:>8}  {r["outcome"]:<10} stated {r["p"]:.0%}  {r["dr4_column"]}')
        n = {k: sum(r['outcome'] == k for r in res) for k in ('hit', 'near', 'miss', 'unmeasured')}
        b, m = brier(res)
        print(f'hit {n["hit"]}, near {n["near"]}, miss {n["miss"]}, unmeasured {n["unmeasured"]}; Brier {b if b is None else round(b, 3)} over {m}')
        if a.log: log_results(a.log, res); print(f'logged to {CALIBRATION}')
    elif a.cmd == 'calibration':
        with open(CALIBRATION, newline='', encoding='utf-8') as fh:
            b, m = brier(list(csv.DictReader(fh)))
        print(f'Brier {b if b is None else round(b, 3)} over {m} stated probabilities (always saying 50% scores 0.25)')
        for r in calibration_table():
            if r['n']: print(f'{r["bin"]:<18} n={r["n"]:>3}  stated {r["stated"]:.0%}  hit rate {r["hit_rate"]:.0%}  95% range {r["range95"][0]:.0%}-{r["range95"][1]:.0%}')


if __name__ == '__main__':
    try:
        _main()
    except Blocked as e:
        sys.exit(f'REFUSED (blind-test rule): {e}')
