"""Answer the day-one runner's own gaiadr4 ADQL queries from the DR4 bulk parquet files (cdn.gea.esac.esa.int),
for when both TAP mirrors are down (2 Dec 2026 release-day outage). Same release, same rows: it reads the
row groups whose source_id range can hold the wanted stars (HTTP range reads; method and region rule from the
hourly thread's hourly-searches/b6-inputs/dr4-bulk/rr.py). Only three query shapes are understood; anything else
raises Unmeasured so the caller falls back to TAP.
  1. SELECT source_id, c1, c2 FROM gaiadr4.T WHERE source_id IN (...)
  2. neighbours cone: SELECT a.source_id, p.phot_g_mean_mag FROM all_source_astrometry a LEFT JOIN
     all_source_photometry p ... CONTAINS(POINT(a.ra,a.dec), CIRCLE(ra, dec, r))
  3. (novelty) SELECT source_id FROM gaiadr4.T WHERE source_id IN (...)  -- same as 1
A cone is answered only if every level-12 HEALPix pixel the circle touches lies in files we read; otherwise
Unmeasured."""
import io, re, time, functools
import numpy as np, pandas as pd, requests
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc

BASE = 'https://cdn.gea.esac.esa.int/Gaia/gdr4/'
DIRS = {'all_source_astrometry': 'All-source/AllSourceAstrometry', 'all_source_photometry': 'All-source/AllSourcePhotometry',
        'all_source_rvs': 'All-source/AllSourceRvs', 'ap_xp': 'Astrophysical_parameters/ApXp',
        'vari_compact_companion': 'Variability/VariCompactCompanion', 'nss_two_body_orbit': 'Non-single_stars/NssTwoBodyOrbit',
        'nss_masses': 'Non-single_stars/NssMasses', 'dr3_neighbourhood': 'Cross_match/Dr3Neighbourhood',
        'bh_two_body_orbit': 'Performance_verification/BhTwoBodyOrbit',
        'gaia_exoplanet_candidates': 'Performance_verification/GaiaExoplanetCandidates',
        'nss_acceleration_astro': 'Non-single_stars/NssAccelerationAstro'}
B = '0123456789AB'
SPARSE = {'Variability/VariCompactCompanion': True, 'Non-single_stars/NssMasses': True, 'Non-single_stars/NssAccelerationAstro': True}
S = requests.Session()


class BulkUnavailable(Exception):
    pass


class HF(io.RawIOBase):
    def __init__(s, url, size):
        s.url = url; s.pos = 0; s.size = size
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, off, wh=0):
        s.pos = off if wh == 0 else (s.pos + off if wh == 1 else s.size + off); return s.pos
    def read(s, n=-1):
        if n < 0: n = s.size - s.pos
        if n == 0 or s.pos >= s.size: return b''
        end = min(s.pos + n, s.size) - 1
        for t in range(5):
            try:
                r = S.get(s.url, headers={'Range': f'bytes={s.pos}-{end}'}, timeout=120); r.raise_for_status(); break
            except Exception:
                if t == 4: raise
                time.sleep(2 * (t + 1))
        b = r.content
        if len(b) != end - s.pos + 1: raise IOError('short range read')
        s.pos += len(b); return b
    def readinto(s, b):
        d = s.read(len(b)); b[:len(d)] = d; return len(d)


@functools.lru_cache(None)
def files_by_region(d):
    txt = S.get(BASE + d + '/_data_file_sizes.txt', timeout=120); txt.raise_for_status()
    reg = {}
    for l in txt.text.splitlines():
        if 'parquet' not in l: continue
        f, n = l.split('\t')[0][2:], int(l.split('\t')[1])
        key = f.split('region=')[1].split('/')[0] if 'region=' in f else ''
        reg.setdefault(key, []).append((d + '/' + f, n))
    if not reg: raise BulkUnavailable(f'no bulk files for {d}')
    return reg


def region_of(hp12, reg):
    s = B[hp12 >> 24] + ''.join(str((hp12 >> 2 * (12 - k)) & 3) for k in range(1, 13))
    m = [r for r in reg if s.startswith(r)]
    if len(m) != 1: raise BulkUnavailable(f'region lookup for pixel {hp12}: {m}')
    return m[0]


@functools.lru_cache(maxsize=48)                      # bounded: an unbounded cache ran out of memory (2 Dec)
def pfile(path, size):
    return pq.ParquetFile(HF(BASE + path, size))


