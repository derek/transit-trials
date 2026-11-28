"""Turn the three passes of run_sample.py into numbers: the null cutoff, what the real run found, and how
many planted fake planets were recovered. Every number in REPORT.md comes from the file this writes
(../data/numbers.json), which is recomputed from the raw per-star lines.

    python3 summarize.py            # prints the summary, writes ../data/numbers.json
"""
import sys, os, json, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('CBP_OUT', os.path.join(HERE, '..', 'data'))


STAT = os.environ.get('CBP_STAT', 'snr')     # 'snr' (gates v1) or 'snr_cap' (capped score, gates v2)


def _stat(peaks):
    """make p['snr'] the statistic the cutoff is applied to; the uncapped value stays in p['snr_raw']"""
    for p in peaks:
        if 'snr_raw' not in p:
            p['snr_raw'] = p.get('snr'); p['snr'] = p.get(STAT)
    return peaks


def rows(mode):
    """the re-gated lines of one pass; the committed copy is gzipped (the plain files pass 5 MB)"""
    import gzip
    for name, op in ((f'{mode}_vetted.jsonl', open), (f'{mode}.jsonl', open), (f'{mode}_vetted.jsonl.gz', gzip.open)):
        p = os.path.join(OUT, name)
        if os.path.exists(p):
            with op(p, 'rt') as fh:
                out = [json.loads(l) for l in fh if l.strip()]
                for r in out:
                    _stat(r.get('peaks', []))
                return out
    return []


def quality(p):
    """every gate but 'already a TOI/CTOI host' (K0) and the null cutoff (C_stat) passed"""
    return p.get('first_fail_quality') is None and p.get('snr') is not None


CLASSES = (3, 5)        # crossing-count classes, fixed before the null was run: 3-4 crossings, 5 or more


def cls(p):
    return max(c for c in CLASSES if p['ntr'] >= c)


def null_cut(inv):
    """per class: (max snr of any null peak passing every quality gate, its star, its period)"""
    best = {c: (0.0, None, None) for c in CLASSES}
    for r in inv:
        for p in r.get('peaks', []):
            if quality(p) and p['snr'] > best[cls(p)][0]:
                best[cls(p)] = (p['snr'], r['tic'], p['P'])
    return best


def above(p, cut):
    return quality(p) and p['snr'] > cut[cls(p)]


def recovered(r, cut):
    for p in r.get('peaks', []):
        if above(p, cut) and p.get('inj_matched', 0) >= 0.6 * p['ntr']:
            return p
    return None


