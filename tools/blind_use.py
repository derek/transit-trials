"""How much has the project used a star? (docs/BLIND_TESTS.md, "What counts as used", Derek, 7 Dec 2026.)

Sealed blind sets draw only stars the project has not used. Until set D "used" meant "named anywhere": in the
repository, the project files or the verdicts table. That also shut out stars that were only looked up in a list or
studied with a different method (eclipse or transit timing, a Kepler cross-check, a Gaia catalogue look-up), where
the transit search and its vetting tests never ran. This module sorts every named star into two classes:

  used             the transit search or a vetting test ran on it, or it sits in a scorecard, test, calibration
                   file, case, blind or fresh set, or in any place not on the short allow-list below
  lightly touched  every place that names it is on the allow-list AND every row it has in the verdicts table is a
                   list match, a Gaia look-up or a timing or Kepler check (or comes from the TOI answer-key study,
                   which sets A to D do not count as use either)

A star named nowhere is never used. Lightly touched stars may enter a sealed set, always reported apart from
never-used stars. When in doubt a star is used: both lists are allow-lists, and anything new is "used" until a
person adds it here with a reason.

    python3 tools/blind_use.py count SET_INPUTS_DIR [SET_INPUTS_DIR ...]     # totals only, never a star
"""
import json, os, sys

# Verdict-table test families (the part of a test name before the dot) that do not run the transit search or a
# vetting test on the star's light curve.
LIGHT_FAMILIES = {
    'novelty': 'match against published lists',
    'known': 'match against NASA lists',
    'gaia': 'Gaia catalogue look-up',
    'etv': 'eclipse timing of an eclipsing pair',
    'ttv': 'transit timing of a listed planet',
    'kepler': 'Kepler/K2 second look, information only (TTS-0050)',
}
# The TOI answer-key study (TTS-0011): its rows are the pool the sets draw from, and sets A to D do not count them.
ANSWER_KEY_SOURCES = ('discovery-vetting-tests',)
# Places (names as written by fresh_scorecard.used_tics and the set builders) whose work on a star was only of the
# kinds above. The verdicts table is here because its rows are checked one by one by family.
LIGHT_SOURCES = {
    'verdicts table (all runs but the TOI study)': 'checked row by row',
    'repo searches/TTS-0041': "Gaia's own transit list: stars with a known planet were only matched, not searched",
    'repo searches/TTS-0050': 'Kepler/K2 second look, information only',
    'repo searches/TTS-0012': 'transit-timing search',
    'repo searches/TTS-0060': 'eclipse timing, round 2',
    'repo searches/TTS-0074': 'eclipse-timing sweep',
    'repo searches/TTS-0090': 'eclipse timing from full-frame images',
    'repo searches/TTS-0177': 'eclipse timing against Gaia DR4 orbits',
    'repo ops/gaia-dr4': 'Gaia DR4 plan and look-ups',
    'project-files discovery-tess-planets': 'holds the transit-timing work (other work there writes verdict rows, which are checked)',
    'project-files discovery-gaia-dr4': 'Gaia look-ups',
    'project-files discovery-third-bodies': 'eclipse timing',
}


def merge_sources(dicts):
    """One {source: set of TICs} from several sets' used lists. A set's "exclusion list" entry is the union of an
    older set's whole list: it is dropped, so pass that older set's own list as well."""
    out = {}
    for d in dicts:
        for k, v in d.items():
            if 'exclusion list' in k:
                continue
            out.setdefault(k, set()).update(int(x) for x in v)
    return out


def classify(by_source, verdict_rows):
    """{tic: 'used' | 'light'} for every star any source names. `verdict_rows` is an iterable of (tic, test, source)
    from the verdicts table. A star named by the verdicts table with no row here is 'used' (it cannot be checked)."""
    named, hard = set(), set()
    for k, v in by_source.items():
        named |= v
        if k not in LIGHT_SOURCES:
            hard |= v
    seen = set()
    for tic, test, source in verdict_rows:
        tic = int(tic)
        seen.add(tic)
        if any(a in str(source or '') for a in ANSWER_KEY_SOURCES):
            continue                                    # the pool itself: neither names nor uses the star
        if str(test).split('.')[0] not in LIGHT_FAMILIES:
            named.add(tic)                              # a light row alone (a bulk Gaia look-up) does not name a star
            hard.add(tic)
    for k, v in by_source.items():
        if k.startswith('verdicts table'):
            hard |= v - seen
    return {t: ('used' if t in hard else 'light') for t in named}


def _count(dirs):
    import pandas as pd
    sys.path.insert(0, '/mnt/project-files/shared-data')
    import verdicts as vd
    V = vd.table()
    if len(V) < 100000:
        sys.exit('verdicts table did not load: count nothing')
    by = merge_sources(json.load(open(os.path.join(d, f))) for d in dirs
                       for f in ('used.json', 'exclusions_by_source.json') if os.path.exists(os.path.join(d, f)))
    col = [c for c in V.columns if c.lower() in ('tic', 'tic_id')][0]
    V = V[pd.to_numeric(V[col], errors='coerce').notna()]
    cls = classify(by, zip(V[col].astype('int64'), V['test'], V['source']))
    toi = pd.read_pickle(os.path.join(dirs[-1], 'toi.pkl'))
    out = {}
    for lab, disp in (('confirmed planets (CP, KP)', ('CP', 'KP')), ('false positives (FP)', ('FP',))):
        t = {int(x) for x in toi.loc[toi['TFOPWG Disposition'].isin(disp), 'TIC ID']}
        out[lab] = dict(stars=len(t), never_named=sum(x not in cls for x in t),
                        lightly_touched=sum(cls.get(x) == 'light' for x in t), used=sum(cls.get(x) == 'used' for x in t))
    return out


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'count':
        print(json.dumps(_count(sys.argv[2:]), indent=1))
    else:
        sys.exit(__doc__)
