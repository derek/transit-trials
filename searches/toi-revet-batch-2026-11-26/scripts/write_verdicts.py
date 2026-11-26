"""One verdicts-table row per star and test for the batch re-vet (run once; rows are never edited, only superseded).
Values are read from each case's data/ files; reasons summarise them in words."""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
R = '/home/user/transit-trial/cases'
def J(t, f): return json.load(open(f'{R}/TIC{t}/data/{f}'))
CV = 'toi-revet batch scripts 2026-11-26 (searches/toi-revet-batch-2026-11-26/scripts);model=claude-opus-5-5'
TV = 'periodic_gates_v2 + vetting_gates_v1 + case rules (PROCESS_NOTES.md)'
run = vd.Run('toi-revet-batch', code_version=CV, threshold_version=TV, source='transit-trial searches/toi-revet-batch-2026-11-26')
O = {  # tic: list of (test, outcome, value, threshold, reason)
 45636452: [('gaia.companion', 'fail', 0.60, 'no NSS orbit at the transit period', 'Gaia DR3 SB1 P 26.668+-0.013 d = transit P (ratio 1.0005), K 34.7 km/s, e 0.50: companion >= 0.60 Msun'),
            ('gaia.rv_epoch_scatter', 'fail', 17.22, '<= 8.4157 km/s', 'vetting_gates_v1'),
            ('stellar.density_match', 'fail', 9.4, 'consistent with 0.95 g/cc', 'grazing fit (b~1.06), fit density 9.4 vs own 0.95 g/cc'),
            ('pixel.host', 'pass', None, None, 'target best; next star worse by dchi2 94; both injection controls pass'),
            ('verdict', 'fail', None, None, 'Ruled out: eclipsing binary (Gaia SB1 orbit at the transit period)')],
 307036187: [('pixel.host', 'fail', 21.8, 'target best by dchi2 > 9', 'best host Gaia DR3 5221291067715631488 (G 17.9, 12.2"); target worse by dchi2 21.8 over 12 sectors; target-injection control returns on target (margin 31)'),
             ('pixel.faint_neighbour', 'fail', 0.104, 'eclipse needed < 100%', 'that star needs a ~10% eclipse'),
             ('stellar.density_match', 'pass', 0.68, 'consistent with 0.35 g/cc', 'SPOC fit density 0.68 (0.24-1.0)'),
             ('verdict', 'fail', None, None, 'Ruled out: dip is on a G 17.9 star 12" away')],
 384482338: [('pixel.host', 'pass', 52.3, 'next star dchi2 > 9', 'target best over 7 sectors; both controls pass'),
             ('pixel.faint_neighbour', 'pass', 0, 0, 'every bright-enough Gaia star excluded by pixels; 6 also by own light curves'),
             ('stellar.density_match', 'pass', 0.19, 'consistent with 0.18 g/cc', 'b 0.31'),
             ('stellar.ellipsoidal', 'unmeasured', 30.1, '< 13 Mjup', '47+-40 ppm: < ~30 Mjup; excludes a star, not a brown dwarf; 300 ppm injection recovered at 341'),
             ('fpp.triceratops', 'fail', 0.088, '< 0.015 to validate', 'raw 0.20-0.27 (3 seeds); 0.06-0.09 after removing EB/EBx2P (ellipsoidal) and NTP/NEB/NEBx2P (pixels)'),
             ('verdict', 'pass', None, None, 'Survives every desk test: ~13.9 Re on an evolved 2.3 Rsun star; needs RV (planet vs brown dwarf) and imaging')],
 235057120: [('pixel.host', 'pass', 4.9, 'controls pass', 'target best; both controls pass (target margin 23.8); G 15.9 star 60" not excluded (needs 2.6% eclipse)'),
             ('pixel.faint_neighbour', 'unmeasured', 1, 0, 'G 12.9 at 44" excluded by own LC (-42+-134 vs 1784 ppm needed); G 15.9 at 60" not excluded'),
             ('stellar.density_match', 'pass', 2.65, 'consistent with 3.37 g/cc', 'b 0.43, Rp 1.64 Re (SPOC)'),
             ('gaia.rv_scatter', 'pass', 43, '<= 80 Mjup', 'Gaia epoch RV std 2.15 km/s excludes companion > 43 Mjup on target'),
             ('gaia.rv_epoch_scatter', 'pass', 2.18, '<= 8.4157 km/s', 'vetting_gates_v1'),
             ('holdout.new_sectors', 'pass', 862, 'dip at predicted time and depth', 'QLP newer sectors 862+-197 ppm, 11 transits, 1.0 sigma from rest'),
             ('vet.period_alias', 'pass', -101, 'no dip at phase 0.5', 'half period (6.587 d, flagged by kdwarf run 3) ruled out: QLP -101+-65, SPOC 57+-57 ppm at phase 0.5'),
             ('fpp.triceratops', 'fail', 0.085, '< 0.015 to validate', '0.070-0.085 over 3 seeds; NFPP ~0.01'),
             ('verdict', 'pass', None, None, 'Survives every desk test: ~1.6-1.8 Re around a K dwarf at 116 pc; needs ground photometry of 60" neighbour + imaging')],
 177037840: [('pixel.host', 'unmeasured', 8.5, 'both controls pass', 'real dip best on target (next 4.6), but target-injection control returns on G 20.0 at 19" (dchi2 8.5)'),
             ('stellar.density_match', 'pass', 1.61, 'consistent with 0.66 g/cc', 'SPOC Rp 2.9 Re'),
             ('gaia.rv_scatter', 'pass', 63, '<= 80 Mjup', 'epoch RV std 3.3 km/s'),
             ('gaia.rv_epoch_scatter', 'pass', 3.39, '<= 8.4157 km/s', 'vetting_gates_v1'),
             ('fpp.triceratops', 'fail', 0.066, '< 0.015 to validate', '0.058-0.066 over 3 seeds'),
             ('verdict', 'info', None, None, 'Not settled: passes light-curve tests, but pixel test cannot place a dip this shallow')],
 237926599: [('pixel.host', 'pass', 0.6, 'controls pass', 'target best; G 17.3 at 8.0" not excluded (dchi2 8.2), needs 9.8% eclipse'),
             ('pixel.faint_neighbour', 'fail', 1, 0, 'G 17.3 star at 8.0" bright enough and not excluded'),
             ('stellar.density_match', 'unmeasured', 2.87, 'consistent with 0.93 g/cc', 'SPOC consistent (b 0.73, 4.6 Re); QLP grazing (b 1.06): pipelines disagree'),
             ('fpp.triceratops', 'fail', 0.60, '< 0.015 to validate', '0.54-0.60 over 3 seeds; NFPP 0.12-0.14'),
             ('verdict', 'info', None, None, 'Not settled: target or G 17.3 star 8" away; one ground-based transit light curve would separate them')],
 238334463: [('pixel.host', 'pass', 5.4, 'controls pass', 'target ~ G 20.1 at 7.4" (needs 220% eclipse: impossible); all other stars excluded; controls pass'),
             ('pixel.faint_neighbour', 'pass', 0, 0, 'all bright-enough stars excluded by pixels'),
             ('stellar.density_match', 'unmeasured', 0.022, 'consistent with 0.091 g/cc', '1.2 sigma tension, near-grazing b 0.88; Rp 17-32 Re'),
             ('stellar.ellipsoidal', 'unmeasured', 174, '< 13 Mjup', 'insensitive at 6.2 d on this star'),
             ('fpp.triceratops', 'fail', 0.67, '< 0.015 to validate', 'raw 0.38-0.71, 0.24-0.67 after removing nearby-star scenarios; unstable'),
             ('verdict', 'info', None, None, 'Not settled: on target, but 17-18 Re near-grazing body on an F subgiant; needs RV')],
 25154148: [('pixel.host', 'unmeasured', 33.3, 'both controls pass', 'all sectors: best G 16.9 at 14" (target dchi2 33, 71 of 131 from sector 66); without s66 target best by 21; target-injection control not recovered'),
            ('pixel.faint_neighbour', 'unmeasured', 1, 0, 'G 16.9 at 14" is a dwarf (plx 0.553 mas, M_G 5.6): too dense for the 14 h dip (host rho <= 0.10); G 14.3 at 68" untested'),
            ('stellar.density_match', 'pass', 0.047, 'consistent with 0.075 g/cc', 'shape allows host 0.016-0.10 g/cc only'),
            ('vet.secondary_any', 'fail', 4.12, '< scan p99 3.48 sigma', '244 ppm at phase 0.56; 167+-59 at 0.5'),
            ('holdout.new_sectors', 'pass', 1312, 'dip at predicted time and depth', '1312+-87 ppm over 3 transits (-1.1 sigma)'),
            ('gaia.rv_scatter', 'pass', 86, '<= 80 Mjup', 'epoch RV std 2.29 km/s: < 86 Mjup (99%)'),
            ('gaia.rv_epoch_scatter', 'pass', 2.34, '<= 8.4157 km/s', 'vetting_gates_v1'),
            ('fpp.triceratops', 'pass', 0.0001, '< 0.015 to validate', '<1e-4 over 3 seeds, but leans on an unmeasured pixel test'),
            ('verdict', 'info', None, None, 'Not settled: 14 h dip needs a giant host (target); pixel test unmeasured; 4.1 sigma secondary hint')],
}
for t, rows in O.items():
    g = J(t, 'star.json')['inputs']['gaia_dr3']; P = J(t, 'target.json')['P']; sig = f'P={P:.5f}d'
    run.add(t, 'novelty.known_object', 'info', reason=f"TOI-{J(t, 'target.json')['toi']:.2f} (TFOPWG PC, QLP faint-star search); no other TOI/CTOI/TCE/VSX at n/m<=10 within 10 arcmin except as noted in REPORT; ADS 0 papers", signal_id=sig, gaia_dr3=g)
    vg = J(t, 'vgates.json'); run.add(t, 'gaia.eb_neighbour', vg['eb_neighbour']['outcome'], value=vg['eb_neighbour'].get('n'), threshold='0 matches', reason='vetting_gates_v1', signal_id=sig, gaia_dr3=g)
    L = J(t, 'leo_none.json'); fl = [k for k, v in L.items() if 'all' in k and (v.get('FA_flag') or v.get('FP_flag'))]
    run.add(t, 'vet.leo', 'fail' if fl else 'pass', reason=('flags on ' + ','.join(fl)) if fl else 'no FA/FP flag on all-data light curves', signal_id=sig, gaia_dr3=g)
    for test, out, val, thr, why in rows:
        if test == 'gaia.rv_epoch_scatter' and t != 45636452 and vg.get('rv_epoch_scatter', {}).get('outcome') != out: raise SystemExit(f'mismatch {t}')
        run.add(t, test, out, value=val, threshold=thr, reason=why, signal_id=sig, gaia_dr3=g)
print(run.flush())
