"""Shared table of every test run on every star ("verdicts").

Plain words: each search writes down, for each star and each test, what was measured,
the cutoff, and whether it passed. Every run writes its OWN small files (never edits
anybody else's), so threads running at the same time cannot clash. Reading merges them.

    import sys; sys.path.insert(0, '/mnt/project-files/shared-data')
    import verdicts as vd

    run = vd.Run(sample='planets-run4-gdwarfs', code_version='srch3@abc123',
                 threshold_version='sde26')
    run.add(38699429, 'vet.odd_even', 'pass', value=0.6, threshold='< 3 sigma', signal_id='P11.718')
    run.add(12345678, 'pixel.host', 'unmeasured', reason='TESScut outage (lc.FetchError)')
    run.flush()                      # writes this run's file; call again any time to add a new part

    vd.explain(38699429)             # plain-text: what has been tested and what happened
    vd.status(38699429)              # same as a dict
    vd.checked([1, 2, 3], test='search.screened')   # which of these already went through a test
    vd.table()                       # the whole merged table (pandas)

See verdicts/README.md for the column meanings and the test vocabulary (verdicts/tests.csv).
"""
from __future__ import annotations

import datetime as _dt
import gzip
import hashlib
import io
import os
import re
import socket
import sys
import uuid

import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verdicts')
RUNS = os.path.join(ROOT, 'runs')
SUPERSEDE = os.path.join(ROOT, 'supersede')
TESTS_CSV = os.path.join(ROOT, 'tests.csv')
CAP_BYTES = 100 * 1024 ** 2        # verdicts folder cap (shared-data total cap is 0.5 GB)

COLUMNS = ['star_id', 'tic', 'gaia_dr3', 'sample', 'signal_id', 'data_kind', 'test', 'value',
           'threshold', 'outcome', 'reason', 'code_version', 'threshold_version', 'run_id',
           'date', 'source']
OUTCOMES = ('pass', 'fail', 'unmeasured', 'info')
DATA_KINDS = ('real', 'inverted', 'injected', 'control')


class VerdictsFullError(RuntimeError):
    pass


# ---------------------------------------------------------------- ids and vocabulary
def star_id(x) -> str:
    """Normalise a star name: 38699429 / 'TIC 38699429' / 'tic38699429' -> 'TIC 38699429';
    'Gaia DR3 123' stays as is. Anything else is kept verbatim (stripped)."""
    if isinstance(x, (int,)) or (isinstance(x, float) and x == x and float(x).is_integer()):
        return f'TIC {int(x)}'
    s = str(x).strip()
    m = re.fullmatch(r'(?i)tic[\s_-]*(\d+)', s)
    if m or s.isdigit():
        return f'TIC {int(m.group(1) if m else s)}'
    m = re.fullmatch(r'(?i)gaia\s*dr3[\s_-]*(\d+)', s)
    if m:
        return f'Gaia DR3 {m.group(1)}'
    return s


def _tic_of(sid: str):
    m = re.fullmatch(r'TIC (\d+)', sid)
    return int(m.group(1)) if m else None


def tests() -> pd.DataFrame:
    """The fixed test vocabulary (name, group, meaning, threshold_hint)."""
    return pd.read_csv(TESTS_CSV, dtype=str).fillna('')


_TESTS_CACHE = None


def _known_tests():
    global _TESTS_CACHE
    if _TESTS_CACHE is None:
        _TESTS_CACHE = set(tests().name)
    return _TESTS_CACHE


# ---------------------------------------------------------------- writing
def _caller_hash():
    main = getattr(sys.modules.get('__main__'), '__file__', None)
    if main and os.path.exists(main):
        h = hashlib.sha1(open(main, 'rb').read()).hexdigest()[:10]
        return f'{os.path.basename(main)}@sha1:{h}'
    return 'unknown'


def _folder_bytes(path):
    tot = 0
    for dp, _, fns in os.walk(path):
        for fn in fns:
            try:
                tot += os.path.getsize(os.path.join(dp, fn))
            except OSError:
                pass
    return tot


