"""TTS-0304 (Q-0119): compare five eclipse-timing third-star orbits with Gaia DR4's own orbits. Measures only.
Source: ARI Heidelberg Gaia TAP (gaiadr4.*); ESA copy not needed (ARI answered every query).
Rule written before the numbers: MATCH if a DR4 'Orbital' solution has a period within 5% of the timing period.
Chance rate per star = share of all DR4 'Orbital' solutions (period 100-1600 d) lying within +-5% of that period."""
import io, json, sys, requests, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('tools'); import provenance
OUT = 'searches/TTS-0304/data'
def q(adql):
    r = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync", timeout=120,
        data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql))
    assert not r.text.startswith("<?xml"), r.text[:300]
    return pd.read_csv(io.StringIO(r.text))
# name, TIC, Gaia DR3 id, DR4 id (dr3_neighbourhood probable_match=1), timing P (d) and error (TTS-0074 fits/*.json), e, e_err
S = [("Chorus (TTC-0032)",470124714,2299096272724205184,2299096272724205184,764.634,6.547,0.181,0.124),
     ("BD+81 47",396486931,572053398600959872,572053398603065728,581.185,4.503,0.479,0.075),
     ("V919 Cep",434437489,2208837461981821056,2208837461981821056,681.942,11.393,0.228,0.084),
     ("HD 210055",270204401,6383172599951113088,6383172599951113088,1342.113,11.080,0.738,0.105),
     ("HD 228426",312230566,2060494205023380608,2060494205023380608,517.323,4.955,0.118,0.168)]
ids = ",".join(str(s[3]) for s in S)
nb = q(f"SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(str(s[2]) for s in S)})"); nb.to_csv(f'{OUT}/dr3_neighbourhood.csv', index=False)
tbo = q(f"SELECT source_id,solution_type,period,period_error,eccentricity,eccentricity_error,significance,t_periastron FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})"); tbo.to_csv(f'{OUT}/dr4_two_body_orbit.csv', index=False)
mo = q(f"SELECT source_id,period,solution_type FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({ids})"); mo.to_csv(f'{OUT}/dr4_multiple_orbits.csv', index=False)
gs = q(f"SELECT source_id,phot_g_mean_mag,parallax,ruwe,astrometric_excess_noise FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"); gs.to_csv(f'{OUT}/dr4_gaia_source.csv', index=False)
tot = int(q("SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit WHERE solution_type='Orbital' AND period BETWEEN 100 AND 1600").n[0])
run = vd.Run(sample='Q-0119-timing-vs-dr4', code_version='s01_dr4_vs_timing.py / claude-sonnet-5-5',
             threshold_version='period within 5% rule in searches/TTS-0304/README.md', source='searches/TTS-0304/README.md')
rows = []
for name, tic, d3, d4, P, Pe, e, ee in S:
    o = tbo[(tbo.source_id == d4) & (tbo.solution_type == 'Orbital')]
    m = mo[(mo.source_id == d4)]
    g = gs[gs.source_id == d4].iloc[0]
    n = int(q(f"SELECT COUNT(*) AS n FROM gaiadr4.nss_two_body_orbit WHERE solution_type='Orbital' AND period BETWEEN {P*0.95} AND {P*1.05}").n[0])
    r = dict(name=name, tic=tic, dr4_id=d4, timing_P=P, timing_P_err=Pe, timing_e=e, timing_e_err=ee, ruwe=g.ruwe, chance=n/tot)
    if len(o):
        o = o.iloc[0]; dP = o.period - P; sig = dP / (Pe**2 + o.period_error**2) ** .5
        r.update(dr4_P=o.period, dr4_P_err=o.period_error, dr4_e=o.eccentricity, dr4_sig=o.significance, dP=dP, dP_pct=100*dP/P, dP_sigma=sig,
                 match=abs(dP) <= 0.05*P, extra_orbit=';'.join(f'{a}:{b:.1f}' for a, b in zip(m.solution_type, m.period)))
        run.add(tic, 'gaia.dr4_orbit_forecast', 'pass' if r['match'] else 'fail', value=round(dP/P*100, 2), threshold=5,
                reason=f"DR4 Orbital P {o.period:.1f}+-{o.period_error:.1f} d vs timing P {P:.1f}+-{Pe:.1f} d ({dP:+.1f} d, {sig:+.1f} sigma); chance of a random DR4 orbit this close {n/tot:.3f}")
    else:
        r.update(match=None)
        why = f"DR4 has no 'Orbital' solution for this star (nss_two_body_orbit rows: {tbo[tbo.source_id==d4].solution_type.tolist()}; RUWE {g.ruwe:.1f})"
        run.add(tic, 'gaia.dr4_orbit_forecast', 'unmeasured', reason=why)
    rows.append(r)
df = pd.DataFrame(rows); df.to_csv(f'{OUT}/comparison.csv', index=False); print(df.T.to_string())
json.dump(dict(n_orbital_100_1600=tot, source='ARI Heidelberg Gaia TAP gaiadr4 (counts server side)'), open(f'{OUT}/control.json', 'w'))
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0304', inputs=[f'{OUT}/comparison.csv'], calibration=[], extra=dict(sample='Q-0119-timing-vs-dr4'), model='claude-sonnet-5-5')
