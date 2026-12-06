"""Which quality gates actually do something on the scorecard's stars, and which stars changed answer between two
gate versions (audit gap 2, 5 Dec 2026; DIPLO roadmap test bench C, "which stars flipped").

Why: the scorecard's totals were identical from DIPLO 0.2.1 to 0.7.2, so nobody could tell whether a new gate was
never reached on these stars, or was reached and changed nothing, or gained one star and lost another. Totals hide a
gain and a loss that cancel. This report lists, for every gate:
  - how many signals it fails, set by set (known planets: a fail is a loss; false positives and upside-down signals:
    a fail is a catch), counting every gate a signal fails, not only the first;
  - how many of those it alone decides (the only gate the signal fails: switch that gate off and the answer flips);
  - gates that fail nothing anywhere ("not exercised": the scorecard cannot see a change to them);
and, with --base-cal, every row whose answer differs between the two gate versions, both ways.

It reads only what the scorecard already keeps (no downloads, a few seconds):
  fast tier (replayed here with the installed DIPLO's gates): the 24 known TOIs, the 500-star upside-down null, the
    pooled upside-down null of six searches, and the DEVELOPMENT half of the small-TOI answer key (the locked half is
    never read: AGENTS.md, never tune on a held-out set);
  deep tier (optional, --deep A.json [B.json]): the per-signal results a deep scorecard saved with --out (the
    "deep-scorecard" artifact of DIPLO's deep scorecard workflow). Runs saved before 6 Dec 2026 recorded only the first
    gate a signal failed, so their per-gate counts are "first fail" counts.

    python3 tools/gate_coverage.py                          # newest periodic_gates version, fast tier
    python3 tools/gate_coverage.py --cal 10 --base-cal 9    # ... and the rows that flipped from v9 to v10
    python3 tools/gate_coverage.py --cal 10 --base-cal 9 --deep old/scorecard.json new/scorecard.json

Report only. It never changes a number and judges nothing; the scorecard and its never-worse rule stay the judge.
"""
import argparse, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scorecard as sc  # noqa: E402

FAIL, UNM = 'fail', 'unmeasured'
# Set name -> what a fail means there. 'loss' sets hold real planets; 'catch' sets hold false positives or upside-down
# (null) signals.
SETS = {
    'toi': ('loss', 'known TOIs (24, recorded signal)'),
    'small_planet': ('loss', 'small-TOI planets (answer key, development half)'),
    'small_fp': ('catch', 'small-TOI false positives (answer key, development half)'),
    'null': ('catch', 'upside-down null (500 stars)'),
    'pooled_null': ('catch', 'upside-down signals of six other searches'),
}
DEEP_SETS = {'tois': 'loss', 'long_tois': 'loss', 'hard_known': 'loss', 'long_inject': 'loss', 'phys_inject': 'loss',
             'inject': 'loss', 'null': 'catch'}


def load_cal(version=None):
    if version is None:
        return sc.current_periodic_cal()
    return sc.gates.load('periodic_gates', int(version))


def _outcomes(V, star, cal, giant_switch):
    """{gate: outcome} for one measured signal, with the scorecard's own rule for which gate set judges it."""
    r = sc.gates.evaluate(V, star, [], [], cal)
    if giant_switch:
        size = next((o[2] for o in r.outcomes if o[0] == 'G3_size'), None)
        g = sc._giant_cal()
        lo, hi = next(x['cut'] for x in g['gates'] if x['id'] == 'G3_size')
        if isinstance(size, (int, float)) and size == size and lo <= size <= hi:
            r = sc.gates.evaluate(V, star, [], [], g)
    return {gid: o for gid, o, _, _ in r.outcomes}


def fast_rows(cal):
    """[(set, row id, {gate: outcome}, kept)] for every fast-tier row the scorecard counts, judged with `cal`.
    `kept` is True when the row passes every gate that counts for that set (the scorecard's own rule)."""
    rows = []
    trows = sc._jsonl(os.path.join(sc.TV, 'toi_triage.jsonl.gz'))
    for t in sc._tois():
        best = None
        for r in trows:
            if 'vet' in r and r['tic'] == t['tic'] and sc._match(r['vet']['P'], t['P']):
                o = {g: x for g, x in _outcomes(r['vet'], r['star'], cal, True).items() if g not in sc.KNOWN_GATES}
                ok = all(x == 'pass' for x in o.values())
                if best is None or (ok and not best[1]):
                    best = (o, ok)
        rows.append(('toi', f"TOI-{t['toi']}", best[0] if best else {}, bool(best and best[1])))
    for i, r in enumerate(sc._jsonl(os.path.join(sc.TV, 'periodic_null_triage.jsonl.gz'))):
        if 'vet' in r:
            o = _outcomes(r['vet'], r['star'], cal, False)
            rows.append(('null', f"TIC {r['tic']} #{i}", o, all(x == 'pass' for x in o.values())))
    if os.path.exists(sc.SMALL_KEY):
        for r in sc._jsonl(sc.SMALL_KEY):
            if 'V' not in r or not sc.dev_half(r['tic']):          # development half only; the locked half is never read
                continue
            o = {g: x for g, x in _outcomes(r['V'], r['star'], cal, False).items() if g not in sc.KNOWN_GATES + ('G0_stat',)}
            if r.get('alias_jump'):
                o = {g: UNM for g in o}                              # a different signal was measured: unmeasured
            planet = r['group'] == 'planet'
            kept = all(x == 'pass' for x in o.values()) if planet else not any(x == FAIL for x in o.values())
            rows.append(('small_planet' if planet else 'small_fp', f"TOI-{r['toi']}", o, kept))
    rows += pooled_null_rows(cal)
    return rows


