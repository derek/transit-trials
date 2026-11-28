"""The CI shortcut for website-only pull requests must never skip signal tests for anything else."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import ci_scope  # noqa: E402


def test_website_only_change_runs_website_tests():
    assert ci_scope.scope(['site/templates/base.html', 'site/static/style.css', 'tests/test_site.py']) == 'site'


@pytest.mark.parametrize('paths', [
    [],                                                     # nothing known: run everything
    ['site/templates/base.html', 'tools/gates.py'],         # one signal file is enough
    ['calibration/vetting_gates_v1.yaml'],
    ['cases/TTC-0001/case.yaml'],
    ['searches/TTS-0001/REPORT.md'],
    ['tests/test_gates.py'],
    ['.github/workflows/ci.yml'],
    ['tools/ci_scope.py'],
    ['site/../tools/gates.py'],
    ['sitemap/tools.py'],
])
def test_anything_else_runs_the_full_suite(paths):
    assert ci_scope.scope(paths) == 'full'
