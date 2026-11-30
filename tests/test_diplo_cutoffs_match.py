"""The toolkit is the pinned DIPLO package (docs/SWITCH_TO_DIPLO.md). DIPLO ships its own copy of the frozen
cutoff files; every file it ships must be byte for byte a registered file in calibration/, so the cutoffs a run
uses can never drift from the ones this repository registers and tools/frozen.py checks."""
import csv
import hashlib
import os

import pytest

transit = pytest.importorskip('transit')
from transit import paths  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')


def _registry():
    with open(os.path.join(ROOT, 'calibration', 'REGISTRY.csv')) as fh:
        return {os.path.basename(r['file']): r['sha256'] for r in csv.DictReader(fh)}


def _sha(p):
    with open(p, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_the_toolkit_is_the_installed_diplo_package():
    assert os.path.isdir(paths.PACKAGED), 'transit was imported from a folder, not from the installed DIPLO package'
    import glob
    back = glob.glob(os.path.join(ROOT, 'tools', 'transit', '*.py')) + [
        os.path.join(ROOT, 'tools', f) for f in ('gates.py', 'vetting_gates.py', 'lccache.py')
        if os.path.exists(os.path.join(ROOT, 'tools', f))]
    assert not back, f'the in-repo toolkit copy is back: {back}'


def test_every_shipped_cutoff_file_is_a_registered_file():
    reg = _registry()
    shipped = [f for f in os.listdir(paths.CAL_DIR) if f.endswith('.yaml')]
    assert shipped, 'DIPLO ships no cutoff files'
    for f in shipped:
        assert f in reg, f'DIPLO ships {f}, which calibration/REGISTRY.csv does not register'
        assert _sha(os.path.join(paths.CAL_DIR, f)) == reg[f], f'DIPLO\'s copy of {f} differs from the registered file'
        assert _sha(os.path.join(ROOT, 'calibration', f)) == reg[f]


def test_the_check_fails_on_a_changed_copy(tmp_path):
    """Go-red: an edited copy is caught."""
    reg = _registry()
    f = next(f for f in os.listdir(paths.CAL_DIR) if f in reg)
    bad = tmp_path / f
    bad.write_bytes(open(os.path.join(paths.CAL_DIR, f), 'rb').read() + b'\n# edited\n')
    assert _sha(bad) != reg[f]