def pooled_null_rows(cal):
    from transit import pipeline
    out = []
    for name in sc.POOLED_NULL:
        by_star = {}
        for r in sc._jsonl(os.path.join(sc.ROOT, 'searches', name, 'data', 'triage_inv.jsonl.gz')):
            if 'vet' in r:
                res = sc.gates.evaluate(r['vet'], r['star'], [], [], cal)
                by_star.setdefault(r['tic'], []).append(dict(r, verdict=res.verdict, outcomes=[list(o) for o in res.outcomes]))
        for tic, rs in sorted(by_star.items()):
            kept = [rs[i] for i in sorted(range(len(rs)), key=lambda i: -(rs[i]['vet'].get('snr') or 0))]
            for j, r in enumerate(kept):
                r['dup_of'] = pipeline.duplicate_of(r['vet'], [k['vet'] for k in kept[:j]])
            for c in pipeline.candidate_rows(kept):
                o = {g: x for g, x, _, _ in c['outcomes']}
                out.append(('pooled_null', f"{name} TIC {tic} P={float(c['vet']['P']):.5f}", o, c['verdict'] == 'PASS'))
    return out


def coverage(rows):
    """{gate: {set: dict(fail=, unmeasured=, decides=)}} plus {set: rows}."""
    cov = collections.defaultdict(lambda: collections.defaultdict(lambda: dict(fail=0, unmeasured=0, decides=0)))
    n = collections.Counter()
    for s, _, o, _ in rows:
        n[s] += 1
        fails = [g for g, x in o.items() if x == FAIL]
        for g, x in o.items():
            if x == FAIL:
                cov[g][s]['fail'] += 1
                cov[g][s]['decides'] += len(fails) == 1
            elif x == UNM:
                cov[g][s]['unmeasured'] += 1
    return cov, n


def flips(base_rows, rows):
    """Rows whose `kept` answer differs between the two runs: [(set, id, before, after, gates that changed)]."""
    b = {(s, i): (o, k) for s, i, o, k in base_rows}
    out = []
    for s, i, o, k in rows:
        if (s, i) not in b:
            continue
        ob, kb = b[(s, i)]
        if kb != k:
            changed = sorted(g for g in set(o) | set(ob) if o.get(g) != ob.get(g))
            out.append((s, i, kb, k, changed))
    return out


def _word(s, kept):
    kind = SETS.get(s, (DEEP_SETS.get(s, 'loss'),))[0]
    if kind == 'loss':
        return 'kept' if kept else 'lost'
    return 'let through' if kept else 'caught'


def markdown(cov, n, gate_order, fl=None, title='Fast tier', base_label=None, label=None, sets=SETS, rows=None):
    sets_here = [s for s in sets if n.get(s)]
    head = '| Gate | ' + ' | '.join(f"{s} ({n[s]})" for s in sets_here) + ' |'
    lines = [f'### {title}', '',
             'Each cell: signals the gate fails (of which it alone decides) / not measured. On known planets a fail '
             'is a loss; on false positives and upside-down signals it is a catch.', '', head,
             '|' + ' --- |' * (len(sets_here) + 1)]
    idle = []
    for g in gate_order:
        cells = []
        for s in sets_here:
            c = cov.get(g, {}).get(s, dict(fail=0, unmeasured=0, decides=0))
            cells.append(f"{c['fail']} ({c['decides']})" + (f" / {c['unmeasured']}" if c['unmeasured'] else ''))
        if not any(cov.get(g, {}).get(s, {}).get('fail') for s in sets_here):
            idle.append(g)
        lines.append(f'| `{g}` | ' + ' | '.join(cells) + ' |')
    tot = []
    for s in sets_here:
        k = sum(1 for r in (rows or []) if r[0] == s and r[3])
        tot.append(f"{s} {_word(s, True)} {k} of {n[s]}")
    if rows is not None:
        lines += ['', 'Totals: ' + '; '.join(tot) + '.']
    lines += ['', 'Not exercised (fails nothing in any set here, so a change to it cannot show on this tier): '
              + (', '.join(f'`{g}`' for g in idle) if idle else 'none') + '.']
    if fl is not None:
        lines += ['', f'Rows whose answer changed from {base_label} to {label}: {len(fl)}' + (' (none)' if not fl else ''), '']
        if fl:
            lines += ['| Set | Row | Before | After | Gates whose outcome changed |', '| --- | --- | --- | --- | --- |']
            for s, i, kb, k, ch in sorted(fl):
                lines.append(f"| {s} | {i} | {_word(s, kb)} | {_word(s, k)} | {', '.join(ch) or 'none listed'} |")
    return '\n'.join(lines)


