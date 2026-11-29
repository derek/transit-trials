"""Record the 20-run TRICERATOPS scores made by tri20.py (28 Nov 2026):
copy each raw result into its case folder, add one verdicts row per star, mark that star's old 3-run row
as replaced (vd.supersede(..., star=...)), and write provenance.json beside the copies.
    python3 record_tri20.py WORKDIR TIC [TIC ...]"""
import sys, os, json, shutil
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd                          # the project's shared table (tools/verdicts.py is a data-free snapshot)
assert vd.__file__.startswith('/mnt/project-files/'), vd.__file__
sys.path.insert(0, os.path.join(REPO, 'tools'))
import provenance

MODEL = os.environ.get('TT_MODEL', 'claude-opus-5-5')
CASES = {177037840: ('TTC-0011', 'P=11.24323d', '2026-11-26_toi-revet-batch_e10b1e', 'tess-spoc'),
         235057120: ('TTC-0013', 'P=13.17428d', '2026-11-26_toi-revet-batch_e10b1e', 'tess-spoc'),
         384482338: ('TTC-0021', 'P=3.67272d', '2026-11-26_toi-revet-batch_e10b1e', 'qlp'),
         402710280: ('TTC-0022', 'P=36.33986d', '2026-11-26_external-zenodo_d6f9b9', 'tesscut')}
NAME = 'triceratops_20runs_2026-11-28.json'

work = sys.argv[1]
run = vd.Run(sample='rescore-vetted-triceratops-20runs', threshold_version='deep_tests_v5 (information only)',
             code_version=f'searches/TTS-0009/scripts/tri20.py;model={MODEL}')
for tic in map(int, sys.argv[2:]):
    case, sig, old_run, src = CASES[tic]
    raw = os.path.join(work, str(tic), f'{tic}_triceratops_20runs.json')
    r = json.load(open(raw))
    dest = os.path.join(REPO, 'cases', case, 'data'); os.makedirs(dest, exist_ok=True)
    shutil.copy(raw, os.path.join(dest, NAME))
    shutil.copy(os.path.join(work, str(tic), f'{tic}_runs.jsonl'), os.path.join(dest, 'triceratops_20runs_2026-11-28_runs.jsonl'))
    rel = f'cases/{case}/data/{NAME}'
    run.add(tic, 'fpp.triceratops', r['outcome'], value=r['value'], threshold=r['cut'], signal_id=sig, source=src,
            reason=f"{r['reason']}. Raw: {rel}")
    if r['outcome'] != 'unmeasured':
        vd.supersede(f'Three single TRICERATOPS runs from a separate script; replaced by the 20-run deep_tests_v5 score in {rel} '
                     '(sample rescore-vetted-triceratops-20runs)', run_id=old_run, test='fpp.triceratops',
                     star=tic, by=f'{MODEL} (thread "Re-score the vetted cases tonight")')
    provenance.write(dest, inputs=[raw], calibration=[os.path.join(REPO, 'calibration/deep_tests_v5.yaml')], model=MODEL,
                     extra=dict(sample='rescore-vetted-triceratops-20runs', tic=tic, outcome=r['outcome']))
    print(tic, r['outcome'], r['reason'])
run.flush()
print('verdicts run', run.run_id)
