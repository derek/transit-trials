"""Has anyone written about this star? A scripted literature look-up (test `novelty.literature`, information only).

In plain words: before a case first calls anything new, look the star up where astronomers publish. This
module does the scripted part of PROCESS_GUIDE lesson 35 and SHARING step 1:

  1. SIMBAD (Harvard copy): every other name of the star (HD, TYC, 2MASS, Gaia, survey ids, ...) and the
     papers SIMBAD links to it.
  2. ADS full text: every paper whose text or tables mention the bare TIC number or any of those names
     (needs the personal key in the environment variable ADS_API_TOKEN; never written anywhere).
  3. VizieR (Harvard copy): a cone of RADIUS_ARCSEC round the star in each catalogue of CATALOGUES
     (eclipsing-binary, variable-star and TESS candidate tables). The all-catalogue cone is tried too; on the
     Harvard copy it usually times out, and is then recorded as not measured.
  4. VSX (lccache.vsx_cone): known variable stars at the star's position.

It can only find reasons a claim is *not* new. "Nothing found", or any source that did not answer, is
unmeasured: never evidence that a find is new. A hit is a pointer to read, not a conclusion: the bare TIC
number can appear in a table about something else, and only a person (or a model) who read the source can
write the case page's `says:` line. So this module never edits case.yaml; `compare()` lists what the page
has, what the look-up found that the page lacks, and what the page cites that the look-up missed.

    import literature as lit
    res = lit.lookup(300560295)                     # dict, JSON-serialisable
    print(lit.summary(res, lit.compare(res, case_items)))

Command line (writes literature_lookup.json and provenance.json):
    python3 tools/literature.py 300560295 --case cases/TTC-0006 --out cases/TTC-0006/literature
"""
import datetime, json, os, re, sys, time

import requests

ADS_URL = 'https://api.adsabs.harvard.edu/v1/search/query'
SIMBAD_TAP = 'https://simbad.harvard.edu/simbad/sim-tap/sync'      # the Strasbourg host was down 26-28 Nov 2026
VIZIER_ASU = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
RADIUS_ARCSEC = 5.0          # catalogue cone round the star: TESS pixels are 21", but a catalogue row is one star
ADS_ROWS = 200
TIMEOUT = 90

# Catalogue tables searched by position. Titles are read back from VizieR on every run (never typed here).
CATALOGUES = [
    'J/ApJS/258/16',     # TESS eclipsing binaries (Prsa+ 2022)
    'J/ApJS/279/50',     # TESS Ten Thousand eclipsing binaries (Kostov+ 2025)
    'J/A+A/652/A120',    # TESS OBA-type eclipsing binaries (IJspeert+ 2021)
    'J/A+A/685/A62',     # eclipsing binary parameters (IJspeert+ 2024)
    'J/ApJ/912/123',     # TESS EBs in the southern hemisphere (Justesen+ 2021)
    'J/A+A/664/A96',     # multiply eclipsing candidates from TESS (Zasche+ 2022)
    'J/MNRAS/499/4011',  # new periodic signals in TESS (Chakraborty+ 2020)
    'J/AJ/167/203',      # DTARPS-S candidates (Melton+ 2024)
    'J/ApJS/268/4',      # TESS 2-min variability (Fetherolf+ 2023)
    'I/358/veb',         # Gaia DR3 eclipsing binaries
    'I/358/vclassre',    # Gaia DR3 variability classes
    'II/366',            # ASAS-SN variable stars
    'J/AJ/156/241',      # ATLAS variable stars
    'J/ApJS/249/18',     # ZTF periodic variables
    'J/ApJS/237/28',     # WISE periodic variables
    'B/vsx',             # AAVSO VSX
    'B/gcvs',            # General Catalogue of Variable Stars
]


ADS_TOO_BROAD = 100   # a star's name in more papers than this is matching other text ('SAO 249206' -> 14,662 papers)


class Unavailable(RuntimeError):
    """A source did not answer (outage, timeout, error page, missing key): the look-up is unmeasured there."""


class TooBroad(Unavailable):
    """A name that matches far too many papers (it is read as ordinary words): its hits are not counted."""


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _request(method, url, tries=3, **kw):
    last = None
    for k in range(tries):
        try:
            r = requests.request(method, url, timeout=kw.pop('timeout', TIMEOUT), **kw)
            if r.status_code == 200:
                return r
            last = f'HTTP {r.status_code}'
            if r.status_code < 500 and r.status_code != 429:
                break
        except requests.RequestException as e:
            last = type(e).__name__
        time.sleep(2 * (k + 1))
    raise Unavailable(f'{url.split("/")[2]}: {last}')


