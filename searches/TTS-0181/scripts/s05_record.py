"""Verdicts rows for Carousel (TIC 300560295) from ../data. Usage: CODE_VERSION='<sha> claude-sonnet-5-5 searches/TTS-0181' python3 s05_record.py"""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
r = json.load(open(D + 'results.json')); b = json.load(open(D + 'boot_ccd_errors_only.json'))
TIC, DR4 = 300560295, 5268829762908402560
sig = 'TTC-0006 third star, 5.8-yr timing orbit'
run = vd.Run(sample='tts0181-carousel-dr4-epoch-orbit', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='none frozen: one-star orbit fit; forecast = cases/TTC-0006/case.yaml P4; shuffled-residual control in this run',
             source='searches/TTS-0181/README.md')
o = r['ours']
run.add(TIC, 'gaia.dr4_epoch_fit', 'info', value=f"P {o['P_yr']:.2f} yr, loop {o['a0']:.2f} mas, tilt {o['incl']:.2f} deg", gaia_dr3=DR4, signal_id=sig,
        reason=(f"Own orbit fitted from scratch to 66 DR4 passes (ESA bulk Parquet EpochAstrometryGoldenSample): period {o['P_d']:.0f} d "
                f"(95% {b['boot_P_d'][0]:.0f}-{b['boot_P_d'][2]:.0f}), e {o['e']:.3f}, photocentre loop {o['a0']:.2f} mas "
                f"({b['boot_a0_mas'][0]:.2f}-{b['boot_a0_mas'][2]:.2f}), tilt {o['incl']:.2f} deg ({b['boot_incl_deg'][0]:.2f}-{b['boot_incl_deg'][2]:.2f}); "
                f"chi2 {b['real_chi2']:.0f} for {b['dof']} dof; shuffled-residual control best improvement {b['null_dchi2_max']:.0f} vs real {b['real_dchi2']:.0f} (100 copies)"))
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value='period, loop inside forecast; tilt 0.2-1.4 deg above', gaia_dr3=DR4, signal_id=sig,
        reason='Forecast 5.79-5.85 yr, loop 6.6-7.5 mas, tilt 108.0-108.9: period and loop inside, tilt above (as Gaia own solution). Tier unchanged')
run.add(TIC, 'gaia.dr4_orbit_forecast', 'info', value=f"speed swing at least {r['K_min_kms']['0.855']:.1f} km/s", gaia_dr3=DR4, signal_id=sig,
        reason=f"Loop and parallax need a bright-star swing of at least {r['K_min_kms']['0.855']:.1f} km/s (85.5% light share), {r['K_min_kms']['0.95']:.1f} even at 95%; Gaia's own speed solution says 8.5 +- 0.6")
print(len(run.rows), 'rows ->', run.flush())
