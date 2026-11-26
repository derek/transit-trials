"""Perturbation and determinism.

- perturbation: nudging every measured number by 0.1% (far below its error bar) must not change
  any known-answer verdict, unless the case sits right on a cutoff (then it is listed and skipped);
- determinism: the same input gives the identical result twice, and after a JSON round trip.
"""
import copy, json, os, random
import gates

E = json.load(open(os.path.join(os.path.dirname(__file__), 'expected_values.json')))
CAL = gates.load('periodic_gates', 1)


def _nudge(V, rng, f):
    W = copy.deepcopy(V)
    for k, x in W.items():
        if isinstance(x, (int, float)) and not isinstance(x, bool) and k != 'ntr':
            W[k] = x * (1 + f * rng.uniform(-1, 1))
        elif isinstance(x, list):
            W[k] = [y * (1 + f * rng.uniform(-1, 1)) for y in x]
    return W


def _margin(case):
    """Smallest relative distance of any measured gate value from its cutoff."""
    r = gates.evaluate(case['vet'], case['star'], case['tce_periods'], case['known_periods'], CAL)
    m = 1.0
    for g in CAL['gates']:
        o = next(x for x in r.outcomes if x[0] == g['id'])
        if 'cut' in g and isinstance(o[2], float):
            cuts = g['cut'] if isinstance(g['cut'], list) else [g['cut']]
            for c in cuts:
                if c:
                    m = min(m, abs(o[2] - c) / abs(c))
    return m


def test_small_perturbations_keep_verdicts():
    rng = random.Random(20261126)
    for case in E['cases']:
        if _margin(case) < 0.01:
            continue
        base = gates.evaluate(case['vet'], case['star'], case['tce_periods'], case['known_periods'], CAL).verdict
        for _ in range(20):
            V = _nudge(case['vet'], rng, 1e-3)
            assert gates.evaluate(V, case['star'], case['tce_periods'], case['known_periods'], CAL).verdict == base, case['name']


def test_deterministic():
    for case in E['cases']:
        a = gates.evaluate(case['vet'], case['star'], case['tce_periods'], case['known_periods'], CAL)
        b = gates.evaluate(json.loads(json.dumps(case['vet'])), case['star'], case['tce_periods'], case['known_periods'], CAL)
        assert a.verdict == b.verdict and repr(a.outcomes) == repr(b.outcomes)
