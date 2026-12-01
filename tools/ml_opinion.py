"""A trained model's second opinion on a case: NASA's ExoMiner++ (information only, never changes a verdict).

In plain words: ExoMiner++ is a neural network from NASA Ames, trained on thousands of TESS signals that people
had already judged (planet, eclipsing binary, other false alarm). Shown a signal, it gives a 0-1 "planet-likeness"
score, averaged over 10 sub-models; the spread between them says how sure it is. It sits beside TRICERATOPS in
the "What do the standard statistics say?" group of the test report, as its peer: TRICERATOPS is a calculator
with written-down assumptions, ExoMiner a judge that learned from people. Neither changes a tier.

What it can and cannot score: it reads NASA's own detection report for a signal (a SPOC "TCE", from the 2-minute
or the TESS-SPOC full-frame pipeline), not a light curve on its own. So it can only score a signal that NASA's
pipeline also flagged, at NASA's period. Everything else is "not available", which is never a pass.

    python3 tools/ml_opinion.py cases/TTC-0014                  # look up, run, write data/ml_opinion.json
    python3 tools/ml_opinion.py cases/TTC-0014 --write-case     # also put the result into case.yaml
    python3 tools/ml_opinion.py --all --write-case               # every planet-type case

Needs Docker (NASA ships ExoMiner as a container, about 6 GB) and the MAST archive. Runs anywhere Docker runs:
a laptop, a cloud thread (`dockerd &` first) or GitHub Actions (.github/workflows/ml-opinion.yml). Trial and
reasoning: /mnt/project-files/ml-second-opinion/ (1 Dec 2026), docs/PROCESS_GUIDE.md.
"""
import argparse, csv, datetime, glob, io, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

IMAGE = 'ghcr.io/nasa/exominer:2.4.0'       # NASA's ExoMiner Pipeline release; model card Apache-2.0, code NASA Open Source Agreement
MODEL = 'cv_ensemble'                       # the 10-model ensemble: mean score and spread
TASK = 'planet-validation'                  # planet vs not-planet
KINDS = ('planet-candidate', 'single-transit', 'impostor')
SAME_TOL = 0.003                            # period ratio within 0.3% of 1 = the same signal
RELATED_NM = 3                              # n/m up to 3 = NASA found a related period (half, double, ...)
EVENT_WINDOW_D = 0.3                        # single dip: a NASA transit within this many days of our event
DATA = {'2min': 'TESS 2-minute data', 'ffi': 'TESS full-frame data'}


def where(row):
    s = str(row['sector_run'])
    return f"{DATA[row['mode']]}, Sector{'s' if '-' in s else ''} {s}"


# ---------------------------------------------------------------- matching (pure, tested in tests/test_ml_opinion.py)

def period_relation(p_ours, p_nasa, tol=SAME_TOL, max_nm=RELATED_NM):
    """'same' if the periods agree, 'related' if they are n/m apart (n, m <= max_nm), else None."""
    if not (p_ours and p_nasa and p_ours > 0 and p_nasa > 0):
        return None
    r = p_nasa / p_ours
    if abs(r - 1) <= tol:
        return 'same'
    for n in range(1, max_nm + 1):
        for m in range(1, max_nm + 1):
            if (n, m) != (1, 1) and abs(r - n / m) <= tol * n / m:
                return 'related'
    return None


def covers_event(p_nasa, t0_nasa, t_event, window=EVENT_WINDOW_D):
    """True if NASA's ephemeris puts a transit within `window` days of our single event (all times BTJD)."""
    if not (p_nasa and p_nasa > 0) or t0_nasa is None or t_event is None:
        return False
    k = round((t_event - t0_nasa) / p_nasa)
    return abs(t_event - (t0_nasa + k * p_nasa)) < window


