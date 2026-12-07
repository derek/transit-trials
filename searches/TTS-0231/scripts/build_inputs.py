"""Build the frozen inputs of fresh blind set E (rules: prereg/PREREGISTRATION.md). Reads no label-dependent result.

    python3 build_inputs.py OUT_DIR          # OUT_DIR = /mnt/project-files/blind-test/FBS-E/inputs

Writes into OUT_DIR (project folder only; these files name every TOI star, so they must never enter the repository,
where every TIC named counts as used):
  toi.pkl          the NASA TOI list (lccache.toi_table(), its fetched_utc kept in .attrs)
  used.json        {source: [tic, ...]}: every star the project has used (fresh_scorecard.used_tics + derek/diplo +
                   every project-file folder but the catalogue copies + set A's and set B's own exclusion lists)
  sectors.json     {kind: {tic: [sector, ...]}} for TOI stars only, kind = spoc (TESS-SPOC full frame), twomin
                   (SPOC 2-minute), qlp (MIT Quick-Look Pipeline), from each archive's per-sector target list
  pscomppars.csv   the NASA Exoplanet Archive confirmed-planet table copy used to confirm planets
  star_use.json    {'used': [tic, ...], 'light': [tic, ...]}: tools/blind_use.classify over the merged by-source lists
                   of sets A to D and this scan, with the verdicts table's rows. A star in neither list is named
                   nowhere (never used). Counts only are printed.
"""
import json, os, re, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd            # the shared table (import before tools/, which has a module of the same name)
import lccache
import fresh_scorecard as fs
import blind_use

DIPLO = os.environ.get('DIPLO_REPO', '/home/user/diplo')
PSCOMP = os.environ.get('PSCOMP')   # a fresh copy of the archive's pscomppars table, fetched the day the inputs are built
SET_A_EXCL = '/mnt/project-files/blind-test/FBS-A/exclusions_by_source.json'
SET_B_EXCL = '/mnt/project-files/blind-test/FBS-B/inputs/used.json'
SET_C_EXCL = '/mnt/project-files/blind-test/FBS-C/inputs/used.json'
SET_D_EXCL = '/mnt/project-files/blind-test/FBS-D/inputs/used.json'
# Set C scans EVERY top-level project-file folder (set B named 16), except: shared-data (catalogue copies and the
# shared cache: listing a star in a catalogue copy is not using it) and uploads (Derek's raw uploads).
NOT_SCANNED = ('shared-data', 'uploads')
FOLDERS = sorted(f for f in os.listdir('/mnt/project-files') if os.path.isdir('/mnt/project-files/' + f)
                 and not f.startswith('.') and f not in NOT_SCANNED)
# Never read: sealed keys; set A's label-free restlessness table of its candidate pool (a brightness measurement,
# no method run, no outcome seen); set A's and set B's exclusion lists (added whole below); set B's frozen copies of
# the TOI list, sector lists and archive table (catalogue copies naming every TOI star); this set's own folder.
# Also not read: five whole-catalogue copies in folders set B did not scan (each names every TOI star; found when the
# first scan left no star eligible): two NASA TOI list copies, two NASA Exoplanet Archive table copies, and the
# TOI answer-key study's (TTS-0011) own key and measurement tables, the source of this set's pool, which sets A and B
# also do not count as use.
SKIP = ('/sealed/', '/FBS-A/wander_pool.csv', '/FBS-A/exclusions_by_source.json', '/FBS-B/inputs/', '/FBS-C/inputs/', '/FBS-C/pool', '/FBS-D/', '/FBS-E/',
        '/discovery-gaia-dr4/data/toi.csv', '/discovery-gaia-dr4/data/pscomppars.csv',
        '/discovery-tess-planets/candidate3/data/toi_used.csv', '/diplo-0.3/exoplanet-watch-set/nasa_pscomppars.csv',
        '/discovery-vetting-tests/data/answer_key.csv', '/discovery-vetting-tests/data/merged_dev.csv',
        '/discovery-vetting-tests/data/merged_holdout.csv')
LISTS = {'spoc': 'https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s{:04d}.csv',
         'qlp': 'https://archive.stsci.edu/hlsps/qlp/target_lists/s{:04d}.csv',
         'twomin': 'https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{}_lc.sh'}
RX2 = re.compile(r'-(\d{16})-\d{4}-s_lc\.fits')