def read_ranges(d, ranges, cols, filt_col='source_id', filt_vals=None):
    """ranges: list of (lo, hi) inclusive source_id intervals. Rows of table dir d with source_id in any range
    (or, with filt_vals, rows in those source_id row groups whose filt_col is in filt_vals). cols None = all."""
    reg = files_by_region(d); out = []
    paths = set()
    if '' in reg:                                          # single-file table (no region partition)
        paths.update(reg[''])
    else:
        for lo, hi in ranges:
            for hp in {lo >> 35, hi >> 35}:
                try:
                    r = region_of(hp, reg)
                except BulkUnavailable:
                    if SPARSE.get(d): continue             # sparse table: no file for this sky region = no rows
                    raise
                for f in reg[r]: paths.add(f)
    for path, size in sorted(paths):
        pf = pfile(path, size); md = pf.metadata
        names = [n.lower() for n in pf.schema_arrow.names]
        if cols is None: cols = list(names)
        miss = [c for c in cols if c not in names]
        if miss: raise BulkUnavailable(f'{d} lacks columns {miss}')
        real = [pf.schema_arrow.names[names.index(c)] for c in cols]
        ci = names.index('source_id')
        for g in range(md.num_row_groups):
            st = md.row_group(g).column(ci).statistics
            if st is not None and st.has_min_max and not any(lo <= st.max and st.min <= hi for lo, hi in ranges):
                continue
            t = pf.read_row_group(g, columns=real)
            if filt_vals is not None:
                m = pc.is_in(t.column(real[cols.index(filt_col)]), value_set=pa.array(list(filt_vals), pa.int64()))
            else:
                sid = t.column(real[cols.index('source_id')])
                m = None
                for lo, hi in ranges:
                    k = pc.and_(pc.greater_equal(sid, lo), pc.less_equal(sid, hi))
                    m = k if m is None else pc.or_(m, k)
            t = t.filter(m)
            if t.num_rows:
                df = t.to_pandas(); df.columns = cols; out.append(df)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=cols)


IN_RE = re.compile(r'^SELECT (\*|source_id(?:, [a-z_0-9]+(?: AS [a-z_0-9]+)?)*) FROM gaiadr4\.([a-z_0-9]+) WHERE (source_id|dr3_source_id) IN \(([0-9,]+)\)$')
CONE_RE = re.compile(r"^SELECT a\.source_id, p\.phot_g_mean_mag FROM gaiadr4\.all_source_astrometry AS a LEFT JOIN "
                     r"gaiadr4\.all_source_photometry AS p ON p\.source_id = a\.source_id WHERE 1=CONTAINS\(POINT\('ICRS', a\.ra, a\.dec\), "
                     r"CIRCLE\('ICRS', ([-0-9.e]+), ([-0-9.e]+), ([-0-9.e]+)\)\)$")


def answer(adql):
    m = IN_RE.match(adql.strip())
    if m:
        tab, key = m.group(2), m.group(3)
        if tab not in DIRS: raise BulkUnavailable(f'no bulk mapping for {tab}')
        ids = [int(x) for x in m.group(4).split(',')]
        if m.group(1) == '*':
            cols, alias = None, None
        else:
            items = [c.strip() for c in m.group(1).split(',')]
            cols = [c.split(' AS ')[0] for c in items]; alias = [c.split(' AS ')[-1] for c in items]
        if key == 'source_id':
            df = read_ranges(DIRS[tab], [(i, i) for i in ids], cols)
            if cols is not None: df.columns = alias
            if cols is None or tab in ('dr3_neighbourhood', 'nss_two_body_orbit', 'nss_masses'):
                return df.reset_index(drop=True)                 # several rows per star are real here
            return df.drop_duplicates('source_id').reset_index(drop=True)
        # dr3_source_id lookup (dr3_neighbourhood is partitioned by DR4 source_id = same sky pixel within 60 mas)
        import healpy as hp
        pix = set()
        for i in ids:
            p = i >> 35; pix.add(p); pix.update(int(x) for x in hp.get_all_neighbours(4096, p, nest=True) if x >= 0)
        ranges = [(p << 35, ((p + 1) << 35) - 1) for p in pix]
        need = cols if cols is None or key in cols else cols + [key]
        df = read_ranges(DIRS[tab], ranges, need, filt_col=key, filt_vals=ids)
        if cols is not None: df = df[cols]; df.columns = alias
        return df.reset_index(drop=True)
    m = CONE_RE.match(adql.strip())
    if m:
        import healpy as hp
        ra, dec, r = map(float, m.groups())
        vec = hp.ang2vec(ra, dec, lonlat=True)
        pix = hp.query_disc(4096, vec, np.radians(r) * 1.5, inclusive=True, nest=True)   # level 12 = nside 4096
        ranges = [(int(p) << 35, ((int(p) + 1) << 35) - 1) for p in pix]
        a = read_ranges(DIRS['all_source_astrometry'], ranges, ['source_id', 'ra', 'dec'])
        sep = 3600 * np.degrees(np.arccos(np.clip(np.sin(np.radians(dec)) * np.sin(np.radians(a.dec.astype(float))) +
              np.cos(np.radians(dec)) * np.cos(np.radians(a.dec.astype(float))) * np.cos(np.radians(a.ra.astype(float) - ra)), -1, 1)))
        a = a[sep < r * 3600][['source_id']]
        if len(a):
            p = read_ranges(DIRS['all_source_photometry'], [(int(i), int(i)) for i in a.source_id], ['source_id', 'phot_g_mean_mag'])
            a = a.merge(p.drop_duplicates('source_id'), on='source_id', how='left')
        else:
            a['phot_g_mean_mag'] = []
        return a.reset_index(drop=True)
    raise BulkUnavailable('query shape not understood')