def _atomic_write(path, data: bytes, overwrite=False):
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(f'{path} exists; run files are immutable')
    if _folder_bytes(ROOT) + len(data) > CAP_BYTES:
        raise VerdictsFullError(f'verdicts folder would exceed {CAP_BYTES/1e6:.0f} MB; nothing written')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f'{path}.tmp-{socket.gethostname()}-{os.getpid()}'
    with open(tmp, 'wb') as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    if os.path.getsize(tmp) != len(data):
        os.remove(tmp)
        raise OSError(f'short write to {tmp}')
    os.replace(tmp, path)


class Run:
    """Collects rows for one run and writes them as immutable part files under
    verdicts/runs/<run_id>/. Nothing is written until flush() (auto-flush every 20,000 rows)."""

    def __init__(self, sample: str, code_version: str | None = None, threshold_version: str = '',
                 run_id: str | None = None, data_kind: str = 'real', source: str = '',
                 date: str | None = None, autoflush: int = 20000, _overwrite=False,
                 allow_all_zero_null: bool = False):
        if not sample or '/' in sample:
            raise ValueError('sample must be a short name without "/", e.g. "planets-run2-mdwarfs"')
        self.date = date or _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%d')
        self.run_id = run_id or f'{self.date}_{sample}_{uuid.uuid4().hex[:6]}'
        if not re.fullmatch(r'[A-Za-z0-9._-]+', self.run_id):
            raise ValueError('run_id may contain only letters, digits, . _ -')
        self.sample, self.threshold_version = sample, threshold_version
        self.code_version = code_version or _caller_hash()
        self.data_kind, self.source = data_kind, source
        self.autoflush, self._overwrite = autoflush, _overwrite
        self.allow_all_zero_null = allow_all_zero_null
        self._null_scores = [0, 0]           # [search rows with a number, of which non-zero], whole run
        self.rows, self._part = [], 0
        self.written = []

    def add(self, star, test: str, outcome: str, value=None, threshold=None, reason: str = '',
            signal_id: str = '', gaia_dr3=None, data_kind: str | None = None, source: str | None = None,
            date: str | None = None, code_version: str | None = None, threshold_version: str | None = None):
        """One row = one test on one star (or on one signal of that star).
        outcome: 'pass' | 'fail' | 'unmeasured' (could not be measured: outage, no data; never a pass)
                 | 'info' (a measurement recorded without a cutoff)."""
        if test not in _known_tests():
            raise ValueError(f'unknown test {test!r}. Use a name from verdicts/tests.csv, or add a row '
                             f'there (name, group, meaning, threshold_hint) first.')
        if outcome not in OUTCOMES:
            raise ValueError(f'outcome must be one of {OUTCOMES}, got {outcome!r}')
        dk = data_kind or self.data_kind
        if dk not in DATA_KINDS:
            raise ValueError(f'data_kind must be one of {DATA_KINDS}')
        sid = star_id(star)
        if value is not None and not isinstance(value, str):
            try:
                value = float(value)
                if value != value:
                    value = None
            except (TypeError, ValueError):
                value = str(value)
        if value is None and outcome in ('pass',) and threshold not in (None, ''):
            raise ValueError(f'{sid} {test}: a pass against a threshold needs the measured value '
                             '(empty inputs must fail or be unmeasured, never pass)')
        self.rows.append(dict(
            star_id=sid, tic=_tic_of(sid), gaia_dr3=None if gaia_dr3 is None else str(gaia_dr3),
            sample=self.sample, signal_id=str(signal_id or ''), data_kind=dk, test=test,
            value=value, threshold='' if threshold is None else str(threshold), outcome=outcome,
            reason=str(reason or ''), code_version=code_version or self.code_version,
            threshold_version=self.threshold_version if threshold_version is None else threshold_version,
            run_id=self.run_id, date=date or self.date,
            source=self.source if source is None else source))
        if self.autoflush and len(self.rows) >= self.autoflush:
            self.flush()

    def flush(self):
        """Write the rows collected so far as a new part file. Returns its path (or None)."""
        if not self.rows:
            return None
        check_null_not_all_zero(self.rows, self._null_scores, self.allow_all_zero_null)
        df = pd.DataFrame(self.rows, columns=COLUMNS)
        df['tic'] = df['tic'].astype('Int64')
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as gz:
            gz.write(df.to_csv(index=False).encode())
        self._part += 1
        name = f'part-{self._part:04d}-{socket.gethostname()[:12]}-{os.getpid()}.csv.gz'
        path = os.path.join(RUNS, self.run_id, name)
        _atomic_write(path, buf.getvalue(), overwrite=self._overwrite)
        self.rows = []
        self.written.append(path)
        _invalidate()
        return path

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if exc[0] is None:
            self.flush()