def classify(case, rows):
    """Pick the NASA detections that are our signal. rows: ExoMiner prediction rows (dicts with tce_period,
    tce_time0bk, score, score_std, uid, sector_run, mode). Returns (match, chosen rows), match in
    'same' | 'nasa_version' | 'none'."""
    same, related = [], []
    for r in rows:
        if case.get('period'):
            rel = period_relation(case['period'], r['tce_period'])
            (same if rel == 'same' else related if rel == 'related' else []).append(r)
        elif case.get('event_btjd') is not None and covers_event(r['tce_period'], r['tce_time0bk'], case['event_btjd']):
            related.append(r)                    # a single dip folded by NASA at some period: their version, not ours
    if same:
        return 'same', same
    if related:
        return 'nasa_version', related
    return 'none', []


def result_line(match, chosen, case):
    """The one plain line shown in the test report."""
    tail = 'For information only; it never changes the verdict.'
    if match == 'none':
        return ("Not available: NASA's pipeline has no detection of this signal, and the model can only score those. "
                + tail)
    best = max(chosen, key=lambda r: (r['mode'] == '2min', r['n_sectors']))
    at = where(best)
    scores = ', '.join(f"{r['score']:.2f}" for r in chosen)
    others = '' if len(chosen) == 1 else f'; {len(chosen)} NASA reports in all, scoring {scores}'
    if match == 'same':
        return (f"ExoMiner++ scores NASA's own detection of this signal at {best['score']:.2f} out of 1 ({at}; its 10 "
                f"sub-models spread ±{best['score_std']:.2f}{others}). Above 0.5 leans planet. {tail}")
    what = (f"folded this dip at a {best['tce_period']:.2f}-day period" if not case.get('period')
            else f"found it at {best['tce_period']:.4g} days instead of {case['period']:.4g}")
    return (f"NASA's pipeline {what}, which our analysis does not support. ExoMiner++ scores that version "
            f"{best['score']:.2f} ({at}), so the score does not judge our signal. {tail}")


# ---------------------------------------------------------------- reading a case

def _first_float(text):
    m = re.search(r'(\d+(?:\.\d+)?)', str(text).replace(',', ''))
    return float(m.group(1)) if m else None


def read_case(case_dir):
    import yaml
    with open(os.path.join(case_dir, 'case.yaml'), encoding='utf-8') as fh:
        d = yaml.safe_load(fh)
    blob = ' '.join(str(d.get(k, '')) for k in ('name', 'aka', 'star'))
    m = re.search(r'TIC\s*(\d+)', blob)
    case = dict(dir=case_dir, number=d.get('number'), code_name=d.get('code_name'), kind=d.get('kind'),
                tic=int(m.group(1)) if m else None, period=None, event_btjd=None)
    for f in d.get('facts') or []:
        lab = str(f.get('label', '')).lower()
        if lab.startswith('period') and case['period'] is None:
            case['period'] = _first_float(f['value'])
        if lab.startswith('event') and case['event_btjd'] is None:
            mm = re.search(r'BTJD\s*([\d.]+)', str(f['value']))
            case['event_btjd'] = float(mm.group(1)) if mm else None
    if case['kind'] == 'single-transit':
        case['period'] = None                    # a single dip's period is only an estimate: match on the event time
    return case


# ---------------------------------------------------------------- data: NASA's reports, the star's RUWE, the run

def dv_runs(tic):
    """NASA's detection reports (DV XML) at MAST for a star: {'2min': ['1-39', ...], 'ffi': ['56-69', ...]}."""
    from astroquery.mast import Observations
    out = {}
    for mode, kw in (('2min', dict(obs_collection='TESS')),
                     ('ffi', dict(obs_collection='HLSP', provenance_name='TESS-SPOC'))):
        runs = set()
        obs = Observations.query_criteria(target_name=str(tic), **kw)
        if len(obs):
            for fn in Observations.get_product_list(obs)['productFilename']:
                m = re.search(r'-s(\d{4})-s(\d{4}).*dvr\.xml$', str(fn))
                if m:
                    runs.add(f'{int(m.group(1))}-{int(m.group(2))}')
        out[mode] = sorted(runs, key=lambda s: [int(x) for x in s.split('-')])
    return out