def main():
    inv, real, inj = rows('inverted'), rows('real'), rows('injected')
    N = dict(n_null=len(inv), n_real=len(real), n_injected=len(inj), statistic=STAT)
    N['unmeasured_null'] = [(r['tic'], r['error']) for r in inv if 'error' in r]
    N['unmeasured_real'] = [(r['tic'], r['error']) for r in real if 'error' in r]
    nb = null_cut(inv)
    cut = {c: math.ceil(nb[c][0] * 100) / 100 for c in CLASSES}
    N['null_max'] = {str(c): dict(snr=nb[c][0], tic=nb[c][1], P=nb[c][2]) for c in CLASSES}
    N['cut'] = {str(c): cut[c] for c in CLASSES}
    allq = sorted((p['snr'] for r in inv for p in r.get('peaks', []) if quality(p)), reverse=True)
    N['null_top10_snr'] = [round(x, 2) for x in allq[:10]]
    N['null_peaks_passing_quality'] = len(allq)
    # real run
    det = []
    for r in real:
        for p in r.get('peaks', []):
            if above(p, cut):
                det.append(dict(tic=r['tic'], P=p['P'], A=p['A'], snr=p['snr'], depth=p['depth'], ntr=p['ntr'], n_seen=p['n_seen'], dur=p['dur'],
                                P_over_Pb=p['P_over_Pb'], known_host=r.get('known_host'), names=r.get('known_names'),
                                events=[(round(e['tc'], 2), round(e['depth'] * 1e6)) for e in p['events']]))
    own = {r['tic']: [p['snr'] for p in r.get('peaks', []) if p.get('snr') == p.get('snr') and p.get('snr') is not None] for r in inv}
    for d in det:      # the star's own upside-down run: strongest null signal of any kind (no gates), and through the gates
        d['own_null_any'] = max(own.get(d['tic'], []), default=None)
        d['own_null_gated'] = max((p['snr'] for r in inv if r['tic'] == d['tic'] for p in r.get('peaks', []) if quality(p)), default=None)
    N['real_above_cut'] = det
    pk = [p for r in real for p in r.get('peaks', [])]
    N['real_measured'] = int(sum('error' not in r for r in real))
    N['real_peaks'] = len(pk); N['real_peaks_passing_quality'] = int(sum(quality(p) for p in pk))
    N['real_stars_above_cut'] = sorted({d['tic'] for d in det})
    N['real_stars_above_cut_not_known'] = sorted({d['tic'] for d in det if d['known_host'] is False})
    N['real_k1_removed'] = [dict(tic=r['tic'], P=p['P'], snr=p['snr'], ntr=p['ntr']) for r in real for p in r.get('peaks', [])
                            if p.get('first_fail_quality') == 'K1']
    N['lists_fetched'] = next((r['lists_fetched'] for r in real if r.get('lists_fetched')), None)
    ok = [r for r in real if 'error' not in r]
    if ok:
        N['median_seconds'] = float(np.median([r['seconds'] for r in ok]))
        N['median_eclipse_frac'] = float(np.median([r['eclipse_frac'] for r in ok]))
        N['median_sectors'] = float(np.median([r['n_sectors'] for r in ok]))
        N['star_sectors'] = int(sum(r['n_sectors'] for r in ok))
    # injections
    I = [r for r in inj if 'injection' in r and 'error' not in r]
    for r in I:
        r['_rec'] = recovered(r, cut) is not None
        r['_ncross'] = r['injection'].get('n_in_data', len(r['injection']['times']))
    N['inj_total'] = len(I); N['inj_recovered'] = int(sum(r['_rec'] for r in I))
    why = {}
    for r in I:                     # where each planted planet was lost
        m = [p for p in r.get('peaks', []) if p['ntr'] >= 1 and p.get('inj_matched', 0) >= 0.6 * p['ntr']]
        k = ('recovered' if r['_rec'] else 'the search did not pick it out' if not m else
             'picked out, below the null cutoff' if any(quality(p) for p in m) else
             'picked out, stopped by gate ' + str(m[0].get('first_fail_quality')))
        why[k] = why.get(k, 0) + 1
    N['inj_outcomes'] = why
    # of the planted planets the search did not pick out: on how many stars is the list of peaks taken over
    # by one lone strong event (half or more of the stored peaks are one- or two-passage signals, or have
    # one passage carrying over half of the signal)?
    def lone(p):
        return p['ntr'] <= 2 or (p.get('max_ev_frac') is not None and p['max_ev_frac'] == p['max_ev_frac'] and p['max_ev_frac'] > 0.5)
    missed = [r for r in I if not r['_rec'] and not any(p['ntr'] >= 1 and p.get('inj_matched', 0) >= 0.6 * p['ntr'] for p in r['peaks'])]
    N['inj_missed'] = len(missed)
    N['inj_missed_lone_event_stars'] = int(sum(1 for r in missed if sum(lone(p) for p in r['peaks']) >= 0.5 * len(r['peaks'])))
    exp = lambda r: r['injection']['depth'] / r['sd'] * math.sqrt(max(r['_ncross'], 1) * max(r['injection']['dur_h'] * 2, 1))
    N['inj_missed_expected_snr_over_30'] = int(sum(1 for r in missed if exp(r) > 30))
    bins = [(3e-4, 1e-3), (1e-3, 2e-3), (2e-3, 3.5e-3), (3.5e-3, 5e-3)]
    N['inj_by_depth'] = {f'{int(a*1e6)}-{int(b*1e6)} ppm': [int(sum(r['_rec'] for r in I if a <= r['injection']['depth'] < b)),
                                                             int(sum(1 for r in I if a <= r['injection']['depth'] < b))] for a, b in bins}
    N['inj_by_depth_5plus_crossings'] = {
        f'{int(a*1e6)}-{int(b*1e6)} ppm': [int(sum(r['_rec'] for r in I if a <= r['injection']['depth'] < b and r['_ncross'] >= 5)),
                                           int(sum(1 for r in I if a <= r['injection']['depth'] < b and r['_ncross'] >= 5))] for a, b in bins}
    N['inj_by_crossings'] = {k: [int(sum(r['_rec'] for r in I if lo <= r['_ncross'] <= hi)), int(sum(1 for r in I if lo <= r['_ncross'] <= hi))]
                             for k, (lo, hi) in {'0-2': (0, 2), '3-5': (3, 5), '6-10': (6, 10), '11+': (11, 10 ** 6)}.items()}
    N['inj_by_binary_period'] = {k: [int(sum(r['_rec'] for r in I if lo <= r['binary']['P'] < hi)), int(sum(1 for r in I if lo <= r['binary']['P'] < hi))]
                                 for k, (lo, hi) in {'under 3 d': (0, 3), '3-8 d': (3, 8), '8 d or longer': (8, 1e9)}.items()}
    N['inj_unmeasured'] = [(r['tic'], r['error']) for r in inj if 'error' in r]
    kp = os.path.join(OUT, 'known_answers.json')
    if os.path.exists(kp):
        K = json.load(open(kp))
        for k in K:
            _stat(k['real']['peaks']); _stat(k['inverted']['peaks'])
        N['known'] = [dict(name=k['name'], src=k['src'], P_published=k['Pp_published'],
                           best=max(([p for p in k['real']['peaks'] if quality(p)]), key=lambda p: p['snr'], default=None),
                           null_best=max((p['snr'] for p in k['inverted']['peaks'] if quality(p)), default=0.0)) for k in K]
        for k in N['known']:
            b = k.pop('best')
            k.update(found=bool(b and abs(b['P'] / k['P_published'] - 1) < 0.03), P=b and b['P'], snr=b and b['snr'], ntr=b and b['ntr'],
                     A=b and b['A'], depth=b and b['depth'])
    json.dump(N, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1, default=float)
    write_md(N)
    print(json.dumps({k: v for k, v in N.items() if k not in ('real_above_cut',)}, indent=1, default=float))
    for d in det:
        print('ABOVE CUT', d['tic'], 'P=%.2f A=%+.2f snr=%.1f depth=%.0f ppm ntr=%d known=%s' % (d['P'], d['A'], d['snr'], d['depth'] * 1e6, d['ntr'], d['names']))


