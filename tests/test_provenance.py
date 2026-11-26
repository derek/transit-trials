import json
import provenance


def test_provenance_records_hashes(tmp_path):
    f = tmp_path / 'in.csv'; f.write_text('a,b\n1,2\n')
    p = provenance.write(str(tmp_path / 'out'), inputs=[str(f)], calibration=['calibration/periodic_gates_v2.yaml'], model='claude-opus-5-5')
    rec = json.load(open(p))
    assert len(rec['inputs'][str(f)]) == 64 and rec['calibration'] and 'utc' in rec and 'git_sha' in rec and rec['model'] == 'claude-opus-5-5'