def ruwe(tic):
    """Gaia DR3 RUWE through the shared cache (the TIC lists DR2 ids; lccache.gaia_for_tic handles that).
    None if unavailable: ExoMiner then fills it in itself."""
    try:
        import lccache
        v = lccache.gaia_for_tic(int(tic)).get('ruwe')
        return float(v) if v is not None else None
    except Exception:
        return None


def run_exominer(pairs, mode, workdir, ruwe_rows, image=IMAGE):
    """Run NASA's container on [(tic, sector_run)] for one data mode. Returns the prediction rows."""
    os.makedirs(workdir, exist_ok=True)
    os.chmod(workdir, 0o777)
    with open(os.path.join(workdir, 'tics.csv'), 'w') as fh:
        fh.write('tic_id,sector_run\n' + ''.join(f'{t},{s}\n' for t, s in pairs))
    os.chmod(os.path.join(workdir, 'tics.csv'), 0o666)
    mounts = ['-v', f'{workdir}/tics.csv:/tics_tbl.csv', '-v', f'{workdir}:/outputs']
    ruwe_arg = 'gaiadr3'
    if ruwe_rows:
        with open(os.path.join(workdir, 'ruwe.csv'), 'w') as fh:
            fh.write('target_id,ruwe\n' + ''.join(f'{t},{v}\n' for t, v in ruwe_rows.items()))
        mounts += ['-v', f'{workdir}/ruwe.csv:/tics_ruwe.csv:ro']
        ruwe_arg = '/tics_ruwe.csv'
    env = []
    for k in ('HTTPS_PROXY', 'https_proxy', 'NO_PROXY'):
        if os.environ.get(k):
            env += ['-e', f'{k}={os.environ[k]}']
    ca = os.environ.get('ML_OPINION_CA_BUNDLE')     # a cloud thread behind a TLS proxy passes its CA bundle
    if ca:
        mounts += ['-v', f'{ca}:/ca.crt:ro']
        env += ['-e', 'REQUESTS_CA_BUNDLE=/ca.crt', '-e', 'SSL_CERT_FILE=/ca.crt', '-e', 'CURL_CA_BUNDLE=/ca.crt']
    cmd = (['docker', 'run', '--rm', '--network', 'host', '--shm-size=8g'] + env + mounts +
           ['-e', 'OMP_NUM_THREADS=1', '-e', 'TF_NUM_INTRAOP_THREADS=1', '-e', 'TF_NUM_INTEROP_THREADS=1', image,
            '--tic_ids_fp=/tics_tbl.csv', '--output_dir=/outputs', f'--data_collection_mode={mode}',
            '--num_processes=2', '--num_jobs=2', '--get_mast_urls_dv_reports=false',
            '--stellar_parameters_source=tess-spoc', f'--ruwe_source={ruwe_arg}', f'--task={TASK}',
            f'--exominer_model={MODEL}', '--max_model_workers=2', '--plot_inputs_to_model'])
    with open(os.path.join(workdir, 'docker_output.log'), 'w') as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    pred = os.path.join(workdir, 'predictions_spoc-tces_set.csv')
    if rc != 0 or not os.path.exists(pred):
        raise RuntimeError(f'ExoMiner run failed (exit {rc}); see {workdir}/docker_output.log')
    return read_predictions(pred, mode)


def read_predictions(path, mode):
    with open(path, encoding='utf-8') as fh:
        text = ''.join(line for line in fh if not line.startswith('#'))
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        a, b = [int(x) for x in (r['sector_run'] + '-' + r['sector_run']).split('-')[:2]]
        rows.append(dict(uid=r['uid'], tic=int(r['target_id']), mode=mode, sector_run=r['sector_run'],
                         n_sectors=b - a + 1, tce_period=float(r['tce_period']), tce_time0bk=float(r['tce_time0bk']),
                         tce_depth_ppm=float(r['tce_depth']), score=float(r['score']), score_std=float(r['score_std'])))
    return rows


