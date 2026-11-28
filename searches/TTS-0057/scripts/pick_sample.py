"""Draw the blind-test sample and seal the answer key (rules: prereg/PREREGISTRATION.md).

    python3 pick_sample.py --small-key answer_key_small.jsonl.gz --verdicts verdicts.pkl

Writes data/sample.csv (no labels) into the repo and answer_key.json into the project folder only.
Prints counts and hashes, never the mapping from blind id to label.
"""
import argparse, glob, gzip, hashlib, json, os, re, secrets, sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(FOLDER, '..', '..'))
PREREG = os.path.join(FOLDER, 'prereg', 'PREREGISTRATION.md')
SEALED = '/mnt/project-files/blind-test/TTS-0057/sealed'
N_PER_CLASS = 20
STUDY_RUNS = ('2026-11-26_toi-answer-key-vetting-study_7e83d5', '2026-11-26_toi-answer-key-vetting-study_ff7c3c')
GAIA_RUNS = ('2026-11-27_gaia-ruleout-2026-11-27_',)      # Gaia-only use of the held-out half (named in the prereg)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def tics_in_csv(path):
    df = pd.read_csv(path)
    for c in df.columns:
        if c.lower() in ('tic', 'tic id', 'tic_id'):
            return set(pd.to_numeric(df[c], errors='coerce').dropna().astype(int))
    return set(pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().astype(int)) if df.columns[0] == 'tic' else set()


