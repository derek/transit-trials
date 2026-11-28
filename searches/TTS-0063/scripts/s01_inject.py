"""Rest of Gaia focus A5 (A5b): the DR4 fake-transit test with realistic look times.
Reuses TTS-0062's inputs unchanged (searches/TTS-0062/data/templates.csv, gost_transits.csv.gz) and its trial
function (searches/TTS-0062/scripts/s03_inject.py: same three look-time modes, noise, box search, harmonics rule).
Changes from TTS-0062 (so it fits an hourly run and a hard stop keeps output):
  * N trials per depth (default 100) instead of 200, for each of the three modes on the same star/period/phase seed;
  * stars stratified: trials with j % 4 in {0, 1} use a template with Gaia G < 17 (61 of 200), the rest G >= 17
    (139), so the brighter stars, closer to Search 1's tier 1 (G 13.5-16.5), get their own recovery numbers;
  * imap_unordered + one line written and flushed per finished trial (data/inject_v3.jsonl), resumable (done k skipped).
Depth 0 trials are searched upside down: the null that sets the SNR cutoff, same code path as the planted ones."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '../../TTS-0062')
os.chdir(SRC)                                    # s03_inject reads data/ relative paths
sys.path.insert(0, os.path.join(SRC, 'scripts'))
import s03_inject as I                           # builds I.TT (templates + GOST times) at import
OUT = os.path.join(HERE, '../data/inject_v3.jsonl')
def one(args):
    r = I.one(args[:7]); r['gbin'] = args[7]; return r
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    S = I.S.set_index('source_id'); sids = [s for s in I.TT]
    bright = [s for s in sids if S.loc[s, 'phot_g_mean_mag'] < 17]; faint = [s for s in sids if S.loc[s, 'phot_g_mean_mag'] >= 17]
    rs = np.random.default_rng(43); jobs = []; k = 0; M = ['dr3', 'dr4_shift', 'dr4_gost']
    for D in [0.0, 0.003, 0.01, 0.03]:
        for j in range(N):
            P = float(np.exp(rs.uniform(np.log(0.5), np.log(10)))); rho = [1.4, 10.0][j % 2]
            b = j % 4 < 2; L = bright if b else faint; sid = L[(j // 4 * 2 + j % 2) % len(L)]
            for mode in M: jobs.append((k * 3 + M.index(mode), sid, mode, D, P, rho, D == 0.0, 'G<17' if b else 'G>=17'))
            k += 1
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            try: done.add(json.loads(line)['k'])
            except Exception: pass
    todo = [j for j in jobs if j[0] not in done]
    todo.sort(key=lambda j: (j[2] != 'dr3', j[0]))   # fast dr3 trials first, then DR4-length ones
    print(len(I.TT), 'templates;', len(bright), 'G<17;', len(jobs), 'jobs;', len(todo), 'to do', flush=True)
    with mp.Pool(4) as p, open(OUT, 'a') as f:
        for i, r in enumerate(p.imap_unordered(one, todo, chunksize=2)):
            f.write(json.dumps({a: (bool(b) if isinstance(b, (bool, np.bool_)) else (float(b) if isinstance(b, np.floating) else (int(b) if isinstance(b, np.integer) else b))) for a, b in r.items()}) + '\n'); f.flush()
            if i % 50 == 0: print(i, 'done', flush=True)
    print('done')
