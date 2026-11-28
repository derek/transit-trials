"""Verdict rows for the pixel test (28 Nov 2026) and the resulting tiers."""
import sys, json; sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
PREV = '2026-11-28_etv-ncvz-sband-ebs_3655f5'
S = json.load(open('data/pixel/pixel_summary.json'))
run = vd.Run(sample='etv-ncvz-sband-ebs', code_version='TTS-0059/scripts/pixel3.py@2026-11-28;model=claude-opus-5-5',
             threshold_version='pixel: best single source = target; every neighbour bright enough rejected at dchi2 > 25', source='searches/TTS-0059/')
for t, s in S.items():
    t = int(t)
    host_ok = s['best_fit_source_is_target'] and s['n_bright_enough_not_excluded'] == 0
    run.add(t, 'pixel.host', 'pass' if host_ok else 'fail', reason=f"{s['sectors']} sectors of TESScut difference images: the lost light fits the target (Gaia DR3 {s['target_gaia']}) best; nearest other Gaia star {s['nearest_other_sep_arcsec']}\" away, {s['nearest_other_dG']} mag fainter, worse by dchi2 {s['nearest_other_dchi2']:.0f}.")
    run.add(t, 'pixel.centroid', 'info', value=s['mean_offset_arcsec'], reason=f"Mean offset of the lost light from the target {s['mean_offset_arcsec']} +- {s['mean_offset_err_arcsec']} arcsec over {s['sectors']} sectors (error from the sector-to-sector scatter).")
    run.add(t, 'pixel.faint_neighbour', 'pass' if s['n_bright_enough_not_excluded'] == 0 else 'fail', value=s['n_bright_enough_not_excluded'],
            reason=f"Only stars within {s['faintest_possible_source_dmag']} (+0.5) mag of the target could cause the eclipse; {s['n_neighbours_bright_enough']} such Gaia stars within 100\", none left unexcluded.")
new = {237290473: ('survives', 'Vetted (case TTC-0026 Waltz): third star, LTTE orbit 1333+-6 d, 7.7 min, m3 >= ~0.5-0.6 Msun; Gaia acceleration; eclipses on target in 25 sectors of pixel data.'),
       255921197: ('lead', 'Unconfirmed signal (case TTC-0027 Anchor): LTTE orbit 1040+-6 d, 10.3 min, m3 >= ~1.4 Msun whose light is unchecked; Gaia acceleration; one eclipse type; eclipses on target in 15 sectors of pixel data.'),
       233193944: ('survives', 'Vetted (case TTC-0028 Beacon, HD 160861): +-5 min wobble, orbit ~6-8 yr longer than the data, m3 >= ~0.4 Msun; Gaia Acceleration9, RUWE 5.9; eclipses on target in 28 sectors of pixel data.')}
for t, (tier, why) in new.items():
    vd.supersede('Pixel test run on 28 Nov 2026; verdict reason updated' + (' and tier raised to Vetted.' if tier == 'survives' else '.'), run_id=PREV, test='verdict', star=t, by='claude-opus-5-5')
    run.add(t, 'verdict', 'pass', reason=why)
run.flush(); print(run.run_id)