# ---------------------------------------------------------------- deep tier, from saved scorecard runs
def deep_rows(path):
    """[(set, id, {gate: outcome}, kept)] from a deep scorecard saved with --out. Known planets and planted fakes: the
    signal at the true period (kept = it passes every gate). Upside-down stars (if saved): every signal that is not
    a copy (kept = a false alarm). Runs saved before 6 Dec 2026 hold only the first failing gate per signal."""
    import json
    d = json.load(open(path))['info']['deep']
    truth = {}
    for key, csvp in (('tois', sc.TOI_RECOVERY), ('long_tois', sc.LONG_TOIS), ('hard_known', sc.HARD_KNOWN)):
        truth[key] = {str(t['toi']): t['P'] for t in sc._tois(csvp)}
    out = []
    for key in ('tois', 'long_tois', 'hard_known', 'long_inject', 'phys_inject', 'inject', 'null'):
        for j, r in enumerate(d.get(key, [])):
            if 'error' in r:
                continue
            sigs = r.get('signals', [])
            if key == 'null':
                for s in sigs:
                    if s.get('dup_of') is None:
                        out.append((key, f"TIC {r.get('tic')} P={s['P']:.5f}", _sig_outcomes(s), bool(s['ok'])))
                continue
            if key in truth:
                P, rid = truth[key].get(str(r.get('toi'))), f"TOI-{r.get('toi')}"
            else:
                tr = r.get('truth')
                P = tr['P'] if isinstance(tr, dict) else (tr[0] if tr else None)
                rid = f"{key} #{j} TIC {r.get('tic')} P={P:.3f}" if P else f'{key} #{j}'
            if P is None:
                continue
            hits = [s for s in sigs if sc._match(s['P'], P)]
            best = next((s for s in hits if s['ok']), hits[0] if hits else None)
            out.append((key, rid, _sig_outcomes(best) if best else {'not found': FAIL}, bool(best and best['ok'])))
    return out


def _label_ids():
    """Gate label -> gate id, over every registered periodic_gates and giant_gates version (older scorecard runs saved
    the label of the first failing gate, and a label's cut text changes between versions)."""
    import glob, re
    out = {}
    for fam in ('periodic_gates', 'giant_gates'):
        for p in glob.glob(os.path.join(sc.ROOT, 'calibration', f'{fam}_v*.yaml')):
            try:
                cal = sc.gates.load(fam, int(re.search(r'_v(\d+)\.yaml$', p).group(1)))
            except Exception:
                continue
            for g in cal.get('gates', []):
                if g.get('label'):
                    out.setdefault(g['label'], g['id'])
    return out


_LABELS = None


def _sig_outcomes(s):
    global _LABELS
    if s.get('nonpass') is not None:                       # every gate that did not pass (scorecards from 6 Dec 2026)
        return dict(s['nonpass'])
    v = s.get('verdict') or ''
    if v == 'PASS':
        return {}
    if _LABELS is None:
        _LABELS = _label_ids()
    return {_LABELS.get(v, v): FAIL}                       # older runs: the first failing gate only


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--cal', type=int, help='periodic_gates version to judge with (default: the newest)')
    ap.add_argument('--base-cal', type=int, help='also judge with this version and list the rows that flipped')
    ap.add_argument('--deep', nargs='+', metavar='SCORECARD_JSON',
                    help='deep tier: one saved scorecard (coverage), or two (older first: also the rows that flipped)')
    ap.add_argument('--deep-labels', nargs=2, metavar=('OLD', 'NEW'), help='names for the two deep runs (e.g. 0.7.2 0.8.0)')
    ap.add_argument('--no-fast', action='store_true', help='skip the fast tier')
    ap.add_argument('--out', help='also write the report to this Markdown file')
    a = ap.parse_args(argv)
    parts = []
    if not a.no_fast:
        cal = load_cal(a.cal)
        order = [g['id'] for g in cal['gates'] if g['id'] not in sc.KNOWN_GATES]
        rows = fast_rows(cal)
        cov, n = coverage(rows)
        fl = None
        if a.base_cal is not None:
            fl = flips(fast_rows(load_cal(a.base_cal)), rows)
        parts.append(markdown(cov, n, order, fl, f"Fast tier, periodic_gates_v{cal['version']}",
                              f'periodic_gates_v{a.base_cal}', f"periodic_gates_v{cal['version']}", rows=rows))
    if a.deep:
        rows = deep_rows(a.deep[-1])
        cov, n = coverage(rows)
        order = sorted(cov)
        fl = flips(deep_rows(a.deep[0]), rows) if len(a.deep) > 1 else None
        ds = {k: (v, k) for k, v in DEEP_SETS.items()}
        parts.append(markdown(cov, n, order, fl, 'Deep tier (real light curves, from the saved scorecard runs)',
                              a.deep_labels[0] if a.deep_labels else a.deep[0],
                              a.deep_labels[1] if a.deep_labels else a.deep[-1], sets=ds, rows=rows))
    text = '\n\n'.join(parts)
    print(text)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