def used():
    V = vd.table()
    if len(V) < 100000:
        raise SystemExit('verdicts table did not load: draw nothing')
    ex = fs.used_tics(verdicts=V, root=ROOT)
    ex['diplo repo'] = fs.union(fs.repo_tics(DIPLO))
    def scan(p):
        s = set()
        f = os.path.basename(p)
        try:
            if f.endswith('.csv'):
                s |= fs._tics_in_csv(p)
            if f.endswith(('.md', '.csv', '.json', '.txt', '.yaml', '.yml', '.py', '.jsonl', '.log', '.html')):
                if os.path.getsize(p) < 200e6:
                    s |= {int(x) for x in fs.TIC_RE.findall(open(p, encoding='utf-8', errors='ignore').read())}
        except (OSError, ValueError, UnicodeError) as e:
            bad.append(f'{p}: {type(e).__name__}')
        return s

    bad = []

    for F in FOLDERS:
        paths = []
        for dp, _, fn in os.walk('/mnt/project-files/' + F):
            paths += [os.path.join(dp, f) for f in fn if not any(k in os.path.join(dp, f) for k in SKIP)]
        with ThreadPoolExecutor(32) as pool:        # the project folder is a network mount: read in parallel
            ex['project-files ' + F] = set().union(set(), *pool.map(scan, paths))
        print(f'{F}: {len(paths)} files, {len(ex["project-files " + F])} TICs', flush=True)
    if bad:      # a file that could not be read may name a used star: draw nothing
        raise SystemExit('could not read %d files, e.g. %s' % (len(bad), bad[:3]))
    return {k: sorted(v) for k, v in ex.items()}


def star_use(scan, V):
    """Merge the by-source lists of sets A to D with this scan, then classify (tools/blind_use.py)."""
    import pandas as pd
    older = [json.load(open(p)) for p in (SET_A_EXCL, SET_B_EXCL, SET_C_EXCL, SET_D_EXCL)]
    by = blind_use.merge_sources(older + [scan])
    col = [c for c in V.columns if c.lower() in ('tic', 'tic_id')][0]
    V = V[pd.to_numeric(V[col], errors='coerce').notna()]
    cls = blind_use.classify(by, zip(V[col].astype('int64'), V['test'], V['source']))
    return {'used': sorted(t for t, c in cls.items() if c == 'used'), 'light': sorted(t for t, c in cls.items() if c == 'light')}, by


def sectors(tics, max_sector=110):
    import requests

    def one(job):
        kind, s = job
        for k in range(5):
            try:
                r = requests.get(LISTS[kind].format(s), timeout=300, stream=True)
                if r.status_code == 404:
                    return kind, s, None
                r.raise_for_status()
                r.encoding = 'utf-8'
                hit = set()
                for line in r.iter_lines(decode_unicode=True):
                    if kind == 'twomin':
                        m = RX2.search(line or '')
                        t = int(m.group(1)) if m else None
                    else:
                        t = int(line.split(',', 1)[0]) if line[:1].isdigit() else None
                    if t in tics:
                        hit.add(t)
                return kind, s, sorted(hit)
            except Exception:
                time.sleep(5 * (k + 1))
        raise SystemExit(f'{kind} list for sector {s}: archive did not answer (unmeasured: draw nothing)')

    out = {k: {} for k in LISTS}
    with ThreadPoolExecutor(8) as ex:
        for kind, s, hit in ex.map(one, [(k, s) for k in LISTS for s in range(1, max_sector + 1)]):
            for t in hit or []:
                out[kind].setdefault(str(t), []).append(s)
    return out


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    live = lccache.toi_table()
    live.to_pickle(os.path.join(out, 'toi.pkl'))
    tics = {int(x) for x in live['TIC ID']}
    scan = used()
    json.dump(scan, open(os.path.join(out, 'used.json'), 'w'))
    V = vd.table()
    su, by = star_use(scan, V)
    json.dump(su, open(os.path.join(out, 'star_use.json'), 'w'))
    json.dump({k: sorted(v) for k, v in by.items()}, open(os.path.join(out, 'by_source.json'), 'w'))
    print('used', len(su['used']), 'lightly touched', len(su['light']), flush=True)
    json.dump(sectors(tics), open(os.path.join(out, 'sectors.json'), 'w'))
    shutil.copy(PSCOMP, os.path.join(out, 'pscomppars.csv'))
    for f in sorted(os.listdir(out)):
        print(fs.sha(os.path.join(out, f)), f)


if __name__ == '__main__':
    main()
