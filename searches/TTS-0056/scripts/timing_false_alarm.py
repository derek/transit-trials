"""How often does noise alone beat the star-timing rule "5 times the largest of 12 fakes"? (METHOD_AUDIT finding 11)

Uses fakes already made by the round-2 timing search (searches/TTS-0060): each fake is the star's own eclipse
copied into a quiet part of its own light curve at a constant period, so any wobble measured on it is noise.
  1. Leave one out (data/ceiling12.csv, 43 shortlisted stars with up to 12 fakes each): take each fake in turn as
     if it were the "real" signal and ask whether it is at least 5 times the largest of the star's other fakes.
     Every such case is a false alarm of the rule. It is judged against 11 fakes, not 12, which can only make
     false alarms more likely, so the rate is an upper estimate.
  2. The same question at smaller factors (2, 3, 4), to show how much room the factor 5 has.
  3. Sample null (data/null_sample_all.csv, one fake per star): how many stars' single fake wobble reaches one
     fifth of each claimed signal's size, the comparison the audit asked for.
Sizes are peak-to-peak wobbles in minutes (column ptp), the quantity the 5x rule uses (data/ceiling_result.csv).
   python3 scripts/timing_false_alarm.py   -> data/timing_false_alarm.json"""
import json, math, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(ROOT, 'searches', 'TTS-0060', 'data')
CLAIMED = {'TIC 237290473 (Waltz)': 237290473, 'TIC 255921197 (Anchor)': 255921197, 'TIC 233193944 (Beacon)': 233193944}


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def main():
    c = pd.read_csv(os.path.join(SRC, 'ceiling12.csv')).dropna(subset=['ptp'])
    res = pd.read_csv(os.path.join(SRC, 'ceiling_result.csv')).set_index('tic')
    out = dict(source=['searches/TTS-0060/data/ceiling12.csv', 'searches/TTS-0060/data/ceiling_result.csv',
                       'searches/TTS-0060/data/null_sample_all.csv'], stars=int(c.tic.nunique()), fakes=int(len(c)))
    loo = {}
    for factor in (2, 3, 4, 5):
        k = n = 0; stars = set()
        for tic, g in c.groupby('tic'):
            v = list(g.ptp)
            if len(v) < 6:
                continue                       # too few fakes to judge one against the rest: not counted
            for i, x in enumerate(v):
                rest = max(v[:i] + v[i + 1:]); n += 1
                if rest > 0 and x >= factor * rest:
                    k += 1; stars.add(int(tic))
        loo[str(factor)] = dict(false_alarms=k, trials=n, rate=round(k / n, 4), range95=wilson(k, n),
                                stars_with_one=len(stars), stars=sorted(stars))
    out['leave_one_out'] = loo
    s = pd.read_csv(os.path.join(SRC, 'null_sample_all.csv'))
    s = s[s.ptp.notna()]
    out['sample_null'] = dict(stars=int(len(s)), ptp_median_min=round(float(s.ptp.median()), 3),
                              ptp_95_min=round(float(s.ptp.quantile(0.95)), 3), ptp_max_min=round(float(s.ptp.max()), 2))
    cl = {}
    for name, tic in CLAIMED.items():
        real = float(res.loc[tic, 'p_ptp']); fifth = real / 5
        k = int((s.ptp >= fifth).sum())
        cl[name] = dict(real_ptp_min=round(real, 2), largest_of_own_fakes_min=round(float(res.loc[tic, 'fake_ptp_max']), 3),
                        ratio=round(float(res.loc[tic, 'ratio']), 1), stars_whose_fake_reaches_a_fifth=k,
                        of=int(len(s)), range95=wilson(k, len(s)))
    out['claimed'] = cl
    json.dump(out, open(os.path.join(HERE, '..', 'data', 'timing_false_alarm.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