def ads_url(bibcode):
    """Case-page link for an ADS bibcode (the build wants & written %26, ending /abstract)."""
    return 'https://ui.adsabs.harvard.edu/abs/%s/abstract' % bibcode.replace('&', '%26')


# ---------------------------------------------------------------- sources (each raises Unavailable)
def simbad_names(tic):
    """Every SIMBAD identifier of the star, or [] if SIMBAD does not know it (a real 'no')."""
    q = "SELECT i2.id FROM ident AS i1 JOIN ident AS i2 ON i1.oidref=i2.oidref WHERE i1.id='TIC %d'" % int(tic)
    return [re.sub(r'\s+', ' ', x).strip() for x in _simbad(q)]


def simbad_refs(tic):
    """Bibcodes SIMBAD links to the star (may be [] for a real 'none')."""
    q = ("SELECT r.bibcode FROM ident AS i JOIN has_ref AS h ON h.oidref=i.oidref JOIN ref AS r ON r.oidbib=h.oidbibref "
         "WHERE i.id='TIC %d'" % int(tic))
    return _simbad(q)


def _simbad(q):
    r = _request('POST', SIMBAD_TAP, data=dict(request='doQuery', lang='adql', format='csv', query=q))
    t = r.text.strip()
    if t.startswith('<') or not t:                 # an HTML or VOTable error page is an outage, not 'no rows'
        raise Unavailable('SIMBAD returned an error page')
    lines = t.splitlines()
    return [l.strip().strip('"') for l in lines[1:] if l.strip()]


def ads_search(term, token=None):
    """ADS full-text search for one exact phrase. Returns [dict(bibcode, title, year, first_author, pub, doctype)]."""
    token = token or os.environ.get('ADS_API_TOKEN')
    if not token:
        raise Unavailable('ADS: no ADS_API_TOKEN in the environment')
    r = _request('GET', ADS_URL, headers={'Authorization': 'Bearer ' + token},
                 params=dict(q='full:"%s"' % term, fl='bibcode,title,year,author,pub,doctype', rows=ADS_ROWS))
    try:
        resp = r.json()['response']
        docs, n = resp['docs'], int(resp.get('numFound', len(resp['docs'])))
    except Exception:
        raise Unavailable('ADS: unreadable answer')
    if n > ADS_TOO_BROAD:
        raise TooBroad(f'ADS: {n} papers match full:"{term}"; the name is too common a phrase to mean this star')
    return [dict(bibcode=d['bibcode'], title=(d.get('title') or [''])[0], year=d.get('year'),
                 first_author=(d.get('author') or [''])[0], pub=d.get('pub', ''), doctype=d.get('doctype', ''))
            for d in docs]


def vizier_cone(ra, dec, source=None, radius_arcsec=RADIUS_ARCSEC, timeout=TIMEOUT):
    """Rows within radius of (ra, dec) in one VizieR catalogue (source=None: all catalogues).
    Returns {table_name: dict(title, n, nearest_arcsec)}; {} is a real 'no rows'."""
    p = {'-c': '%.6f %+.6f' % (ra, dec), '-c.rs': '%g' % radius_arcsec, '-out.add': '_r', '-out.max': '500'}   # a low cap undercounts: ExoMiner++ has 54 rows on TIC 300560295
    if source:
        p['-source'] = source
    t = _request('GET', VIZIER_ASU, params=p, timeout=timeout, tries=2 if source else 1).text
    if '#Name:' not in t and '#INFO' not in t:
        raise Unavailable('VizieR: empty or unreadable answer')
    if re.search(r'#\*+\s*(Error|ERROR)', t):
        raise Unavailable('VizieR reported an error')
    out, title, name = {}, '', None
    lines = t.splitlines()
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith('#Title:'):
            title = l[7:].strip()
        elif l.startswith('#Name:'):
            name = l[6:].strip()
        elif l and not l.startswith('#') and name:
            hdr = l.split('\t')                          # header, units, dashes, then data rows until a blank line
            j = i + 3
            seps = []
            while j < len(lines) and lines[j].strip() and not lines[j].startswith('#'):
                v = lines[j].split('\t')
                if '_r' in hdr:
                    try:
                        seps.append(float(v[hdr.index('_r')]) * (60.0 if _r_unit(lines[i + 1], hdr) == 'arcmin' else 1.0))
                    except (ValueError, IndexError):
                        pass
                j += 1
            n = j - (i + 3)
            if n > 0:
                out[name] = dict(title=title, n=n, nearest_arcsec=round(min(seps), 2) if seps else None)
            name, i = None, j
            continue
        i += 1
    return out


