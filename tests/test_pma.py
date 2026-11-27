"""Hipparcos-Gaia proper-motion anomaly (tools/transit/pma.py, calibration/pma_v1.yaml). Offline."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import pma  # noqa: E402

ST = dict(gaia=dict(source_id=2322460207617992576))
ROW = dict(GaiaEDR3=2322460207617992576, snrPMaH2EG3b=0.8, BinH2EG3b=0, dVt=12.0, e_dVt=10.0, M23au=1.2, M25au=1.5)


def one(row, st=ST):
    (c,) = pma.run(st, lookup=lambda sid: row)
    assert c.test == 'gaia.pm_anomaly' and c.outcome == 'info'
    return c


def test_quiet_star_not_flagged():
    assert one(dict(ROW)).extra['flag'] is False


def test_anomaly_goes_red():
    c = one(dict(ROW, snrPMaH2EG3b=4.06, BinH2EG3b=1, dVt=131.0, M23au=47.2))
    assert c.extra['flag'] is True and c.extra['M23au'] == 47.2 and 'Jupiter masses' in c.reason


def test_missing_is_not_measured():
    assert one(None).extra['flag'] is None                          # not a Hipparcos star
    assert one(dict(ROW, snrPMaH2EG3b=None)).extra['flag'] is None
    assert one(dict(ROW), st=dict(gaia=None)).extra['flag'] is None
    def down(sid):
        raise RuntimeError('VizieR down')
    (c,) = pma.run(ST, lookup=down)
    assert c.extra['flag'] is None
