"""Score the held-out check (holdout.split_half) before it may change a verdict (METHOD_AUDIT finding 6).

The check asks one thing: is the dip real, i.e. does it come back in data that had no say in its timing? So it
is scored on two kinds of signal, with the frozen settings of deep_tests (nothing is tuned here):
  real   settled small TOIs of the answer key (searches/TTS-0055), development half only, measured at the TOI
         period. Known planets AND known false positives both count as real dips: a false positive of that list is
         nearly always a real eclipse on the wrong star or of the wrong kind, which this check is not meant to
         catch. A "fail" here is a real signal the check would wrongly rule out; "unmeasured" is one it would
         hold back if a pass were required.
  noise  the same stars turned upside down and searched in the usual way. The three strongest signals of each
         upside-down search are measured and put through the check. They are noise by construction, and they were
         picked using all the data, which is what a false alarm of the search looks like. A "pass" here is noise
         the check would wave through.
Rows whose measurement wandered off the TOI period (alias_jump) are left out, as in the scorecard. The locked half
of the answer key is never read.
   python3 scripts/holdout_score.py run       -> data/holdout_score.jsonl (resumable; committed gzipped)
   python3 scripts/holdout_score.py summary   -> data/holdout_score.json"""
import sys, os, json, gzip, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
DATA = os.path.join(HERE, '..', 'data'); PATH = os.path.join(DATA, 'holdout_score.jsonl')
KEY = os.path.join(ROOT, 'searches', 'TTS-0055', 'data', 'answer_key_small.jsonl.gz')
N_NULL = 3


def rows():
    import scorecard as sc
    out = []
    for line in gzip.open(KEY, 'rt'):
        r = json.loads(line)
        if sc.dev_half(r['tic']) and not r['alias_jump']:
            out.append(r)
    return out


def _res(check, det):
    ways = [det.get(k) for k in ('earlier_predicts_later', 'later_predicts_earlier') if isinstance(det.get(k), dict)]
    ok = [w for w in ways if w.get('ok')]
    return dict(outcome=check.outcome, reason=check.reason[:200], n_transits=det.get('n_transits'),
                snr_weaker=min((w['snr_heldout'] for w in ok), default=None),
                snr_expected=min((w['snr_expected'] for w in ok), default=None))


def one(r):
    import gates
    from transit import data, periodic, vet, holdout
    from transit.outcome import jsonable
    cfg = gates.load('deep_tests', 6)['holdout']
    out = dict(tic=r['tic'], group=r['group'], toi=r['toi'], snr=r['V'].get('snr'), ntr=r['V'].get('ntr'))
    try:
        L = data.load(r['tic']); st = data.star(r['tic'], gaia=False)
        t, f, sd, _ = periodic.prep(L, star=st)
        out['real'] = _res(*holdout.run(t, f, sd, r['V'], cfg))
        pin = periodic.prep(L, invert=True, star=st)
        res = periodic.search(L, st, invert=True, prepped=pin)
        out['noise'] = []
        for p in res['peaks'][:N_NULL]:
            try:
                V = vet.measure(L, st, p, prepped=pin, invert=True)
                o = _res(*holdout.run(pin[0], pin[1], pin[2], V, cfg))
                o.update(P=V.get('P'), sde=V.get('sde'), snr=V.get('snr'), ntr=V.get('ntr'))
            except Exception as e:
                o = dict(outcome='unmeasured', reason=f'{type(e).__name__}: {e}'[:200], error=True)
            out['noise'].append(o)
    except Exception as e:
        out['error'] = f'{type(e).__name__}: {e}'[:300]
    return jsonable(out)


def run():
    from multiprocessing import Pool
    done = set()
    if os.path.exists(PATH):
        for line in open(PATH):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if 'error' not in r:
                done.add(r['tic'])
    todo = [r for r in rows() if r['tic'] not in done]
    with Pool(4) as p, open(PATH, 'a') as fh:
        for r in p.imap_unordered(one, todo, chunksize=1):
            fh.write('\n' + json.dumps(r) + '\n'); fh.flush()


def wilson(k, n, z=1.96):
    if not n:
        return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def summary():
    R = {}
    for line in (open(PATH) if os.path.exists(PATH) else gzip.open(PATH + '.gz', 'rt')):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if 'error' not in r or r['tic'] not in R:
            R[r['tic']] = r
    def tally(items):
        n = len(items); c = {o: sum(x['outcome'] == o for x in items) for o in ('pass', 'fail', 'unmeasured')}
        return dict(n=n, **c, **{f'{o}_range95': wilson(c[o], n) for o in c})
    good = [r for r in R.values() if 'error' not in r]
    out = dict(source='searches/TTS-0055/data/answer_key_small.jsonl.gz (development half, alias_jump rows left out)',
               settings='calibration/deep_tests_v6.yaml holdout block, unchanged', stars=len(R),
               stars_not_measured=len(R) - len(good),
               real_planets=tally([r['real'] for r in good if r['group'] == 'planet']),
               real_false_positives=tally([r['real'] for r in good if r['group'] == 'fp']),
               real_all=tally([r['real'] for r in good]),
               noise_strongest=tally([r['noise'][0] for r in good if r['noise']]),
               noise_top3=tally([x for r in good for x in r['noise']]))
    strong = [r['real'] for r in good if (r.get('snr') or 0) >= 10 and (r.get('ntr') or 0) >= 8]
    out['real_strong_snr10_8dips'] = tally(strong)
    out['real_fails'] = [dict(tic=r['tic'], toi=r['toi'], group=r['group'], reason=r['real']['reason']) for r in good if r['real']['outcome'] == 'fail']
    out['noise_passes'] = [dict(tic=r['tic'], P=x.get('P'), sde=x.get('sde'), snr=x.get('snr'), reason=x['reason']) for r in good for x in r['noise'] if x['outcome'] == 'pass']
    json.dump(out, open(os.path.join(DATA, 'holdout_score.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    {'run': run, 'summary': summary}[sys.argv[1]]()
