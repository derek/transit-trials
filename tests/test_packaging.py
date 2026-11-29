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


def _repo_lccache():
    """tools/lccache.py itself (the project folder's working copy may come first on sys.path)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('lccache_repo', os.path.join(ROOT, 'tools', 'lccache.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_light_curve_mirror_url():
    """archive.stsci.edu outages fall back to MAST's download API for the same file."""
    lc = _repo_lccache()
    u = lc.lc_url(402710280, "tess-spoc", 39)
    m = lc.mirror_url(u)
    assert m.startswith(lc.MAST_DOWNLOAD + "mast:HLSP/tess-spoc/s0039/")
    assert m.endswith(u.rsplit("/", 1)[1])
    two = "https://archive.stsci.edu/missions/tess/tid/s0014/0000/0004/0271/0280/x-s_lc.fits"
    assert lc.mirror_url(two) == lc.MAST_DOWNLOAD + "mast:TESS/product/x-s_lc.fits"
    assert lc.mirror_url("https://example.org/a.fits") is None and lc.mirror_url(None) is None


def test_light_curve_mirror_only_on_outage(monkeypatch):
    """A 404 (no file) is an answer and is not retried; an outage on both is still an outage."""
    lc = _repo_lccache()
    calls = []

    def fake(url, **k):
        calls.append(url)
        raise lc.FetchError(url)
    monkeypatch.setattr(lc, "_http", fake)
    u = lc.lc_url(402710280, "tess-spoc", 39)
    try:
        lc._http_lc(u)
        assert False, "an outage on both hosts must raise"
    except lc.FetchError:
        pass
    assert calls == [u, lc.mirror_url(u)]
    calls.clear()
    monkeypatch.setattr(lc, "_http", lambda url, **k: calls.append(url))
    assert lc._http_lc(u) is None and calls == [u]


def test_cache_outside_the_project_goes_to_the_home_folder(monkeypatch, tmp_path):
    """Installed elsewhere (no project folder, no LCCACHE_ROOT), the cache lives under ~/.cache/diplo."""
    monkeypatch.delenv('LCCACHE_ROOT', raising=False)
    monkeypatch.setenv('HOME', str(tmp_path))
    real = os.path.isdir
    monkeypatch.setattr(os.path, 'isdir', lambda p: False if p == '/mnt/project-files/shared-data' else real(p))
    lc = _repo_lccache()
    assert lc.ROOT == str(tmp_path / '.cache' / 'diplo' / 'shared')
    monkeypatch.setenv('LCCACHE_ROOT', '/somewhere')
    assert _repo_lccache().ROOT == '/somewhere'


def test_diplo_setup_patch_is_safe_to_run_again(tmp_path):
    """Running diplo-setup twice must not edit the same line twice (it once wrote
    `trapezoid as trapezoid as trapz`, which stopped TRICERATOPS importing); it also repairs that."""
    from transit.fix_pytransit import patch
    f = tmp_path / 'ldmodel.py'
    f.write_text('from numpy import linspace, trapz, sqrt, int\n')
    patch(str(tmp_path))
    once = f.read_text()
    assert once == 'from numpy import linspace, trapezoid as trapz, sqrt\n'
    assert patch(str(tmp_path))[0] == 0 and f.read_text() == once
    f.write_text('from numpy import linspace, trapezoid as trapezoid as trapz, sqrt\n')
    patch(str(tmp_path))
    assert f.read_text() == once