def _r_unit(units_line, hdr):
    u = units_line.split('\t')
    return u[hdr.index('_r')].strip() if len(u) > hdr.index('_r') else ''


def vsx_at(tic, radius_arcsec=RADIUS_ARCSEC * 2):
    """VSX entries within radius of the star (through the shared cache)."""
    import lccache as lc
    try:
        df = lc.vsx_cone(tic, radius_arcsec=120)
    except Exception as e:
        raise Unavailable(f'VSX: {type(e).__name__}')
    if df is None or not len(df):
        return []
    cols = {c.lower(): c for c in df.columns}
    sep = None
    for k in ('_r', 'sep', 'sep_arcsec'):
        if k in cols:
            sep = df[cols[k]].astype(float)
    if sep is None and 'ra' in cols:
        import numpy as np
        ra0, de0 = lc._coords(tic)
        sep = 3600 * np.degrees(np.arccos(np.clip(
            np.sin(np.radians(de0)) * np.sin(np.radians(df[cols['dec']].astype(float))) +
            np.cos(np.radians(de0)) * np.cos(np.radians(df[cols['dec']].astype(float))) *
            np.cos(np.radians(df[cols['ra']].astype(float) - ra0)), -1, 1)))
    near = df[sep <= radius_arcsec]
    name = cols.get('name')
    return [dict(name=str(r[name]) if name else '?', sep_arcsec=round(float(s), 1))
            for (_, r), s in zip(near.iterrows(), sep[sep <= radius_arcsec])]


def star_position(tic):
    import lccache as lc
    try:
        return lc._coords(tic)
    except Exception as e:
        raise Unavailable(f'TIC position: {type(e).__name__}')


# ---------------------------------------------------------------- the look-up
# A catalogue table whose title matches this may say something about the star's nature (binary, variable,
# candidate, companion); its paper is looked up in ADS and listed to read. Other rows (photometry, spectra
# surveys, distances) are kept in catalogue_rows but not listed as papers.
WORTH_READING = re.compile(r'eclips|binar|variab|candidate|TCE|TOI|companion|planet|transit|speckle|periodic|multipl|'
                           r'accelerat|orbit|triple|hierarch|disposition|vetting|false.positive', re.I)

EVERY_TESS_STAR = ('IV/39/', 'J/AJ/156/102/', 'J/AJ/158/138/')   # TIC and its candidate target list: rows say nothing


def ads_bibcodes(bibcodes, token=None):
    """Titles for known bibcodes: {bibcode: dict(title, year, first_author, pub)}."""
    token = token or os.environ.get('ADS_API_TOKEN')
    if not token or not bibcodes:
        raise Unavailable('ADS: no ADS_API_TOKEN in the environment' if not token else 'nothing asked')
    q = 'bibcode:(%s)' % ' OR '.join('"%s"' % b for b in bibcodes)
    r = _request('GET', ADS_URL, headers={'Authorization': 'Bearer ' + token},
                 params=dict(q=q, fl='bibcode,title,year,author,pub', rows=len(bibcodes) + 5))
    return {d['bibcode']: dict(title=(d.get('title') or [''])[0], year=d.get('year'),
                               first_author=(d.get('author') or [''])[0], pub=d.get('pub', ''))
            for d in r.json()['response']['docs']}


def ads_for_vizier(table, token=None):
    """The paper behind a VizieR table: 'J/AJ/170/287/table13' -> its ADS record, or None (I/, II/, B/ ... surveys)."""
    p = table.split('/')
    if len(p) < 4 or p[0] != 'J' or p[1] == 'other':
        return None
    token = token or os.environ.get('ADS_API_TOKEN')
    if not token:
        raise Unavailable('ADS: no ADS_API_TOKEN in the environment')
    q = 'bibstem:"%s" volume:%s page:%s' % (p[1].replace('A+A', 'A&A'), p[2], p[3])
    r = _request('GET', ADS_URL, headers={'Authorization': 'Bearer ' + token},
                 params=dict(q=q, fl='bibcode,title,year,author,pub', rows=3))
    docs = [d for d in r.json()['response']['docs'] if '.tmp' not in d['bibcode']]
    if not docs:
        return None
    d = docs[0]
    return dict(bibcode=d['bibcode'], title=(d.get('title') or [''])[0], year=d.get('year'),
                first_author=(d.get('author') or [''])[0], pub=d.get('pub', ''))


