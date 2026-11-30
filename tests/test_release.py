"""Automatic releases (tools/release.py, docs/VERSIONING.md): which merges make one, and its number."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import release  # noqa: E402


@pytest.mark.parametrize('path,method', [
    ('requirements.lock', True), ('tools/transit/periodic.py', True), ('calibration/deep_tests_v6.yaml', True), ('tools/gates.py', True),
    ('tools/lccache.py', True), ('cases/TTC-0007/case.yaml', False), ('site/build.py', False),
    ('docs/PROCESS_GUIDE.md', False), ('searches/TTS-0001/REPORT.md', False), ('tools/release.py', False),
])
def test_only_method_files_make_a_release(path, method):
    assert release.is_method_change(path) is method


def test_next_version():
    assert release.next_version({}) == 'v1.0'                                   # the first release
    assert release.next_version({'v1.0': 'd'}) == 'v1.1'
    assert release.next_version({'v1.0': 'd', 'v1.9': 'd'}) == 'v1.10'         # numbers, not text
    assert release.next_version({'v1.3': 'd'}, {'v2.0': 'x', 'v1.3': 'y'}) == 'v2.0'   # a major step named by hand
    assert release.next_version({'v1.3': 'd'}, {'v1.2': 'x'}) == 'v1.4'          # an old heading changes nothing


def test_bad_version_and_changelog_heading_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        release.vkey('1.0')
    f = tmp_path / 'CHANGELOG.md'
    f.write_text('# Changelog\n\n## Next one\n')
    with pytest.raises(ValueError):
        release.changelog_versions(str(f))
    f.write_text('## v1.0\nx\n## v1.0\ny\n')
    with pytest.raises(ValueError):
        release.changelog_versions(str(f))


def test_repo_changelog_parses():
    cl = release.changelog_versions()
    assert 'v1.0' in cl and cl['v1.0']


def test_notes_put_method_changes_first_and_say_candidate():
    prs = [{'pr': 1, 'title': 'New case', 'method': False}, {'pr': 2, 'title': 'deep_tests_v6', 'method': True}]
    notes = release.notes_for('v1.1', 'v1.0', prs, {'v1.1': 'Why it changed.'})
    assert notes.index('Why it changed.') < notes.index('deep_tests_v6 (#2)') < notes.index('New case (#1)')
    assert 'candidate, not a confirmed planet' in notes
    assert '(#1)' not in release.notes_for('v1.0', None, prs, {})                # first release: no full PR list
