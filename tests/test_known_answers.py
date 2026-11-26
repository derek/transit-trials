"""Known-answer stars: the gates must reproduce what really happened (tests/expected_values.json)."""
import json, os
import pytest
import gates

E = json.load(open(os.path.join(os.path.dirname(__file__), 'expected_values.json')))
CASES = [(c, cal) for c in E['cases'] for cal in c['expect']]


@pytest.mark.parametrize('case,calname', CASES, ids=[f"{c['name']}|{k}" for c, k in CASES])
def test_known_answer(case, calname):
    name, v = calname.rsplit('_v', 1)
    r = gates.evaluate(case['vet'], case['star'], case['tce_periods'], case['known_periods'], gates.load(name, int(v)))
    exp = case['expect'][calname]
    if isinstance(exp, str):
        assert r.verdict == exp
    else:
        got = {g: o for g, o, _, _ in r.outcomes}
        assert got[exp['gate']] == exp['outcome']