def excluded(small_key, verdicts):
    ex = {}
    def add(name, s):
        ex[name] = set(int(x) for x in s)
    ka = json.load(open(os.path.join(ROOT, 'tests', 'vetting_known_answers.json')))['cases']
    add('tests/vetting_known_answers.json', [c['tic'] for c in ka])
    for d in ('searches/TTS-0013/data', 'searches/TTS-0053/data'):
        s = set()
        for p in glob.glob(os.path.join(ROOT, d, '*.csv')):
            s |= tics_in_csv(p)
        add(d + '/*.csv', s)
    add('searches/TTS-0043/data/feasibility.jsonl',
        [json.loads(l)['tic'] for l in open(os.path.join(ROOT, 'searches/TTS-0043/data/feasibility.jsonl')) if l.strip()])
    add('audit answer_key_small', [json.loads(l)['tic'] for l in gzip.open(small_key, 'rt') if l.strip()])
    s = set()
    for p in glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml')):
        s |= set(int(m) for m in re.findall(r'(?i)(?:TIC[\s_-]*|tic:\s*)(\d{5,10})', open(p).read()))
    add('cases/*/case.yaml', s)
    V = pd.read_pickle(verdicts)
    keep = V.run_id.isin(STUDY_RUNS) | V.run_id.str.startswith(GAIA_RUNS)
    add('verdicts table, other runs', pd.to_numeric(V.loc[~keep, 'tic'], errors='coerce').dropna().astype(int))
    measured = V[(V.run_id == STUDY_RUNS[0]) & (V.test == 'vet.snr') & (V.outcome != 'unmeasured')]
    return ex, set(pd.to_numeric(measured.tic, errors='coerce').dropna().astype(int))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--small-key', required=True)
    ap.add_argument('--verdicts', required=True, help='pickle of verdicts.table()')
    ap.add_argument('--dry-run', action='store_true', help='print the eligibility funnel only; draw nothing')
    ap.add_argument('--toi', default=None, help='pickle of lccache.toi_table() (default: fetch)')
    a = ap.parse_args()

    h = sha(PREREG)
    seed = int(h[:16], 16)
    print('prereg sha256', h, 'seed', seed)

    key = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0011/data/answer_key.csv'))
    if a.toi:
        toi = pd.read_pickle(a.toi); fetched = toi.attrs.get('fetched_utc', 'unknown')
    else:
        sys.path.insert(0, '/mnt/project-files/shared-data')
        import lccache as lc
        toi = lc.toi_table(); fetched = toi.attrs.get('fetched_utc')
    print('live TOI list fetched_utc', fetched)

    ex, measured = excluded(a.small_key, a.verdicts)
    n_toi = toi.groupby('TIC ID').size()
    live = toi.set_index('TOI')['TFOPWG Disposition']

    k = key.copy()
    steps = [('settled TOIs in the answer key', np.ones(len(k), bool))]
    steps.append(('held-out half', k.split == 'holdout'))
    steps.append(('CP, KP or FP', k['TFOPWG Disposition'].isin(['CP', 'KP', 'FP'])))
    steps.append(('same disposition in live list', k.TOI.map(live) == k['TFOPWG Disposition']))
    steps.append(('one TOI on the star', k.tic.map(n_toi) == 1))
    steps.append(('0.5 <= P <= 100 d, t0 and duration given',
                  k.P.between(0.5, 100) & k.t0_btjd.notna() & k.dur_h.gt(0)))
    steps.append(('measured by the vetting-test study', k.tic.isin(measured)))
    for name, s in ex.items():
        steps.append((f'not in {name}', ~k.tic.isin(s)))
    m = np.ones(len(k), bool)
    funnel = []
    print('\nEligibility funnel (planets / false positives):')
    for name, s in steps:
        m &= np.asarray(s, bool)
        sub = k[m]
        funnel.append((name, int((sub.label == 1).sum()), int((sub['TFOPWG Disposition'] == 'FP').sum())))
        print(f'  {name:55s} {int((sub.label == 1).sum()):5d} / {int(((sub.label == 0) & (sub["TFOPWG Disposition"] == "FP")).sum()):5d}')
    elig = k[m].sort_values('tic')
    if a.dry_run:
        return

    rng = np.random.default_rng(seed)
    pl = elig[elig.label == 1]; fp = elig[elig['TFOPWG Disposition'] == 'FP']
    if len(pl) < N_PER_CLASS or len(fp) < N_PER_CLASS:
        sys.exit('not enough eligible stars')
    pick = pd.concat([pl.iloc[np.sort(rng.choice(len(pl), N_PER_CLASS, replace=False))],
                      fp.iloc[np.sort(rng.choice(len(fp), N_PER_CLASS, replace=False))]])
    pick = pick.iloc[rng.permutation(len(pick))].reset_index(drop=True)
    pick['blind_id'] = [f'BT-{i + 1:02d}' for i in range(len(pick))]

    sample = pick[['blind_id', 'tic', 'P', 't0_btjd', 'dur_h', 'depth_ppm_toi']].rename(columns={'depth_ppm_toi': 'depth_ppm'})
    out = os.path.join(FOLDER, 'data', 'sample.csv')
    sample.to_csv(out, index=False)

    os.makedirs(SEALED, exist_ok=True)
    kp = os.path.join(SEALED, 'answer_key.json')
    if os.path.exists(kp):
        sys.exit(f'{kp} exists: the key is sealed once and never rewritten')
    rows = [dict(blind_id=r.blind_id, tic=int(r.tic), toi=float(r.TOI), disposition=r['TFOPWG Disposition'],
                 label='planet' if r.label == 1 else 'false_positive', kind=r.subtype,
                 followup_decided=bool(r.followup_decided)) for _, r in pick.iterrows()]
    doc = dict(salt=secrets.token_hex(32), prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched,
               answer_key_source='searches/TTS-0011/data/answer_key.csv', stars=rows)
    with open(kp, 'w') as fh:
        json.dump(doc, fh, indent=1)
    os.chmod(kp, 0o444)
    summary = dict(prereg_sha256=h, seed=seed, toi_list_fetched_utc=fetched, sample_sha256=sha(out),
                   answer_key_sha256=sha(kp), eligible_planets=len(pl), eligible_false_positives=len(fp),
                   funnel_planets_fps=funnel)
    json.dump(summary, open(os.path.join(FOLDER, 'data', 'draw.json'), 'w'), indent=1)
    print('\nsample.csv sha256      ', summary['sample_sha256'])
    print('answer_key.json sha256 ', summary['answer_key_sha256'])
    print(f'eligible: {len(pl)} planets, {len(fp)} false positives; drawn {N_PER_CLASS} + {N_PER_CLASS}')


if __name__ == '__main__':
    main()
