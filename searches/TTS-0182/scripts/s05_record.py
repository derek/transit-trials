"""Verdicts rows for Metronome (TIC 55369219) from ../data. Usage: CODE_VERSION='<sha> claude-sonnet-5-5 searches/TTS-0182' python3 s05_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
r = json.load(open(D + 'results.json')); b = json.load(open(D + 'boot_ccd_errors_only.json'))
TIC, DR4 = 55369219, 4760746504864058112
sig = 'TTC-0002 third star, 622.8-d timing orbit'
run = vd.Run(sample='tts0182-metronome-dr4-epoch-orbit', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: one-star orbit fit; forecast = cases/TTC-0002/case.yaml P1, P4; shuffled-residual control in this run',
             source='searches/TTS-0182/README.md')
o = r['ours']; bl = r['beta_range']
run.add(TIC, 'gaia.dr4_epoch_fit', 'info', value=f"P {o['P_d']:.1f} d, loop {o['a0']:.3f} mas, tilt {o['incl']:.2f} deg", gaia_dr3=DR4, signal_id=sig,
        reason=(f"Own orbit fitted from scratch to 71 DR4 passes (ESA bulk Parquet EpochAstrometryGoldenSample): period {o['P_d']:.1f} d "
                f"(95% {b['boot_P_d'][0]:.1f}-{b['boot_P_d'][2]:.1f}), e {o['e']:.3f}, photocentre loop {o['a0']:.3f} mas "
                f"({b['boot_a0_mas'][0]:.3f}-{b['boot_a0_mas'][2]:.3f}), tilt {o['incl']:.2f} deg ({b['boot_incl_deg'][0]:.2f}-{b['boot_incl_deg'][2]:.2f}); "
                f"chi2 {b['real_chi2']:.0f} for {b['dof']} dof; shuffled-residual control best improvement {b['null_dchi2_max']:.0f} vs real {b['real_dchi2']:.0f} (100 copies)"))
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value='period, eccentricity, loop inside forecast; tilt 2.4 deg above the three-star model', gaia_dr3=DR4, signal_id=sig,
        reason=f"Timing model 622.86 +- 0.23 d, e 0.283, loop 1.2-2.2 mas (most likely 1.6), outer tilt 79.47 +- 0.28 deg: period, e and loop inside; tilt {o['incl']:.2f} deg is 2.4 deg higher (equal to the eclipsing pair's own 81.59). Tier unchanged")
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value=f"third star light share {bl[1]*100:.0f}% ({bl[0]*100:.0f}-{bl[2]*100:.0f}%)", gaia_dr3=DR4, signal_id=sig,
        reason="Loop 1.22 mas with the model's masses and Gaia parallax implies the third star gives 13% of the system's light (a 1.05-Sun star: about 15%); depends on the model masses; eclipse shapes prefer less, total brightness more")
print(len(run.rows), 'rows ->', run.flush())
