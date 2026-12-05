# Gaia DR4 Search 1, v2: turn the pieces into the answer (addendum 5 Dec 2026). Usage:
#   python3 s1_v2_analyze.py <folder with ga0v2-*.jsonl and inject-*.jsonl> > summary.json   (and a text table on stderr)
# Rules, all fixed in docs/gaia_dr4_s1/prereg_s1_v2_addendum.yaml before the run:
#   cutoff = highest upside-down SNR over all measured stars (same rule as v1; v1's was 1300.1)
#   survivor = real SNR above the cutoff AND >= 4 in-transit points
#   recovery = injected transit found = SNR above the cutoff AND >= 4 in-transit points; shown with a 95% Wilson range,
#   overall and for the injections whose true transit actually had >= 4 snapshots inside (the ones that could be seen).
import sys, os, glob, json, math
V1_CUTOFF = 1300.1; MIN_IN = 4
def wilson(k, n, z=1.96):
    if n == 0: return [None, None]
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 4), round((c + h) / d, 4)]
def rows(pat):
    for fn in sorted(glob.glob(pat)):
        for l in open(fn):
            if l.strip(): yield json.loads(l)
def main(d):
    ga = {}
    for r in rows(os.path.join(d, 'ga0v2-*.jsonl')): ga[r['source_id']] = r
    meas = [r for r in ga.values() if r.get('status') == 'measured']
    inv = sorted((r['inv']['snr'] for r in meas), reverse=True); cut = inv[0] if inv else None
    out = dict(n_stars=len(ga), n_measured=len(meas), n_unmeasured=len(ga) - len(meas), cutoff_v2=cut, cutoff_v1=V1_CUTOFF,
               top5_upside_down_snr=[round(x, 1) for x in inv[:5]])
    out['counts_above'] = {str(th): dict(real=sum(r['real']['snr'] > th for r in meas), upside_down=sum(x > th for x in inv)) for th in (6, 8, 10, 15, 20, 50, 100)}
    out['clipped_points_per_star_median'] = sorted(r['real']['nclip'] for r in meas)[len(meas) // 2] if meas else None
    surv = [r for r in meas if r['real']['snr'] > cut and r['real']['n_in'] >= MIN_IN]
    out['survivors'] = [dict(source_id=r['source_id'], tic=r.get('tic'), P=r['real']['P'], snr=r['real']['snr'], n_in=r['real']['n_in'], depth=r['real']['depth']) for r in surv]
    inj = list(rows(os.path.join(d, 'inject-*.jsonl'))); im = [r for r in inj if r.get('status') == 'measured']
    out['inject'] = dict(n_stars_picked=len(inj), n_stars_measured=len(im), unmeasured=len(inj) - len(im), table=[])
    for D_ in sorted({u['depth_true'] for r in im for u in r['runs']}):
        for name, cu in (('v1', V1_CUTOFF), ('v2', cut), ('v2c5', cut)):   # v2c5 uses v2's cutoff: information only
            us = [u for r in im for u in r['runs'] if u['depth_true'] == D_ and u.get(name)]
            det = lambda u: u[name]['snr'] > cu and u[name]['n_in'] >= MIN_IN
            vis = [u for u in us if u[name]['n_in_true'] >= MIN_IN]
            k, n = sum(map(det, us)), len(us); kv, nv = sum(map(det, vis)), len(vis)
            kp = sum(1 for u in vis if det(u) and u[name]['topk'])
            out['inject']['table'].append(dict(cleaning=name, depth=D_, cutoff=cu, injected=n, found=k, found_range95=wilson(k, n),
                                               visible=nv, visible_found=kv, visible_found_range95=wilson(kv, nv), visible_found_with_period_in_top10=kp))
    # information only (not a gate): recovery at a lower bar, the upside-down 99.9th percentile of the v2 run
    if inv:
        lo = inv[max(0, int(len(inv) * 0.001) - 1)]; out['info_only_lower_bar'] = dict(snr=lo, note='99.9th percentile of upside-down SNR; NOT used to pick survivors',
            real_above=sum(r['real']['snr'] > lo and r['real']['n_in'] >= MIN_IN for r in meas), upside_down_above=sum(r['inv']['snr'] > lo and r['inv']['n_in'] >= MIN_IN for r in meas))
        for D_ in sorted({u['depth_true'] for r in im for u in r['runs']}):
            us = [u for r in im for u in r['runs'] if u['depth_true'] == D_ and u.get('v2')]
            k = sum(u['v2']['snr'] > lo and u['v2']['n_in'] >= MIN_IN for u in us)
            out['info_only_lower_bar'].setdefault('injected_found', {})[str(D_)] = dict(found=k, of=len(us), range95=wilson(k, len(us)))
    print(json.dumps(out, indent=1))
    for t in out['inject']['table']:
        print(f"{t['cleaning']} depth {t['depth']:.3f} cutoff {t['cutoff']}: found {t['found']}/{t['injected']} {t['found_range95']}; "
              f"of those with >=4 snapshots in transit {t['visible_found']}/{t['visible']} {t['visible_found_range95']}", file=sys.stderr)
    print('survivors:', len(surv), '| cutoff v2', cut, '| unmeasured', out['n_unmeasured'], file=sys.stderr)
if __name__ == '__main__': main(sys.argv[1])