SKIP_NAME = re.compile(r'^(Gaia DR1|Gaia DR2) ')     # superseded Gaia numbers: DR3 carries the same star
# SIMBAD's object-type prefixes ('V* CU Cam', '** CHR 62', 'NAME ...') never appear in papers: searched verbatim
# they match nothing ('V* CU Cam' 0 papers, 'CU Cam' 5, including the 2007 paper that reports it as a triple).
SIMBAD_PREFIX = re.compile(r'^(V\*|\*\*|\*|EM\*|NAME|Cl\*|Cl) +')


def paper_name(n):
    """The star's name as papers write it: SIMBAD's type prefix removed ('V* CU Cam' -> 'CU Cam')."""
    return SIMBAD_PREFIX.sub('', n).strip()


def ads_terms(tic, names):
    """Phrases searched in ADS full text: the bare TIC number (finds 'TIC 300560295', 'TIC300560295' and table
    rows) and every SIMBAD name except the superseded Gaia DR1/DR2 numbers, plus a bare Gaia DR3 number."""
    terms = [str(int(tic))]
    for n in names:
        if n.upper().startswith('TIC ') or SKIP_NAME.match(n):
            continue
        n = paper_name(n)
        if not n:
            continue
        terms.append(n)
        m = re.match(r'^Gaia DR3 (\d+)$', n)
        if m:
            terms.append(m.group(1))
    seen, out = set(), []
    for t in terms:
        if t not in seen:
            seen.add(t); out.append(t)
    return out


