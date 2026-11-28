"""DIPLO step 1 (docs/STANDALONE.md): the toolkit can be installed, and an installed copy finds the same
frozen cutoffs and stamps its version without git. Go-red: a missing cutoff folder must stop the run."""
import importlib, os, shutil, tomllib

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _pyproject():
    with open(os.path.join(ROOT, 'pyproject.toml'), 'rb') as fh:
        return tomllib.load(fh)


def test_calibration_is_shipped_unchanged_inside_the_package():
    wheel = _pyproject()['tool']['hatch']['build']['targets']['wheel']
    assert wheel['force-include'] == {'calibration': 'transit/_calibration'}
    sdist = _pyproject()['tool']['hatch']['build']['targets']['sdist']['only-include']
    assert 'calibration' in sdist


def test_wheel_holds_every_top_level_module_the_toolkit_imports():
    wheel = _pyproject()['tool']['hatch']['build']['targets']['wheel']['only-include']
    for mod in ('gates', 'vetting_gates', 'lccache'):      # imported by transit.pipeline / data / vetting
        assert f'tools/{mod}.py' in wheel
    assert 'tools/transit' in wheel


def test_version_comes_from_the_toolkit():
    assert _pyproject()['tool']['hatch']['version']['path'] == 'tools/transit/__init__.py'


def test_repo_runs_use_repo_calibration():
    from transit import paths
    assert os.path.samefile(paths.CAL_DIR, os.path.join(ROOT, 'calibration'))
    import gates, vetting_gates
    from transit import sgates, gaia_checks, kepler, lamost, pma, prereg, star_params
    for m in (gates, vetting_gates, sgates, gaia_checks, kepler, lamost, pma, prereg, star_params):
        assert m.CAL_DIR == paths.CAL_DIR, m.__name__


def test_env_override_and_packaged_copy(tmp_path, monkeypatch):
    from transit import paths
    copy = tmp_path / 'cal'
    shutil.copytree(os.path.join(ROOT, 'calibration'), copy)
    monkeypatch.setenv('DIPLO_CALIBRATION', str(copy))
    assert paths.cal_dir() == str(copy)
    monkeypatch.delenv('DIPLO_CALIBRATION')
    monkeypatch.setattr(paths, 'PACKAGED', str(copy))
    assert paths.cal_dir() == str(copy)


def test_go_red_missing_cutoffs_stop_the_run(tmp_path, monkeypatch):
    from transit import paths
    monkeypatch.setenv('DIPLO_CALIBRATION', str(tmp_path / 'nothing'))
    monkeypatch.setattr(paths, 'PACKAGED', str(tmp_path / 'nothing'))
    monkeypatch.setattr(paths, 'REPO', str(tmp_path / 'nothing'))
    with pytest.raises(FileNotFoundError):
        paths.cal_dir()


def test_installed_copy_stamps_package_version_not_a_borrowed_commit(tmp_path, monkeypatch):
    import transit
    from transit import paths, record
    (tmp_path / '_calibration').mkdir()
    monkeypatch.setattr(paths, 'PACKAGED', str(tmp_path / '_calibration'))
    assert record.git_version() == f'transit@{transit.__version__}'


def test_repo_copy_still_stamps_the_commit():
    from transit import record
    v = record.git_version()
    assert v.startswith('transit@') and v != 'transit@nogit'
