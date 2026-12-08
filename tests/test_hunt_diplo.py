import json
import hunt_diplo as hd
import provenance


def test_install_keeps_pin_and_says_so_when_pypi_is_down(tmp_path, monkeypatch):
    # an outage is never a pass: the record must say it ran the pin, and why
    monkeypatch.setattr(hd, 'RECORD', str(tmp_path / 'r.json'))
    monkeypatch.setattr(hd.pb, 'pypi_releases', lambda: (_ for _ in ()).throw(OSError('down')))
    monkeypatch.setattr(hd, 'installed', lambda: hd.pb.pinned(open(hd.pb.REQ_IN).read()))
    monkeypatch.setattr(hd, 'tag_sha', lambda v: 'abc')
    monkeypatch.setattr(hd.subprocess, 'run', lambda *a, **k: type('R', (), {'returncode': 0, 'stderr': ''})())
    hd.install()
    rec = json.load(open(tmp_path / 'r.json'))
    assert rec['source'] == 'pin' and 'PyPI did not answer' in rec['note'] and rec['git_sha'] == 'abc'


def test_install_takes_newest_below_1_0(tmp_path, monkeypatch):
    monkeypatch.setattr(hd, 'RECORD', str(tmp_path / 'r.json'))
    monkeypatch.setattr(hd.pb, 'pypi_releases', lambda: ['0.13.0', '0.15.0', '0.16.0rc1', '1.0.0'])
    state = {'v': '0.13.0'}
    monkeypatch.setattr(hd, 'installed', lambda: state['v'])
    monkeypatch.setattr(hd, 'tag_sha', lambda v: 'sha-' + v)
    def run(cmd, **k):
        if cmd[:3] == ['uv', 'pip', 'install']:
            state['v'] = cmd[-1].split('==')[1]
        return type('R', (), {'returncode': 0, 'stderr': ''})()
    monkeypatch.setattr(hd.subprocess, 'run', run)
    hd.install()
    rec = json.load(open(tmp_path / 'r.json'))
    assert rec['version'] == '0.15.0' and rec['source'] == 'pypi-latest' and rec['git_sha'] == 'sha-0.15.0'


def test_provenance_has_diplo_release_key(tmp_path):
    p = provenance.write(str(tmp_path / 'o'))
    assert 'diplo_release' in json.load(open(p))