def write_md(N):
    """numbers.md: every number quoted in REPORT.md, with the file it was recomputed from"""
    f3 = lambda x: 'none' if x is None else '%.2f' % x
    L = ['# Numbers in REPORT.md, recomputed from raw output', '',
         'Written by `scripts/summarize.py` from the per-star lines in `data/`; never edited by hand.', '']
    L.append(f"- Stars: {N['n_real']}; could not be measured: {len(N['unmeasured_real'])} "
             f"({', '.join(str(t) for t, _ in N['unmeasured_real'])}) — data/real_vetted.jsonl.gz")
    if 'star_sectors' in N:
        L.append(f"- Star-sectors searched: {N['star_sectors']}; median sectors per star {N['median_sectors']:.0f}; median share of each "
                 f"light curve cut out as eclipse {100 * N['median_eclipse_frac']:.1f}% — data/real_vetted.jsonl.gz")
    for c, lab in (('3', '3-4 passages'), ('5', '5 or more passages')):
        m = N['null_max'][c]
        L.append(f"- Upside-down (null) maximum, {lab}: {m['snr']:.2f} (TIC {m['tic']}, P = {m['P']:.2f} d); cutoff {N['cut'][c]} — data/inverted_vetted.jsonl.gz")
    L.append(f"- Null signals passing every gate but the cutoff: {N['null_peaks_passing_quality']}; ten strongest: {N['null_top10_snr']} — data/inverted_vetted.jsonl.gz")
    L.append(f"- Lists used for the 'already known' gates, fetched: {N['lists_fetched']} — data/real_vetted.jsonl.gz")
    L.append(f"- Real pass: {N['real_measured']} stars measured; {N['real_peaks']} signals examined; {N['real_peaks_passing_quality']} pass every gate but "
             f"'already a TOI/CTOI host' and the cutoff; stars above the cutoff: {N['real_stars_above_cut']}; of those not a TOI/CTOI host: "
             f"{N['real_stars_above_cut_not_known']} — data/real_vetted.jsonl.gz")
    L.append('- Real signals above the cutoff (star, period, swing, signal, passages, passages seen, known names, own null: any / through the gates) — data/real_vetted.jsonl.gz, data/inverted_vetted.jsonl.gz:')
    for d in N['real_above_cut']:
        L.append(f"  - TIC {d['tic']}: P = {d['P']:.3f} d, A = {d['A']:+.2f} d, {d['snr']:.1f}, {d['ntr']}, {d['n_seen']}, {d['names'] or 'not a TOI/CTOI host'}, "
                 f"{f3(d['own_null_any'])} / {f3(d['own_null_gated'])}")
    k1 = sorted({d['tic'] for d in N['real_k1_removed'] if d['snr'] and d['ntr'] >= 3 and d['snr'] > N['cut']['5']})
    L.append(f"- Stars with a signal stronger than {N['cut']['5']} stopped by the TCE-multiple gate K1: {k1} — data/real_vetted.jsonl.gz")
    if N.get('inj_total'):
        L.append(f"- Planted planets: {N['inj_total']} (one per star; {len(N.get('inj_unmeasured', []))} stars could not take one); recovered {N['inj_recovered']} "
                 f"({100 * N['inj_recovered'] / N['inj_total']:.0f}%) — data/injected_vetted.jsonl.gz")
        for key, lab in (('inj_by_depth', 'by depth'), ('inj_by_depth_5plus_crossings', 'by depth, 5 or more crossings on data'),
                         ('inj_by_crossings', 'by number of crossings on data'), ('inj_by_binary_period', 'by binary period'), ('inj_outcomes', 'outcome')):
            v = N[key]
            L.append(f"  - {lab}: " + '; '.join(f"{k}: {x[0]} of {x[1]}" if isinstance(x, list) else f"{k}: {x}" for k, x in v.items()))
    if N.get('inj_total'):
        L.append(f"  - not picked out by the search: {N['inj_missed']}; of those, stars where one lone strong event takes over the list of peaks: "
                 f"{N['inj_missed_lone_event_stars']}; of those {N['inj_missed']}, planted signal would be above 30 in white noise "
                 f"(depth / 30-min scatter x sqrt(points in all crossings)): {N['inj_missed_expected_snr_over_30']}")
    if N.get('known'):
        L.append('- Known circumbinary planets (name, data, published period, found, our period, signal, passages, swing, own null through the gates) — data/known_answers.json:')
        for k in N['known']:
            L.append(f"  - {k['name']} ({k['src']}): {k['P_published']} d, {'found' if k['found'] else 'not found'}, "
                     f"{f3(k['P'])} d, {f3(k['snr'])}, {k['ntr']}, {f3(k['A'])}, {f3(k['null_best'])}")
    open(os.path.join(OUT, '..', 'numbers.md'), 'w').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
