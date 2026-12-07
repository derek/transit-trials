"""Verdicts rows for TIC 99146025 (curiosity C-0012 follow-up, Gaia DR4 epoch speeds) and provenance.json.
Measures only; no DIPLO gate or cutoff used or changed. Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0229' python3 s04_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
assert vd.__file__.startswith('/mnt/project-files/shared-data'), vd.__file__
os.chdir('/home/user/transit-trials'); D = 'searches/TTS-0229/data/'
R = json.load(open(D + 'rv_result.json'))
run = vd.Run(sample='curiosity-C-0012', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: rule in searches/TTS-0229/data/RULE_WRITTEN_FIRST.md, written before the fit',
             source='searches/TTS-0229/README.md')
sid = 'TTS-0192 3.0153 d dip (Gaia-TROI-01004)'
lo, med, hi = R['M2_msun']
run.add(99146025, 'gaia.dr4_rv_swing', 'fail', value=round(R['K_kms'] + 1.96*R['K_err'], 2), threshold='a planet swings ~0.1 km/s per Jupiter mass',
        signal_id=sid,
        reason=(f"Gaia DR4 epoch RVs (ESA bulk Spectroscopy/RvsEpochParametersSingle, {R['n_valid']} valid of 84): fitted at the TESS ephemeris, "
                f"K = {R['K_kms']:.1f} +- {R['K_err']:.1f} km/s (value = 95% upper bound), extra scatter {R['jitter_kms']:.0f} km/s fitted; speeds alone peak at "
                f"{R['blind_best_P']:.5f} d (0 of {R['scrambled_n']} scrambled copies reach it); crossing {R['crossing_offset_orbits']:.3f} orbit from mid-dip, falling as a companion in front requires. "
                f"Companion {med:.2f} Msun (95% {lo:.2f}-{hi:.2f}), edge-on, TIC mass 1.37 +- 20%: a red dwarf, not a planet"))
run.add(99146025, 'gaia.dr4_nss', 'info', signal_id=sid,
        reason='No row for this source in Gaia DR4 RvsTwoBodyOrbit (ESA bulk files); other non-single-star tables not read in this search')
run.add(99146025, 'verdict', 'fail', signal_id=sid,
        reason=f'curiosity C-0012 explained: an eclipsing pair, a red dwarf of {med:.2f} Msun (95% {lo:.2f}-{hi:.2f}) on the 3.0153 d orbit, from Gaia DR4 speeds; planet verdict unchanged (ruled out, TTS-0192)')
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0229', inputs=[D + 'gaia_dr4_epoch_rv_2931066178799941888.parquet', 'searches/TTS-0224/data/tess_ephemeris.json',
                 D + 'tic82_vizier_harvard.tsv', D + 'rv_result.json'],
                 extra=dict(sample='curiosity-C-0012', unmeasured=0, verdict_runs=[run.run_id] if hasattr(run, 'run_id') else [],
                            gaia_epoch_rv='ESA bulk Parquet Spectroscopy/RvsEpochParametersSingle (cdn.gea.esac.esa.int), Gaia DR4, HTTP range reads',
                            gaia_rv_orbit='ESA bulk Parquet Spectroscopy/RvsTwoBodyOrbit: no row',
                            tic='TIC v8.2 (IV/39) via VizieR Harvard copy (MAST catalogue API gave an empty answer)',
                            run_command='s01_gaia_bulk.py Spectroscopy/RvsEpochParametersSingle 2931066178799941888 _data_file_sizes.txt data/...parquet; s02_fit.py; s03_figure.py; s04_record.py'),
                 model='claude-opus-5-5')
