"""One verdicts row per test for Oasis (shared table, /mnt/project-files/shared-data/verdicts), and TTS-0207's
size row for this star marked superseded (it measured a light curve diluted ~6x by two neighbours).
TRICERATOPS outcome from data/deep_neighbours_removed_triceratops.jsonl when present, else unmeasured."""
import json, os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
TIC, SID = 331695337, 'P=1.7864d'
N = json.load(open('data/numbers.json'))
run = vd.Run(sample='oasis-which-star-2026-12-06', threshold_version='giant_gates_v2;deep_tests_v10',
             code_version='searches/TTS-0210/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0210')
loc = N['per_sector']
worst = min(min(p['next_best_star']['dchi2'], *p['bright_neighbours_dchi2'].values()) for p in loc.values())
run.add(TIC, 'pixel.faint_neighbour', 'pass', value=worst, threshold='target best host in every sector; others dchi2 > 9',
        signal_id=SID, reason=f"own difference images, 5 TESScut sectors: dip {min(p['dip_to_oasis_arcsec'] for p in loc.values())}-"
        f"{max(p['dip_to_oasis_arcsec'] for p in loc.values())} arcsec from Oasis; every other star worse by >= {worst}; not DIPLO's frozen pixel test")
run.add(TIC, 'vet.size', 'pass', value=N['diplo_rp_re'], threshold='giant_gates_v2 G3 8-22.4 Re', signal_id=SID,
        reason=f"neighbours' light removed (Oasis share ~16%): depth {N['diplo_depth_pct']}%; Gaia depth {N['gaia_depth_ppm']} ppm gives {N['rp_re_range'][1]} Re")
g = json.load(open('data/gates_neighbours_removed.json'))['runs']
run.add(TIC, 'vet.full_battery', 'pass' if g['giant_gates_v2_real'][0]['verdict'] == 'PASS' else 'fail', value=N['sde'], threshold='giant_gates_v2', signal_id=SID,
        reason='all giant_gates_v2 gates pass on the neighbours-removed TESScut light curve; upside-down peaks all fail G0')
for st in map(json.loads, open('data/deep_neighbours_removed.jsonl')):
    for c in st.get('checks', []):
        if c['test'] in ('stellar.density_match', 'vet.leo', 'shape.radius_ratio', 'pixel.host') and c['outcome'] in ('pass', 'fail', 'unmeasured'):
            run.add(TIC, c['test'], c['outcome'], value=c['value'] if isinstance(c['value'], (int, float)) else None,
                    reason=str(c['reason'])[:200], signal_id=SID)
tri_out, tri_reason = 'unmeasured', 'TRICERATOPS in GitHub Actions did not finish; never a pass'
p = 'data/deep_neighbours_removed_triceratops.jsonl'
if os.path.exists(p):
    for st in map(json.loads, open(p)):
        for c in st.get('checks', []):
            if c['test'].startswith('fpp'):
                tri_out, tri_reason = c['outcome'], f"{c['value']} | {c['reason']}"[:240]
run.add(TIC, 'fpp.triceratops', tri_out, reason=tri_reason, signal_id=SID)
run.add(TIC, 'novelty.gaia_dr4_lists', 'fail', reason='Gaia DR4 vari_planetary_transit Gaia-TROI-00902 (prefilter); no TOI/CTOI/NASA/T16/VSX/EB list; SIMBAD unmeasured', signal_id=SID)
run.add(TIC, 'verdict', 'unmeasured', signal_id=SID,
        reason='Unconfirmed signal (TTC-0044): dip on Oasis, ~1% deep, 18-22 Re (giant-sized: inflated hot Jupiter or small star); '
               'giant gates, density, LEO pass; shape and DIPLO pixel test unmeasured; Gaia DR4 listed it first')
run.flush()
vd.supersede('TTS-0207 measured the 3x3-box TESScut curve diluted ~6x by two brighter neighbours (Oasis ~16% of the light), '
             'so its size (7 Re) and small-planet route were wrong; re-measured in TTS-0210', sample='gaia-dr4-troi-unlisted-rows127-142',
             test='vet.size', by='searches/TTS-0210', star=TIC)
print('ok')
