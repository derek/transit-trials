"""How the Gaia DR4 black-hole search's dark-mass bar (GB1) moves if the orbit parallaxes need a zero-point shift.
Inputs: the day-one run's scored.csv and cheap.csv (project folder discovery-gaia-dr4/blackholes/dr4_run/).
fM scales as parallax^-3 at fixed a0 and period, so fM_lo2s_new = fM_lo2s * (p/(p+shift))^3. The bar is the smallest
fM_lo2s among stars that passed GB1 in the real run."""
import sys, pandas as pd
RUN = sys.argv[1]; OUT = sys.argv[2]
s = pd.read_csv(f"{RUN}/scored.csv", usecols=["source_id","parallax","parallax_error","fM","fM_lo2s","period"])
c = pd.read_csv(f"{RUN}/cheap.csv", usecols=["source_id","GB0","GB1","GB2","cheap_pass"])
t = pd.read_csv(f"{RUN}/tiers.csv", usecols=["source_id","tier"])
d = s.merge(c, on="source_id")
bar = d[(d.GB0=="pass")&(d.GB1=="pass")].fM_lo2s.min()
p = d[(d.GB0=="pass")&(d.GB1=="pass")].merge(t, on="source_id", how="left").copy()
for sh in (0.017, 0.052, 0.059):
    p[f"fM_lo2s_plus{sh}"] = p.fM_lo2s * (p.parallax/(p.parallax+sh))**3
    p[f"below_bar_plus{sh}"] = p[f"fM_lo2s_plus{sh}"] < bar
p["bar"] = bar
p.round(3).to_csv(OUT, index=False)
print("bar", round(bar,3), {sh: int(p[f'below_bar_plus{sh}'].sum()) for sh in (0.017,0.052,0.059)}, "of", len(p))
