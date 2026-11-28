"""verdicts.supersede(star=...) marks one star's rows in a run and leaves the run's other stars alone
(28 Nov 2026: the 20-run TRICERATOPS re-scores replaced three stars' rows in runs that also hold
other stars). Runs against a temporary copy of the table folders, never the real data."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import verdicts as vd  # noqa: E402


def _tmp_table(monkeypatch, tmp_path):
    monkeypatch.setattr(vd, 'RUNS', str(tmp_path / 'runs'))
    monkeypatch.setattr(vd, 'SUPERSEDE', str(tmp_path / 'supersede'))
    vd._invalidate()
    r = vd.Run(sample='t-sample', code_version='test', run_id='2026-11-28_t-sample_aaaaaa')
    for tic in (1, 2):
        r.add(tic, 'fpp.triceratops', 'info', value=0.1 * tic)
    r.flush()


def test_star_limits_a_supersession_to_that_star(monkeypatch, tmp_path):
    _tmp_table(monkeypatch, tmp_path)
    # an old-style file without the star_id column must still match the whole run
    os.makedirs(vd.SUPERSEDE, exist_ok=True)
    (tmp_path / 'supersede' / '2026-11-01_old.csv').write_text(
        'run_id,sample,test,threshold_version,note,date,by\nnone,,fpp.triceratops,,old note,2026-11-01,x\n')
    vd.supersede('replaced by 20 runs', run_id='2026-11-28_t-sample_aaaaaa', test='fpp.triceratops', star=1)
    d = vd.table(refresh=True).set_index('star_id')['superseded']
    assert d['TIC 1'] == 'replaced by 20 runs'
    assert d['TIC 2'] == ''          # the other star in the same run still stands


def test_without_star_the_whole_run_is_marked(monkeypatch, tmp_path):
    _tmp_table(monkeypatch, tmp_path)
    vd.supersede('cutoff too loose', run_id='2026-11-28_t-sample_aaaaaa')
    d = vd.table(refresh=True).set_index('star_id')['superseded']
    assert d['TIC 1'] == d['TIC 2'] == 'cutoff too loose'
