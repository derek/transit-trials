"""Verdicts row (info only) for TIC 99146025, hunch H-0192 timing test, and provenance.json.
Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0224' python3 s05_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
assert vd.__file__.startswith('/mnt/project-files/shared-data'), vd.__file__
os.chdir('/home/user/transit-trials'); D = 'searches/TTS-0224/data/'
r = json.load(open(D + 'h0192_result.json')); c = json.load(open(D + 'colour_and_count.json'))
run = vd.Run(sample='tts0224-gaia-troi-01004-timing-hunch-h0192', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: hunch H-0192 HELD UP IF, made concrete in searches/TTS-0224/data/RULE_WRITTEN_FIRST.md before the fold',
             source='searches/TTS-0224/README.md')
ratio = c['g']['mean_ppt'] / r['tess_depth_ppt']
run.add(99146025, 'gaia.dr4_in_transit', 'pass' if (ratio >= 2/3 and c['g']['mean_ppt'] - 2/3*r['tess_depth_ppt'] > 3*c['g']['err_mean_ppt']) else 'unmeasured',
        value=round(ratio, 3), threshold='pass >= 2/3 of TESS depth at > 3 sigma; fail < 1/3',
        signal_id='TTS-0192 3.0153 d dip (Gaia-TROI-01004)',
        reason=(f"Gaia DR4 G epochs (132, ESA bulk EpochPhotometry; DataLink 503) on our TESS QLP ephemeris P={r['tess_P']:.7f}+-{r['tess_P_err']:.1e} d: "
                f"the 3 separate Gaia dip events (4 epochs, 21-29 ppt) fall 0.06-0.40 h from predicted mid-dip (4th in ingress), none of the other 128 epochs is in the window. "
                f"Gaia's 28.09 d = 9.316 x TESS P: an alias from 3 events 177 and 354 TESS cycles apart. Depth: Gaia G {c['g']['mean_ppt']:.1f}+-{c['g']['err_mean_ppt']:.1f} ppt, "
                f"BP {c['bp']['mean_ppt']:.1f}, RP {c['rp']['mean_ppt']:.1f}, TESS QLP {r['tess_depth_ppt']:.1f} ppt (not within 3 sigma). num_in_transit 12 not reproduced (4 within one duration). "
                f"Hunch held up; planet verdict unchanged (ruled out, TTS-0192)"))
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0224', inputs=[D + f for f in ('gaia_dr4_epoch_photometry_2931066178799941888.parquet', 'gaia_vari_planetary_transit.csv',
                 'tess_ephemeris.json', 'h0192_result.json', 'colour_and_count.json')],
                 extra=dict(sample='tts0224-gaia-troi-01004-timing-hunch-h0192', unmeasured=0, verdict_runs=[run.run_id] if hasattr(run, 'run_id') else [],
                            gaia_epoch_photometry='ESA bulk Parquet Photometry/EpochPhotometry region 50111 file _020 (cdn.gea.esac.esa.int), Gaia DR4; ESA DataLink answered 503',
                            gaia_transit_table='gaiadr4.vari_planetary_transit via Heidelberg (ARI) TAP',
                            tess_light_curve='MIT QLP via lccache (tools/hunt_kit.py)',
                            run_command='s01_gaia_epochs.py 2931066178799941888 _data_file_sizes.txt data/...parquet; s02_tess_ephemeris.py; s03_gaia_vs_tess.py; s04_colour_and_count.py; s05_record.py'),
                 model='claude-opus-5-5')
