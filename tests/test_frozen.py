"""Frozen cutoffs: fails if any registered calibration file changed, or the registry lost a row."""
import frozen


def test_calibration_registry_unchanged():
    bad = frozen.problems()
    assert not bad, '\n'.join(bad)