NULL_ZERO_MIN_ROWS = 10


class AllZeroNullError(ValueError):
    pass


def check_null_not_all_zero(rows, tally=None, allow=False):
    """Refuse an upside-down (inverted) run whose search scores are ALL zero.

    In plain words: an upside-down run on real stars always finds some bumps, so every search row
    reading 0 means the null rows were lost on the way (TTS-0072, 29 Nov 2026: the run label "null" was
    read back as a missing value, every upside-down row came out empty and the cutoff check saw nothing).
    Counts `search.*` rows of data_kind 'inverted' that carry a number (not unmeasured), across the whole
    run (`tally` = [rows with a number, of which non-zero], updated in place). Raises AllZeroNullError once
    at least NULL_ZERO_MIN_ROWS such rows have been seen and none is non-zero. `allow=True` (with a reason
    in the run's rows) is for a run that is genuinely empty."""
    tally = tally if tally is not None else [0, 0]
    for r in rows:
        if r.get('data_kind') != 'inverted' or not str(r.get('test', '')).startswith('search.'):
            continue
        v = r.get('value')
        if r.get('outcome') == 'unmeasured' or not isinstance(v, (int, float)) or v != v:
            continue
        tally[0] += 1; tally[1] += (v != 0)
    if not allow and tally[0] >= NULL_ZERO_MIN_ROWS and tally[1] == 0:
        raise AllZeroNullError(f'upside-down run: all {tally[0]} search rows are 0, so the null rows were probably '
                               'lost (e.g. the label "null" read as a missing value: use keep_default_na=False). '
                               'Nothing written. Pass allow_all_zero_null=True only if the run is truly empty.')
    return tally


def supersede(note: str, run_id: str = '', test: str = '', threshold_version: str = '',
              sample: str = '', by: str = '', star=None):
    """Mark existing rows as superseded (e.g. their cutoff was later found too loose)
    without editing them. Blank fields match everything; at least one of run_id / test /
    threshold_version / sample must be given. star (optional, e.g. 402710280 or 'TIC 402710280')
    limits it to that star's rows, for a run that also holds other stars whose rows still stand."""
    if not any([run_id, test, threshold_version, sample]):
        raise ValueError('give at least one of run_id / test / threshold_version / sample')
    date = _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%d')
    row = pd.DataFrame([dict(run_id=run_id, sample=sample, test=test, threshold_version=threshold_version,
                             note=note, date=date, by=by,
                             star_id=star_id(star) if star not in (None, '') else '')])
    path = os.path.join(SUPERSEDE, f'{date}_{uuid.uuid4().hex[:8]}.csv')
    _atomic_write(path, row.to_csv(index=False).encode())
    _invalidate()
    return path


# ---------------------------------------------------------------- reading
_CACHE = {'key': None, 'df': None}


def _invalidate():
    _CACHE['key'] = None


