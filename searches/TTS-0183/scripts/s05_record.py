"""Verdicts rows for Jitter (TIC 167208380) from ../data. Usage: CODE_VERSION='<sha> claude-sonnet-5-5 searches/TTS-0183' python3 s05_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
r = json.load(open(D + 'results.json')); b = json.load(open(D + 'boot_ccd_errors_only.json'))
TIC, DR4 = 167208380, 5283302527088185344
sig = 'TTC-0004 third star, 907-d timing orbit'
run = vd.Run(sample='tts0183-jitter-dr4-epoch-orbit', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: one-star orbit fit; forecast = cases/TTC-0004/case.yaml P1, P4; shuffled-residual control in this run',
             source='searches/TTS-0183/README.md')
o = r['ours']; bl = r['beta_range']
run.add(TIC, 'gaia.dr4_epoch_fit', 'info', value=f"P {o['P_d']:.1f} d, loop {o['a0']:.3f} mas, tilt {o['incl']:.2f} deg", gaia_dr3=DR4, signal_id=sig,
        reason=(f"Own orbit fitted from scratch to {b['n_pass']} DR4 passes (ESA bulk Parquet EpochAstrometryGoldenSample): period {o['P_d']:.1f} d "
                f"(95% {b['boot_P_d'][0]:.1f}-{b['boot_P_d'][2]:.1f}), e {o['e']:.3f}, loop {o['a0']:.3f} mas "
                f"({b['boot_a0_mas'][0]:.3f}-{b['boot_a0_mas'][2]:.3f}), tilt {o['incl']:.2f} deg ({b['boot_incl_deg'][0]:.2f}-{b['boot_incl_deg'][2]:.2f}); "
                f"chi2 {b['real_chi2']:.0f} for {b['dof']} dof (high: errors likely understated); shuffled-residual control best improvement {b['null_dchi2_max']:.0f} vs real {b['real_dchi2']:.0f} (100 copies)"))
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value='period, eccentricity, loop inside forecast; tilt 0.9 deg above its top', gaia_dr3=DR4, signal_id=sig,
        reason=f"Timing model P 905.7-907.6 d, e 0.514-0.533, loop 0.88-1.04 mas, tilt 111.7-115.1 deg: period, e and loop inside; tilt {o['incl']:.2f} deg is 0.9 above the top but our resampling range ({b['boot_incl_deg'][0]:.1f}-{b['boot_incl_deg'][2]:.1f}) overlaps. Tier unchanged")
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value=f"third star light share {bl[1]*100:.0f}% ({bl[0]*100:.0f}-{bl[2]*100:.0f}%)", gaia_dr3=DR4, signal_id=sig,
        reason="Loop 0.98 mas with the model's masses (third star 0.83 Suns, F star 1.45 +-0.1 assumed) and Gaia parallax implies the third star gives about 4% of the light, inside the 3-8% the forecast assumed; depends on model masses")
print(len(run.rows), 'rows ->', run.flush())
