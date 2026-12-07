"""Build the frozen inputs of fresh blind set B (rules: prereg/PREREGISTRATION.md). Reads no label-dependent result.

    python3 build_inputs.py OUT_DIR          # OUT_DIR = /mnt/project-files/blind-test/FBS-B/inputs

Writes into OUT_DIR (project folder only; these files name every TOI star, so they must never enter the repository,
where every TIC named counts as used):
  toi.pkl          the NASA TOI list (lccache.toi_table(), its fetched_utc kept in .attrs)
  used.json        {source: [tic, ...]}: every star the project has used (fresh_scorecard.used_tics + derek/diplo +
                   named project-file folders + set A's own exclusion list)
  sectors.json     {kind: {tic: [sector, ...]}} for TOI stars only, kind = spoc (TESS-SPOC full frame), twomin
                   (SPOC 2-minute), qlp (MIT Quick-Look Pipeline), from each archive's per-sector target list
  pscomppars.csv   the NASA Exoplanet Archive confirmed-planet table copy used to confirm planets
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

DIPLO = os.environ.get('DIPLO_REPO', '/home/user/diplo')
PSCOMP = '/mnt/project-files/shared-data/lists/nasa_pscomppars/2026-12-05.csv'
SET_A_EXCL = '/mnt/project-files/blind-test/FBS-A/exclusions_by_source.json'
FOLDERS = ['hourly-searches', 'fresh-scorecard', 'blind-test', 'followup', 'diplo-handoff', 'exomoons', 'diplo-0.8',
           'trackway', 'strata', 'toolkit-fixes', 'test-report', 'profiling', 'blind-test-protocol', 'dr4-star-checks',
           'dr4-toi-prep', 'ember-recheck']
# Never read: sealed keys; set A's label-free restlessness table of its candidate pool (a brightness measurement,
# no method run, no outcome seen); set A's exclusion list file (added whole below); this set's own folder.
SKIP = ('/sealed/', '/FBS-A/wander_pool.csv', '/FBS-A/exclusions_by_source.json', '/FBS-B/')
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
    ex['set A exclusion list (FBS-A, 5 Dec)'] = set().union(*[set(v) for v in json.load(open(SET_A_EXCL)).values()])
    for F in FOLDERS:
        s = set()
        for dp, _, fn in os.walk('/mnt/project-files/' + F):
            for f in fn:
                p = os.path.join(dp, f)
                if any(k in p for k in SKIP):
                    continue
                if f.endswith('.csv'):
                    s |= fs._tics_in_csv(p)
                if f.endswith(('.md', '.csv', '.json', '.txt', '.yaml', '.yml', '.py', '.jsonl', '.log', '.html')):
                    try:
                        if os.path.getsize(p) < 200e6:
                            s |= {int(x) for x in fs.TIC_RE.findall(open(p, encoding='utf-8', errors='ignore').read())}
                    except OSError:
                        pass
        ex['project-files ' + F] = s
    return {k: sorted(v) for k, v in ex.items()}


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
    json.dump(used(), open(os.path.join(out, 'used.json'), 'w'))
    json.dump(sectors(tics), open(os.path.join(out, 'sectors.json'), 'w'))
    shutil.copy(PSCOMP, os.path.join(out, 'pscomppars.csv'))
    for f in sorted(os.listdir(out)):
        print(fs.sha(os.path.join(out, f)), f)


if __name__ == '__main__':
    main()