def _files():
    out = []
    for dp, _, fns in os.walk(RUNS):
        for fn in fns:
            if fn.endswith('.csv.gz') and '.tmp-' not in fn:
                p = os.path.join(dp, fn)
                try:
                    out.append((p, os.path.getmtime(p)))
                except OSError:
                    pass
    return sorted(out)


def _read(path, tries=3):
    for i in range(tries):
        try:
            return pd.read_csv(path, dtype={'gaia_dr3': str, 'signal_id': str, 'threshold': str,
                                            'reason': str, 'source': str, 'threshold_version': str},
                               keep_default_na=False, na_values={'value': [''], 'tic': ['']})
        except (FileNotFoundError, OSError, EOFError):
            if i == tries - 1:
                raise
            import time
            time.sleep(0.5)


def _supersessions():
    if not os.path.isdir(SUPERSEDE):
        return pd.DataFrame(columns=['run_id', 'sample', 'test', 'threshold_version', 'note', 'date', 'by'])
    fs = [os.path.join(SUPERSEDE, f) for f in sorted(os.listdir(SUPERSEDE)) if f.endswith('.csv')]
    if not fs:
        return pd.DataFrame(columns=['run_id', 'sample', 'test', 'threshold_version', 'note', 'date', 'by'])
    return pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in fs], ignore_index=True)


def table(include_superseded: bool = True, refresh: bool = False) -> pd.DataFrame:
    """The merged table of every run's files, plus a 'superseded' column (blank, or the note
    explaining why that row's cutoff/result was later replaced)."""
    files = _files()
    key = tuple(files)
    if refresh or _CACHE['key'] != key:
        parts = [_read(p) for p, _ in files]
        df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLUMNS)
        for c in COLUMNS:
            if c not in df:
                df[c] = ''
        df['value'] = pd.to_numeric(df['value'], errors='coerce') if df['value'].dtype == object else df['value']
        df['tic'] = pd.to_numeric(df['tic'], errors='coerce').astype('Int64')
        df['superseded'] = ''
        for _, s in _supersessions().iterrows():
            m = pd.Series(True, index=df.index)
            for c in ('run_id', 'sample', 'test', 'threshold_version', 'star_id'):
                v = s.get(c, '')
                if isinstance(v, str) and v:        # files written before star_id existed give NaN here
                    m &= df[c] == s[c]
            df.loc[m, 'superseded'] = df.loc[m, 'superseded'].where(df.loc[m, 'superseded'] == '',
                                                                     df.loc[m, 'superseded'] + ' | ') + s['note']
        _CACHE['key'], _CACHE['df'] = key, df
    df = _CACHE['df']
    return df if include_superseded else df[df.superseded == '']


RENAMED_CSV = os.path.join(ROOT, 'renamed_folders.csv')


def source_now(source: str) -> str:
    """Where a row's `source` file lives today. On 28 Nov 2026 the repository folders were renamed to
    case and search numbers (cases/TIC38699429/ -> cases/TTC-0007/, searches/eb-search-2026-11-24/ ->
    searches/TTS-0001/). Rows are never edited, so their `source` keeps the old path; this maps it
    using verdicts/renamed_folders.csv (old,new,date). Text that names no renamed folder comes back unchanged."""
    s = str(source)
    if not os.path.exists(RENAMED_CSV):
        return s
    if _CACHE.get('renamed') is None:
        import csv
        with open(RENAMED_CSV, encoding='utf-8') as fh:
            _CACHE['renamed'] = sorted(((r['old'], r['new']) for r in csv.DictReader(fh)), key=lambda r: -len(r[0]))
    for old, new in _CACHE['renamed']:
        s = re.sub(r'(?<![\w.-])' + re.escape(old) + r'(?![\w-])', new, s)
    return s


def lookup(star) -> pd.DataFrame:
    """Every row for one star (all runs, all data kinds), oldest first."""
    sid = star_id(star)
    df = table()
    return df[df.star_id == sid].sort_values(['date', 'run_id']).reset_index(drop=True)


