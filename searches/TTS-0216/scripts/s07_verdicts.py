"""One verdicts row per star and test for the TTS-0165 follow-up (TIC 165428213, 53417999, 192198579)."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
E = json.load(open('data/eclipses_165428213.json')); S2 = json.load(open('data/second_eclipse_165428213.json'))['0.3177']
G = json.load(open('data/gaia_mass_165428213.json')); O = json.load(open('data/second_check_others.json'))
run = vd.Run(sample='follow-up-TTS-0165', threshold_version='none (follow-up, measures only; second eclipse > 5 sigma on 2+ passes)',
             code_version='searches/TTS-0216/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0216')
sec = ', '.join(f"S{p['sector']} {p['depth']*100:.2f}+-{p['err']*100:.2f}%" for p in S2['passes'])
sid = 'P=24.3852d'
run.add(165428213, 'vet.secondary', 'fail', value=round(min(p['depth'] / p['err'] for p in S2['passes']), 1), threshold='no second eclipse (< 3 sigma)', signal_id=sid,
        reason=f'second eclipse at phase 0.318 on 4 of 4 covered passes ({sec}), ~5 h long; primary {E["real"]["events"][1]["depth"]*100:.1f}% (core), flat-bottomed 11.4%, ~13 h, in S22/S45/S46')
run.add(165428213, 'gaia.companion', 'fail', value=round(G['companion_mass_dark'], 2), threshold='companion below 0.08 Msun (not a star)', signal_id=sid,
        reason=f"Gaia DR4 (not DR3) astrometric orbit a0 {G['a0_mas']:.3f} mas at parallax {G['parallax_mas']:.2f} mas, host 1.61 Msun (TIC): companion at least {G['companion_mass_dark']:.2f} Msun")
run.add(165428213, 'shape.radius_ratio', 'fail', value=round(G['radius_ratio_from_flat_bottom'], 2), threshold='radius ratio of a planet', signal_id=sid,
        reason=f"flat-bottomed (total) primary eclipse 11.4% deep: radius ratio 0.34, companion ~{G['companion_radius_rsun']:.1f} Rsun on a 1.77 Rsun host (TIC)")
run.add(165428213, 'verdict', 'fail', signal_id=sid,
        reason='ruled out as a planet: eccentric eclipsing pair (F star 7,200 K with a ~0.5 Msun red-dwarf companion), total primary eclipse 11.4%, second eclipse 0.5-0.9% at phase 0.318. TTS-0165 under-measured the depth (1.8%): its periodic.prep call ran without gates.load, so the old clipping removed every eclipse-core point. Unlisted on prefilter lists (SIMBAD unmeasured). Curiosity: eclipse timing/durations imply e ~0.3-0.5 vs Gaia 0.17')
for tic, lab in ((53417999, 'P=14.6553d'), (192198579, 'P=10.5804d')):
    r = O[str(tic)]; pr = [p for p in r['passes'] if p['which'] == 'primary']; se = [p for p in r['passes'] if p['which'] == 'second']
    deep, shallow = (pr, se) if sum(p['depth'] for p in pr) / len(pr) > sum(p['depth'] for p in se) / len(se) else (se, pr)
    rng = lambda L: f"{min(p['depth'] for p in L)*100:.2f}-{max(p['depth'] for p in L)*100:.2f}% on {len(L)} passes"
    run.add(tic, 'vet.secondary', 'fail', value=round(min(p['depth'] / p['err'] for p in shallow), 1), threshold='no second eclipse (< 3 sigma)', signal_id=lab,
            reason=f"two eclipses per {r['P']:.4f} d orbit, {abs(r['second_phase']):.3f} of a cycle apart: deeper {rng(deep)}, shallower {rng(shallow)} (TESS-SPOC)")
    if tic == 192198579:
        run.add(tic, 'pixel.host', 'unmeasured', signal_id=lab, reason='not re-run (TTS-0165 control failed); Gaia DR4 SB1 orbit on the target at the same 10.58 d period points to the target, but the G=12.1 star 13" away (13% of the light) is not excluded')
    run.add(tic, 'verdict', 'fail', signal_id=lab,
            reason=f"ruled out as a planet: eccentric eclipsing pair at Gaia DR4's {r['P']:.3f} d spectroscopic orbit; TTS-0165 saw only the shallower or edge part because its prep step clipped the deep eclipse" + (' ; host is a VSX DSCT|GDOR pulsator' if tic == 53417999 else ''))
run.flush(); print('ok')
