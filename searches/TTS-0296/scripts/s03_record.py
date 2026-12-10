"""Q-0114: verdicts rows (one per star) and provenance. Measures only; no DIPLO gate used or changed. Run from repo root with /opt/dv/bin/python."""
import os, sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('tools'); import provenance
D = 'searches/TTS-0296/data/'
df = pd.read_csv(D + 'rv_fits.csv')
run = vd.Run(sample='q0114-gaia-rv-swing', code_version=os.environ['CV'],
             threshold_version='none frozen: rule in searches/TTS-0296/data/RULE_WRITTEN_FIRST.md, written before the fit',
             source='searches/TTS-0296/README.md')
for r in df.itertuples():
    star = f'Gaia DR4 {r.source_id}'; sig = f'Gaia period {r.gaia_period:.5f} d'
    if r.verdict == 'NOT MEASURED':
        run.add(star, 'gaia.dr4_rv_swing', 'unmeasured', gaia_dr3=r.source_id, signal_id=sig,
                reason=f'{r.n_valid} valid Gaia DR4 epoch speeds (ESA bulk Spectroscopy/RvsEpochParametersSingle), under the 10 the rule needs; not a pass')
        continue
    up = r.K_gaia + 1.96*r.sigK_gaia
    txt = (f'{r.n_valid} valid speeds, K at Gaia period {r.K_gaia:.1f} +- {r.sigK_gaia:.1f} km/s, companion mass lower 95% bound {r.mjup_low_best:.0f} Jupiter masses '
           f'(edge-on, primary {r.M1:.2f} Sun{"" if r.flame_mass else ", assumed"}); scrambled copies calling star: {r.scr_star}/200')
    out = 'fail' if r.verdict in ('STAR', 'BROWN DWARF RANGE') else 'info'
    run.add(star, 'gaia.dr4_rv_swing', out, value=round(up, 2) if pd.notna(up) and up < 1e6 else None, threshold='rule written first: lower mass bound 80 / 13 Jupiter masses',
            gaia_dr3=r.source_id, signal_id=sig, reason=f'{r.verdict}: ' + txt)
print(len(run.rows), 'rows ->', run.flush())
S = json.load(open(D + 'rv_summary.json'))
provenance.write('searches/TTS-0296', inputs=[D + 'rv_fits.csv', D + 'rv_summary.json', D + 'RULE_WRITTEN_FIRST.md', D + 'rv_all.parquet'],
                 extra=dict(sample='q0114-gaia-rv-swing', unmeasured=S['n_not_measured'], verdict_runs=[run.run_id],
                            diplo_release=dict(version='0.17.2', git_sha='a58856ff74b462c035cce13fadcdd8be1f384814', source='pypi-latest', note='installed; no DIPLO gate or search used in this run'),
                            gaia_epoch_rv='ESA bulk Parquet Spectroscopy/RvsEpochParametersSingle (cdn.gea.esac.esa.int), Gaia DR4, HTTP range reads, 868 files',
                            primary_mass='Gaia DR3 astrophysical_parameters mass_flame, ESA TAP copy (Heidelberg TAP returned an error); 1.0 Sun assumed where absent',
                            planet_controls='NASA Exoplanet Archive pscomppars gaia_dr3_id, fetched 2026-12-09',
                            run_command='s01_bulk_all.py; s02_fit.py; s03_record.py'),
                 model='claude-sonnet-5-5')
