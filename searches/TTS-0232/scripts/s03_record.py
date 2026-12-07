"""Verdicts rows + provenance.json for TTS-0232 (H-184001). Measures only; no DIPLO gate or cutoff used or changed.
Usage: CODE_VERSION='<sha> claude-sonnet-5-5 searches/TTS-0232' python3 s03_record.py"""
import os, sys
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
assert vd.__file__.startswith('/mnt/project-files/shared-data'), vd.__file__
os.chdir('/home/user/transit-trials'); D = 'searches/TTS-0232/data/'
run = vd.Run(sample='hunch-H-184001', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: bar written in hunts/hunches/H-184001.md before the test',
             source='searches/TTS-0232/README.md')
sid = 'Gaia DR4 wobble 2001 d (HD 121271A)'
run.add(72643856, 'hunch.h184001_neighbour', 'info', signal_id=sid,
        reason='Hunch bar met (written first): one neighbour within 5 arcsec, Gaia 6176833918555679488 at 2.24 arcsec, 9.4% of the pair light, RUWE 2.28, flagged VARIABLE; it needs only a 0.42% brightness change to fake the 0.89 mas loop. Bound pair (nss_resolved_pair ResolvedPairAcceleration, 37.9 AU). Information only, not a gate')
run.add(72643856, 'hunch.h184001_period', 'unmeasured', signal_id=sid,
        reason='Neighbour G flux 0.64 +- 0.06% at 2001 d (needed 0.42%) but scatter 1.9% vs quoted 0.35% error, only 0.92 of one cycle covered: cannot tell a repeat from drift')
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0232', inputs=[D + f for f in ['neighbours_5arcsec.csv', 'orbit_row.csv', 'resolved_pair_row.csv',
                 '6176833914259261568.parquet', '6176833918555679488.parquet', 'brightness_check_output.txt']],
                 extra=dict(sample='hunch-H-184001', unmeasured=1, verdict_runs=[run.run_id] if hasattr(run, 'run_id') else [],
                            gaia_tap='ESA TAP gea.esac.esa.int/tap-server, gaiadr4 schema (answered, no mirror needed)',
                            gaia_epoch_photometry='ESA bulk Parquet Photometry/EpochPhotometry, HTTP range reads'),
                 model='claude-sonnet-5-5')