def checked(stars, test: str | None = None, sample: str | None = None, real_only: bool = True) -> set:
    """Which of these stars already have a row (optionally for one test / sample).
    Use it to skip stars before downloading anything."""
    df = table()
    if real_only:
        df = df[df.data_kind == 'real']
    if test:
        df = df[df.test == test]
    if sample:
        df = df[df['sample'] == sample]
    want = {star_id(s) for s in stars}
    return want & set(df.star_id)


def signal_groups(d: pd.DataFrame, p_tol: float = 0.002, t_tol: float = 0.5) -> pd.Series:
    """Map each row's signal_id to a shared label so the same signal written with slightly
    different numbers ('P=11.71802d' vs 'P=11.71816d', or event times within 0.5 d) groups
    together. Convention for signal_id: 'P=<days>d' for periodic signals, 't=<BTJD>...' for
    single events, '' for star-level tests."""
    out = d['signal_id'].astype(str).copy()
    seen = {}
    for i, (smp, s) in zip(d.index, zip(d['sample'], out)):
        m = re.match(r'([Pt])=([0-9.]+)', s)
        if not m:
            continue
        kind, x = m.group(1), float(m.group(2))
        for lab, y in seen.get((smp, kind), []):
            if (kind == 'P' and abs(x / y - 1) < p_tol) or (kind == 't' and abs(x - y) < t_tol):
                out[i] = lab
                break
        else:
            seen.setdefault((smp, kind), []).append((s, x))
    return out


def status(star) -> dict:
    """Plain summary for one star. 'ruled_out' is True only when a human/pipeline verdict
    row says fail and no later verdict overturns it. Per-signal first failures are listed too."""
    sid = star_id(star)
    d = lookup(sid)
    d = d[d.data_kind == 'real']
    out = dict(star=sid, tested=len(d) > 0, samples=sorted(d['sample'].unique()), ruled_out=False,
               verdict=None, why='', signals={}, unmeasured=[], n_rows=len(d))
    if d.empty:
        out['why'] = 'never tested'
        return out
    v = d[d.test == 'verdict']
    if len(v):
        last = v.iloc[-1]
        out['verdict'] = last.outcome
        out['ruled_out'] = last.outcome == 'fail'
        out['why'] = f"{last.reason} ({last['sample']}, {last.date})"
    d = d.assign(_sig=signal_groups(d))
    for sig, g in d[d.test != 'verdict'].groupby(['sample', '_sig']):
        f = g[g.outcome == 'fail']
        key = f'{sig[0]}:{sig[1] or "(star)"}'
        if len(f):
            r = f.iloc[0]
            note = f' [cutoff later superseded: {r.superseded}]' if r.superseded else ''
            out['signals'][key] = f'failed {r.test} (value {r.value:g} vs {r.threshold}) {r.reason}{note}'.strip() \
                if r.value == r.value else f'failed {r.test} {r.reason}{note}'.strip()
        else:
            out['signals'][key] = 'no failures recorded (' + ', '.join(sorted(g.test.unique())) + ')'
    out['unmeasured'] = sorted(set(d[d.outcome == 'unmeasured'].test))
    if out['verdict'] is None:
        out['why'] = 'no overall verdict recorded; see signals'
    return out


def explain(star) -> None:
    s = status(star)
    print(f"{s['star']}: " + ('never tested' if not s['tested'] else
          f"tested in {', '.join(s['samples'])}; {s['n_rows']} rows"))
    if s['verdict']:
        print(f"  verdict: {'RULED OUT' if s['ruled_out'] else 'survives/' + s['verdict']} - {s['why']}")
    for k, v in s['signals'].items():
        print(f'  {k}: {v}')
    if s['unmeasured']:
        print('  could not be measured: ' + ', '.join(s['unmeasured']))


def summary() -> pd.DataFrame:
    """Row counts by sample, data kind and outcome."""
    df = table()
    return df.groupby(['sample', 'data_kind', 'outcome']).size().unstack(fill_value=0)