def lookup(tic, extra_names=(), catalogues=CATALOGUES, all_catalogue_cone=True, sources=None):
    """Run every source for one TIC star. `sources` lets tests swap in fakes (dict of the functions above).

    Returns dict(tic, checked_utc, status, searched=[...], items=[...], catalogue_rows=[...], vsx=[...]).
    status: 'found' (at least one source points to earlier work), 'nothing found' (every source answered
    and none points anywhere: still not proof of novelty) or 'unmeasured' (a core source failed and nothing
    was found). A partial look-up that found something is 'found' and lists what did not answer."""
    S = dict(simbad_names=simbad_names, simbad_refs=simbad_refs, ads_search=ads_search, vizier_cone=vizier_cone,
             vsx_at=vsx_at, star_position=star_position, ads_bibcodes=ads_bibcodes, ads_for_vizier=ads_for_vizier)
    S.update(sources or {})
    tic = int(tic)
    searched, items, cat_rows, vsx = [], {}, [], []

    def note(source, query, ok, n=None, error=None, core=True):
        searched.append(dict(source=source, query=query, status='ok' if ok else 'unmeasured', n=n, error=error, core=core))

    def add(bibcode, via, **meta):
        it = items.setdefault(bibcode, dict(id=bibcode, url=ads_url(bibcode), via=[]))
        if via not in it['via']:
            it['via'].append(via)
        for k, v in meta.items():
            if v and not it.get(k):
                it[k] = v

    try:
        names = S['simbad_names'](tic)
        note('SIMBAD names', 'TIC %d' % tic, True, len(names))
    except Unavailable as e:
        names = []
        note('SIMBAD names', 'TIC %d' % tic, False, error=str(e))
    names = list(dict.fromkeys(list(names) + list(extra_names)))
    try:
        refs = S['simbad_refs'](tic)
        note('SIMBAD references', 'TIC %d' % tic, True, len(refs))
        for b in refs:
            add(b, 'SIMBAD')
    except Unavailable as e:
        note('SIMBAD references', 'TIC %d' % tic, False, error=str(e))

    for term in ads_terms(tic, names):
        try:
            docs = S['ads_search'](term)
            note('ADS full text', 'full:"%s"' % term, True, len(docs))
            for d in docs:
                add(d['bibcode'], 'ADS full:"%s"' % term, title=d.get('title'), year=d.get('year'),
                    first_author=d.get('first_author'), pub=d.get('pub'))
        except Unavailable as e:
            # a too-common name is a gap in the search, but not an outage of ADS itself
            note('ADS full text', 'full:"%s"' % term, False, error=str(e), core=not isinstance(e, TooBroad))

    try:
        ra, dec = S['star_position'](tic)
    except Unavailable as e:
        ra = dec = None
        note('VizieR catalogues', 'position', False, error=str(e))
    if ra is not None:
        for c in catalogues:
            try:
                got = S['vizier_cone'](ra, dec, source=c)
                note('VizieR', '%s within %g"' % (c, RADIUS_ARCSEC), True, sum(v['n'] for v in got.values()))
                cat_rows += [dict(table=k, **v) for k, v in got.items()]
            except Unavailable as e:
                note('VizieR', '%s within %g"' % (c, RADIUS_ARCSEC), False, error=str(e))
        if all_catalogue_cone:
            try:
                got = S['vizier_cone'](ra, dec, source=None, radius_arcsec=2.0, timeout=120)
                note('VizieR', 'all catalogues within 2"', True, len(got), core=False)
                known = {r['table'] for r in cat_rows}
                cat_rows += [dict(table=k, all_catalogue=True, **v) for k, v in got.items() if k not in known]
            except Unavailable as e:
                note('VizieR', 'all catalogues within 2"', False, error=str(e), core=False)
    try:
        vsx = S['vsx_at'](tic)
        note('VSX', 'within %g"' % (RADIUS_ARCSEC * 2), True, len(vsx))
    except Unavailable as e:
        note('VSX', 'within %g"' % (RADIUS_ARCSEC * 2), False, error=str(e))

    # the papers behind catalogue tables that may describe the star's nature
    papers = {}
    for r in cat_rows:
        r['worth_reading'] = (not r['table'].startswith(EVERY_TESS_STAR) and
                              bool(WORTH_READING.search(r.get('title', '')) or r['table'].split('/')[:4] in
                                   [c.split('/')[:4] for c in catalogues]))
        key = '/'.join(r['table'].split('/')[:4])
        if r['worth_reading'] and key not in papers:
            try:
                papers[key] = S['ads_for_vizier'](r['table'])
            except Unavailable as e:
                papers[key] = None
                note('ADS paper of a VizieR table', key, False, error=str(e), core=False)
        d = papers.get(key) if r['worth_reading'] else None
        if d:
            r['bibcode'] = d['bibcode']
            add(d['bibcode'], 'VizieR ' + key, title=d.get('title'), year=d.get('year'),
                first_author=d.get('first_author'), pub=d.get('pub'))
    untitled = [b for b, it in items.items() if not it.get('title')]
    if untitled:
        try:
            for b, meta in S['ads_bibcodes'](untitled).items():
                if b in items:
                    for k, v in meta.items():
                        if v and not items[b].get(k):
                            items[b][k] = v
        except Unavailable as e:
            note('ADS titles', '%d bibcodes' % len(untitled), False, error=str(e), core=False)

    found = bool(items or cat_rows or vsx)
    failed = [s for s in searched if s['status'] != 'ok' and s['core']]
    status = 'found' if found else ('unmeasured' if failed else 'nothing found')
    return dict(tic=tic, checked_utc=_now(), status=status, names=names, searched=searched,
                items=sorted(items.values(), key=lambda x: (str(x.get('year') or x['id'][:4]), x['id'])),
                catalogue_rows=cat_rows, vsx=vsx,
                note='A hit is a pointer to read, not a conclusion; nothing found is not proof that a find is new.')


# ---------------------------------------------------------------- comparison with a case page
_BIB = re.compile(r'^\d{4}[A-Za-z&.]{2,}')


def compare(res, case_items):
    """Match look-up results against a case.yaml literature.items list.
    Returns dict(both, lookup_only, page_only). Page items without a bibcode (ExoFOP rows, data products)
    are matched to a catalogue row when their id names the same catalogue, else listed as not checkable."""
    bibs = {it['id'] for it in res['items']}
    tables = {r['table'].split('/')[0] if r['table'].startswith(('I/', 'II/', 'B/')) else '/'.join(r['table'].split('/')[:4])
              for r in res['catalogue_rows']}
    cat_bib = {_vizier_to_bib_hint(t) for t in tables}
    both, page_only, not_checkable = [], [], []
    for it in case_items or []:
        i = _first_id(it)
        if i in bibs:
            both.append(i)
        elif _BIB.match(i) and _bib_hint(i) in cat_bib:
            both.append(i + ' (catalogue table)')
        elif _BIB.match(i):
            page_only.append(i)
        else:
            not_checkable.append(i)
    page_bibs = {_first_id(it) for it in case_items or []}
    lookup_only = [it for it in res['items'] if it['id'] not in page_bibs]
    return dict(both=both, page_only=page_only, not_checkable=not_checkable, lookup_only=lookup_only)


