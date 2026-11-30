"""Score the blind test once every star is done. The only code that opens the answer key.

    python3 score.py            # writes RESULTS.md and data/numbers.json in the search folder

Refuses to score if the key's hash differs from prereg/HASHES.txt, a star has no result, or a result was
made with anything but the frozen commit. Pass marks are those of prereg/PREREGISTRATION.md.
"""
import hashlib, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from run_blind import RUN, FROZEN, _sample  # noqa: E402

KEY = '/mnt/project-files/blind-test/TTS-0057/sealed/answer_key.json'
Z = 1.959963984540054
KEPT = ('vetted', 'strong')
LABEL_USED_ELSEWHERE = (361343239,)   # prereg/DEVIATIONS.md
# The 29 Nov re-score with the flatness fix (periodic_gates_v7) writes to its own files and says it is not a fresh test.
OUT_MD = os.environ.get('TT_SCORE_MD', 'RESULTS.md')
OUT_JSON = os.environ.get('TT_SCORE_JSON', 'numbers.json')
TITLE = os.environ.get('TT_SCORE_TITLE', 'Blind test of the vetting pipeline: results')
PREFACE = os.environ.get('TT_SCORE_PREFACE', '')


def wilson(k, n):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n; d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d; h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def newcombe(k1, n1, k2, n2):
    """95% interval for p1 - p2 (Newcombe 1998, method 10, from Wilson intervals)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))


def frac(k, n):
    lo, hi = wilson(k, n)
    zero = f' (under {3 / n:.0%})' if k == 0 and n else ''
    return f'{k} of {n} ({k / n:.0%}; 95% range {lo:.0%}-{hi:.0%}){zero}' if n else '0 of 0'


def score(rows, call_key):
    P = [r for r in rows if r['label'] == 'planet']; F = [r for r in rows if r['label'] == 'false_positive']
    pk = sum(r[call_key] in KEPT for r in P); fk = sum(r[call_key] in KEPT for r in F)
    fc = sum(r[call_key] == 'ruled_out' for r in F); fs = sum(r[call_key] == 'strong' for r in F)
    lo, hi = newcombe(pk, len(P), fk, len(F))
    kept = pk + fk
    C = dict(
        C1=dict(value=pk / len(P) - fk / len(F), range=[lo, hi], passed=lo > 0),
        C2=dict(value=fs, passed=fs == 0),
        C3=dict(value=(pk / kept) if kept else None, range=list(wilson(pk, kept)) if kept else None,
                passed=bool(kept) and pk / kept >= 0.75),
        C4=dict(value=pk, n=len(P), range=list(wilson(pk, len(P))), passed=pk >= 0.7 * len(P)),
        C5=dict(value=fc, n=len(F), range=list(wilson(fc, len(F))), passed=fc >= 0.5 * len(F)))
    counts = {lab: {c: sum(r[call_key] == c for r in grp) for c in ('strong', 'vetted', 'not_settled', 'ruled_out')}
              for lab, grp in (('planet', P), ('false_positive', F))}
    return dict(criteria=C, counts=counts, overall_pass=C['C1']['passed'] and C['C2']['passed'],
                planets_kept=pk, fps_kept=fk, fps_caught=fc, n_planets=len(P), n_fps=len(F))


def main():
    hashes = open(os.path.join(FOLDER, 'prereg', 'HASHES.txt')).read()
    want = re.search(r'([0-9a-f]{64})\s+answer_key\.json', hashes).group(1)
    got = hashlib.sha256(open(KEY, 'rb').read()).hexdigest()
    if got != want:
        sys.exit(f'answer key hash {got} does not match the sealed {want}')
    key = {s['blind_id']: s for s in json.load(open(KEY))['stars']}
    rows = []
    for s in _sample():
        p = os.path.join(RUN, 'stars', f"{s['blind_id']}.json")
        if not os.path.exists(p):
            sys.exit(f"{s['blind_id']} has no result yet: score only once all are done")
        d = json.load(open(p))
        if d.get('method_commit') not in (FROZEN, None) or (d.get('method_commit') is None and 'crashed' not in str(d.get('why'))
                                                             and 'unavailable' not in str(d.get('why'))):
            sys.exit(f"{s['blind_id']} was not run with the frozen commit {FROZEN}")
        k = key[s['blind_id']]
        if int(k['tic']) != int(d.get('tic', s['tic'])):
            sys.exit(f"{s['blind_id']}: TIC mismatch between key and result")
        tri = next((c for c in d.get('deep') or [] if c['test'] == 'fpp.triceratops'), None)
        rows.append(dict(blind_id=s['blind_id'], tic=s['tic'], toi=k['toi'], label=k['label'], kind=k['kind'],
                         disposition=k['disposition'], followup_decided=k['followup_decided'],
                         call=d['call'], why=d['why'], call_no_gaia=d.get('call_without_gaia_ruleout', d['call']),
                         call_v6=d.get('call_v6_only', d['call']), gate_set=d.get('gate_set'),
                         search_found=(d.get('search') or {}).get('found'),
                         search_found_above_cutoff=(d.get('search') or {}).get('found_above_cutoff'),
                         fpp=tri['value'] if tri and tri['outcome'] in ('pass', 'info') else None,
                         nfpp=(tri.get('extra') or {}).get('NFPP') if tri else None,
                         fpp_range=(tri.get('extra') or {}).get('FPP_range') if tri else None,
                         seconds=sum((d.get('seconds') or {}).values())))
    main_ = score(rows, 'call'); nog = score(rows, 'call_no_gaia'); v6 = score(rows, 'call_v6')
    # DEVIATIONS.md: one drawn star (TIC 361343239) was in the giant-gate answer key of searches/TTS-0054
    no54 = score([r for r in rows if int(r['tic']) not in LABEL_USED_ELSEWHERE], 'call')
    by_kind = {}
    for r in rows:
        if r['label'] == 'false_positive':
            b = by_kind.setdefault(r['kind'], dict(n=0, caught=0, kept=0))
            b['n'] += 1; b['caught'] += r['call'] == 'ruled_out'; b['kept'] += r['call'] in KEPT
    found = {lab: sum(bool(r['search_found_above_cutoff']) for r in rows if r['label'] == lab) for lab in ('planet', 'false_positive')}
    numbers = dict(source=RUN + '/stars/*.json + ' + KEY, frozen_commit=FROZEN, main=main_, without_gaia_ruleout=nog,
                   small_planet_gates_only=v6, without_star_used_in_TTS_0054=no54,
                   fp_by_kind=by_kind, blind_search_found_above_cutoff=found, stars=rows)
    json.dump(numbers, open(os.path.join(FOLDER, 'data', OUT_JSON), 'w'), indent=1, default=str)

    m = main_; C = m['criteria']
    yes = lambda b: 'pass' if b else 'MISS'
    L = [f"# {TITLE}", ''] + ([PREFACE, ''] if PREFACE else []) + [
         f"**Result: the pipeline {'passed' if m['overall_pass'] else 'did NOT pass'} " + os.environ.get('TT_SCORE_WHAT', 'the pre-registered blind test') + "** "
         f"(C1 {yes(C['C1']['passed'])}, C2 {yes(C['C2']['passed'])}).", '',
         f"- Real planets kept (Vetted or Strong candidate): {frac(m['planets_kept'], m['n_planets'])}",
         f"- False positives kept by mistake: {frac(m['fps_kept'], m['n_fps'])}",
         f"- False positives ruled out: {frac(m['fps_caught'], m['n_fps'])}",
         f"- False positives that reached Strong candidate: {C['C2']['value']}", '',
         '| # | Criterion | Result | Pass mark | |', '| --- | --- | --- | --- | --- |',
         f"| C1 | planets kept minus false positives kept | {C['C1']['value']:+.0%} (95% range {C['C1']['range'][0]:+.0%} to {C['C1']['range'][1]:+.0%}) | range above 0 | {yes(C['C1']['passed'])} |",
         f"| C2 | false positives at Strong candidate | {C['C2']['value']} of {m['n_fps']} | 0 | {yes(C['C2']['passed'])} |",
         f"| C3 | planets among everything kept | " + (f"{C['C3']['value']:.0%} (95% range {C['C3']['range'][0]:.0%}-{C['C3']['range'][1]:.0%})" if C['C3']['value'] is not None else 'nothing kept') + f" | at least 75% | {yes(C['C3']['passed'])} |",
         f"| C4 | planets kept | {frac(C['C4']['value'], C['C4']['n'])} | at least 70% | {yes(C['C4']['passed'])} |",
         f"| C5 | false positives ruled out | {frac(C['C5']['value'], C['C5']['n'])} | at least 50% | {yes(C['C5']['passed'])} |", '',
         '## Calls by group', '', '| | Strong candidate | Vetted | Not settled | Ruled out |', '| --- | --- | --- | --- | --- |']
    for lab, name in (('planet', 'Real planets'), ('false_positive', 'False positives')):
        c = m['counts'][lab]
        L.append(f"| {name} | {c['strong']} | {c['vetted']} | {c['not_settled']} | {c['ruled_out']} |")
    nc = nog['criteria']
    L += ['', '## With the Gaia rule-out tests switched off', '',
          'The held-out half had been used once before by Gaia tests only (see the pre-registration).', '',
          f"Planets kept {frac(nog['planets_kept'], nog['n_planets'])}; false positives kept {frac(nog['fps_kept'], nog['n_fps'])}; "
          f"ruled out {frac(nog['fps_caught'], nog['n_fps'])}. C1 {yes(nc['C1']['passed'])}, C2 {yes(nc['C2']['passed'])}.", '',
          '## Two more ways, from prereg/DEVIATIONS.md', '',
          f"- As literally pre-registered (small-planet gates for every size, so every giant fails its size gate): planets kept "
          f"{frac(v6['planets_kept'], v6['n_planets'])}, false positives kept {frac(v6['fps_kept'], v6['n_fps'])}; "
          f"C1 {yes(v6['criteria']['C1']['passed'])}, C2 {yes(v6['criteria']['C2']['passed'])}.",
          f"- Without TIC 361343239 (it was also in the giant-gate answer key): planets kept {frac(no54['planets_kept'], no54['n_planets'])}, "
          f"false positives kept {frac(no54['fps_kept'], no54['n_fps'])}; C1 {yes(no54['criteria']['C1']['passed'])}, C2 {yes(no54['criteria']['C2']['passed'])}.", '',
          '## False positives by kind', '', '| Kind | n | ruled out | kept |', '| --- | --- | --- | --- |']
    for k_, b in sorted(by_kind.items()):
        L.append(f"| {k_} | {b['n']} | {b['caught']} | {b['kept']} |")
    L += ['', f"Blind search found the signal above its cutoff (information only): planets {found['planet']} of {m['n_planets']}, "
              f"false positives {found['false_positive']} of {m['n_fps']}.", '',
          '## Every star', '', 'FPP: TRICERATOPS mean of 20 runs; assumes the dip is real and a typical target.', '',
          '| Blind id | TIC | TOI | Truth | Kind | Gates | Our call | Why | FPP (range) |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r in rows:
        f_ = f"{r['fpp']:.3g} ({r['fpp_range'][0]:.2g}-{r['fpp_range'][1]:.2g})" if r['fpp'] is not None and r['fpp_range'] else ''
        L.append(f"| {r['blind_id']} | {r['tic']} | {r['toi']} | {r['disposition']} | {r['kind']} | {r['gate_set']} | {r['call']} | "
                 f"{str(r['why'])[:120].replace('|', '/')} | {f_} |")
    L += ['', f"Source: `{numbers['source']}`; numbers in `data/{OUT_JSON}`, written by `scripts/score.py`."]
    open(os.path.join(FOLDER, OUT_MD), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[:16]))


if __name__ == '__main__':
    main()