def image_digest(image=IMAGE):
    try:
        return subprocess.run(['docker', 'image', 'inspect', '--format', '{{index .RepoDigests 0}}', image],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


# ---------------------------------------------------------------- one case

def opinion(case_dir, workroot, model_id, image=IMAGE):
    case = read_case(case_dir)
    when = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    res = dict(what="NASA ExoMiner++ score for this case's signal (information only, never changes the verdict)",
               model='ExoMiner++', image=image, image_digest=None, ensemble=MODEL, task=TASK, run_utc=when,
               tic=case['tic'], our_period_days=case['period'], our_event_btjd=case['event_btjd'],
               dv_runs=None, ruwe=None, rows=[], match=None, chosen=[], result=None, status=None)
    try:
        runs = dv_runs(case['tic'])
    except Exception as ex:
        res.update(status='unmeasured', result=f'Not measured: the MAST look-up failed ({type(ex).__name__}), which is '
                   'never counted as a pass. For information only; it never changes the verdict.')
        return case, res
    res['dv_runs'] = runs
    r = ruwe(case['tic'])
    res['ruwe'] = r
    for mode, sruns in runs.items():
        if sruns:
            wd = os.path.join(workroot, f"{case['number']}-{mode}")
            try:
                res['rows'] += run_exominer([(case['tic'], s) for s in sruns], mode, wd, {case['tic']: r} if r else {}, image)
            except Exception as ex:
                print(f'{case["number"]}: {ex}', file=sys.stderr)
                res.update(status='unmeasured', result='Not measured: the ExoMiner run failed, which is never counted '
                           'as a pass. For information only; it never changes the verdict.')
                return case, res
    res['image_digest'] = image_digest(image) if res['rows'] else None
    match, chosen = classify(case, res['rows'])
    res.update(match=match, chosen=[c['uid'] for c in chosen], result=result_line(match, chosen, case), status='done')
    if chosen:
        best = max(chosen, key=lambda x: (x['mode'] == '2min', x['n_sectors']))
        res['headline'] = dict(score=round(best['score'], 3), spread=round(best['score_std'], 3), uid=best['uid'],
                               data=where(best))
    res['model_id'] = model_id
    return case, res


def write_outputs(case, res, workroot):
    data = os.path.join(case['dir'], 'data')
    os.makedirs(data, exist_ok=True)
    with open(os.path.join(data, 'ml_opinion.json'), 'w') as fh:
        json.dump(res, fh, indent=1)
        fh.write('\n')
    for uid in res['chosen']:                               # NASA's input plots for the matched detections (small PDFs)
        for pdf in glob.glob(os.path.join(workroot, '*', 'plot_inputs_to_model', f"*tic{uid}_*.pdf")):
            shutil.copy(pdf, os.path.join(data, f"ml_opinion_{uid}.pdf"))


def case_yaml_entry(res):
    """The case.yaml lines this tool owns: one ml_opinion test entry, and the ml_opinion block."""
    test = '  - {test: ml_opinion, outcome: info, result: ' + json.dumps(res['result'], ensure_ascii=False) + '}'
    block = ['ml_opinion:', '  model: ExoMiner++', f"  image: {res['image']}", f"  run: '{res['run_utc'][:10]}'",
             f"  match: {res['match'] or 'unmeasured'}", '  source: data/ml_opinion.json']
    if res.get('headline'):
        h = res['headline']
        block += [f"  score: {h['score']}", f"  spread: {h['spread']}", f"  data: {json.dumps(h['data'])}"]
    return test, '\n'.join(block) + '\n'


def write_case_yaml(case_dir, res):
    """Replace (or add) this tool's lines in case.yaml, leaving every other line as it is."""
    path = os.path.join(case_dir, 'case.yaml')
    with open(path, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    test, block = case_yaml_entry(res)
    lines = [l for l in lines if not l.startswith('  - {test: ml_opinion,')]
    # drop an old ml_opinion block (top-level key and its indented lines)
    out, skip = [], False
    for l in lines:
        if l.startswith('ml_opinion:'):
            skip = True
            continue
        if skip and (l.startswith(' ') or l == ''):
            if l == '':
                skip = False
                out.append(l)
            continue
        skip = False
        out.append(l)
    lines = out
    # the test line goes right after the TRICERATOPS (fpp) line, its peer; else after the last test line
    tests_at = [i for i, l in enumerate(lines) if l.startswith('  - {test: ')]
    fpp = [i for i in tests_at if l_is(lines[i], 'fpp')]
    at = (fpp[-1] if fpp else tests_at[-1]) + 1
    lines.insert(at, test)
    text = '\n'.join(lines).rstrip('\n') + '\n' + block
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def l_is(line, test):
    return line.startswith(f'  - {{test: {test},')


def record_verdicts(case, res, model_id):
    """One verdicts row per star (outcome info, value = score)."""
    sys.path.insert(0, '/mnt/project-files/shared-data/tools')
    import verdicts as vd
    run = vd.Run(sample='ml-opinion-exominer', threshold_version='information only',
                 code_version=f"tools/ml_opinion.py;image={res['image']};model={model_id}")
    sig = f"P={case['period']}d" if case['period'] else f"event={case['event_btjd']}"
    if res['status'] != 'done':
        run.add(case['tic'], 'ml.exominer', 'unmeasured', reason=res['result'][:200], signal_id=sig)
    else:
        h = res.get('headline') or {}
        run.add(case['tic'], 'ml.exominer', 'info', value=h.get('score'), threshold='information only',
                reason=f"match={res['match']}; " + (f"spread={h.get('spread')}; {h.get('data')}" if h else 'no NASA detection of this signal'),
                signal_id=sig)
    run.flush()


def planet_cases():
    import yaml
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'TTC-*', 'case.yaml'))):
        with open(f, encoding='utf-8') as fh:
            if yaml.safe_load(fh).get('kind') in KINDS:
                out.append(os.path.dirname(f))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cases', nargs='*', help='case folders (cases/TTC-NNNN)')
    ap.add_argument('--all', action='store_true', help='every planet-type case')
    ap.add_argument('--write-case', action='store_true', help='also update case.yaml')
    ap.add_argument('--verdicts', action='store_true', help='also write rows to the shared verdicts table')
    ap.add_argument('--work', default=None, help='scratch folder for NASA run outputs')
    ap.add_argument('--image', default=IMAGE)
    ap.add_argument('--model-id', default=os.environ.get('ML_OPINION_MODEL_ID', 'human'),
                    help='the AI model running this (docs/MODELS.md)')
    a = ap.parse_args(argv)
    dirs = planet_cases() if a.all else [os.path.abspath(c) for c in a.cases]
    work = a.work or tempfile.mkdtemp(prefix='ml_opinion_')
    import provenance
    summary = []
    for d in dirs:
        case, res = opinion(d, os.path.join(work, os.path.basename(d)), a.model_id, a.image)
        write_outputs(case, res, os.path.join(work, os.path.basename(d)))
        provenance.write(os.path.join(d, 'data', 'ml_opinion_provenance'), model=a.model_id,
                         extra=dict(tool='tools/ml_opinion.py', image=res['image'], image_digest=res['image_digest']))
        if a.write_case:
            write_case_yaml(d, res)
        if a.verdicts:
            record_verdicts(case, res, a.model_id)
        h = res.get('headline') or {}
        summary.append((case['number'], case['code_name'], res['match'], h.get('score'), h.get('spread')))
        print(case['number'], case['code_name'], res['status'], res['match'], h.get('score'), h.get('spread'), flush=True)
    return summary


if __name__ == '__main__':
    main()