def _first_id(it):
    """A page id may list several ('2022A&A...661A..29M; doi:...; arXiv:...'): the first is the bibcode."""
    return str(it.get('id', '')).split(';')[0].strip()


def _bib_hint(bib):
    """'2022ApJS..258...16P' -> ('ApJS', '258')."""
    m = re.match(r'^\d{4}([A-Za-z&]+)\.*(\d+)', bib)
    return (m.group(1), m.group(2)) if m else None


def _vizier_to_bib_hint(table):
    """'J/ApJS/258/16' -> ('ApJS', '258'); 'J/A+A/652/A120' -> ('A&A', '652')."""
    p = table.split('/')
    if len(p) >= 3 and p[0] == 'J':
        return (p[1].replace('A+A', 'A&A'), p[2])
    return None


def summary(res, cmp=None):
    """Plain-language text for a person."""
    ok = [s for s in res['searched'] if s['status'] == 'ok']
    bad = [s for s in res['searched'] if s['status'] != 'ok']
    L = [f"TIC {res['tic']}: {res['status']} ({res['checked_utc']}). {len(ok)} of {len(res['searched'])} look-ups answered."]
    if res['names']:
        L.append('Other names (SIMBAD): ' + ', '.join(res['names']))
    L.append(f"Papers pointing at the star: {len(res['items'])}")
    for it in res['items']:
        L.append(f"  {it['id']}  {(it.get('title') or '')[:90]}  [via {', '.join(it['via'])}]")
    rows = res['catalogue_rows']
    L.append(f"Catalogue tables with a row at the star: {len(rows)}, of which {sum(r.get('worth_reading', False) for r in rows)} "
             "may describe what the star is (the rest are ordinary survey rows: brightness, spectra, distance)")
    for r in rows:
        if not r.get('worth_reading'):
            continue
        L.append(f"  {r['table']}: {r['title']} ({r['n']} row(s), nearest {r['nearest_arcsec']}\")")
    L.append(f"VSX entries: {len(res['vsx'])}" + (' - ' + ', '.join(f"{v['name']} at {v['sep_arcsec']}\"" for v in res['vsx']) if res['vsx'] else ''))
    for s in bad:
        L.append(f"  not measured: {s['source']} {s['query']} ({s['error']})")
    if cmp:
        L.append(f"On the case page and found again: {len(cmp['both'])}: {', '.join(cmp['both'])}")
        L.append(f"On the case page but missed by the look-up: {len(cmp['page_only'])}: {', '.join(cmp['page_only']) or '-'}")
        L.append(f"On the case page, not a paper (checked elsewhere): {', '.join(cmp['not_checkable']) or '-'}")
        L.append(f"Found by the look-up, not on the case page (to read): {len(cmp['lookup_only'])}")
        for it in cmp['lookup_only']:
            L.append(f"  {it['id']}  {(it.get('title') or '')[:90]}")
    L.append(res['note'])
    return '\n'.join(L)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('tic', type=int)
    ap.add_argument('--case', help='case folder: compare with its case.yaml literature block')
    ap.add_argument('--out', help='folder for literature_lookup.json and provenance.json')
    ap.add_argument('--model', default=os.environ.get('TT_MODEL', 'human'))
    a = ap.parse_args(argv)
    res = lookup(a.tic)
    cmp = None
    if a.case:
        import yaml
        with open(os.path.join(a.case, 'case.yaml')) as fh:
            c = yaml.safe_load(fh)
        cmp = compare(res, (c.get('literature') or {}).get('items', []))
        res['compare_with_case_page'] = dict(cmp, lookup_only=[x['id'] for x in cmp['lookup_only']])
    print(summary(res, cmp))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, 'literature_lookup.json'), 'w') as fh:
            json.dump(res, fh, indent=1, default=str)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import provenance
        provenance.write(a.out, model=a.model, extra=dict(test='novelty.literature', tic=a.tic, status=res['status']))
    return res


if __name__ == '__main__':
    main()
