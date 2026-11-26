"""Injection-recovery for the exocomet search. eval_inj_E.py cal.yaml real.jsonl inj.jsonl inj.csv out.csv
An injection is recovered if an event starts within 0.5 d of the injected start, passes every gate, and has
SES above the cutoff (cal ses_min, or argv[6]). Common-mode uses the real run's events for all other stars."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/work/exo'); import cometgates as CG, triage_E as TE
cal = CG.load(sys.argv[1]); cut = float(sys.argv[6]) if len(sys.argv) > 6 else cal['comet']['ses_min']
I = pd.read_csv(sys.argv[4])
Er, _, _ = TE.read(sys.argv[2]); Ei, _, _ = TE.read(sys.argv[3])
Ec = pd.concat([Er[~Er.tic.isin(I.tic)], Ei], ignore_index=True)
Ec['cm_p'] = TE.common_mode(Ec, cal['comet']['common_mode_win_d'])
Ei = Ec[Ec.tic.isin(I.tic)]
out = []
for r in I.itertuples():
    o = Ei[Ei.tic == r.tic]
    m = o[(np.abs(o.t0 - r.t0) < 0.5)].sort_values('ses', ascending=False)
    rec = dict(r._asdict()); rec.update(found=len(m) > 0, ses=np.nan, first_fail='not found')
    if len(m):
        e = m.iloc[0].to_dict()
        rec['ses'] = e['ses']
        if e['ses'] < cal['comet']['metrics_ses_min']:
            rec['first_fail'] = 'below metrics SES'
        else:
            n_rep = int(((o.ti == e['ti']) & (o.te == e['te']) & (o.ses >= cal['comet']['repeat_ses_frac'] * e['ses'])
                         & (np.abs(o.t0 - e['t0']) > 1.5)).sum())
            g = CG.comet_gates(e, e['cm_p'], cal, n_rep)
            ff = CG.first_fail(g, TE.ORDER)
            rec['first_fail'] = ff if ff else ('PASS' if e['ses'] > cut else 'below cutoff')
    out.append(rec)
D = pd.DataFrame(out); D.to_csv(sys.argv[5], index=False)
D['bin'] = pd.cut(D.depth, [1e-4, 3e-4, 1e-3, 3e-3, 1e-2])
print(D.groupby('bin', observed=True).first_fail.apply(lambda x: f'{(x=="PASS").sum()}/{len(x)}'))
print(D.first_fail.value_counts().to_dict())
