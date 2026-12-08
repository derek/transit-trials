"""Per-run provenance: write down exactly what produced a result.

In plain words: next to every run's output goes a small provenance.json that says which code
(git commit, and whether it had uncommitted edits), which input files (SHA-256), which cutoff
files (SHA-256 and version), which Python packages, the command line and the time. With it,
anyone can tell whether two results came from the same code and data.

    import provenance
    provenance.write('out/run4', inputs=['targets.csv'], calibration=['calibration/periodic_gates_v2.yaml'],
                     model='claude-sonnet-5-5', extra={'sample': 'planets-run4-gdwarfs', 'unmeasured': n_outages})

`model` is the AI model that ran or wrote the step (see docs/MODELS.md); use 'human' for none.
"""
import datetime, hashlib, json, os, platform, subprocess, sys
from importlib import metadata

PACKAGES = ['diplo', 'numpy', 'scipy', 'pandas', 'astropy', 'astroquery', 'numba', 'wotan',
            'batman-package', 'emcee', 'triceratops', 'leo-vetter', 'pyyaml']


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _git(*args):
    try:
        return subprocess.run(['git', *args], capture_output=True, text=True, check=True,
                              cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def record(inputs=(), calibration=(), extra=None, model=None):
    pk = {}
    for p in PACKAGES:
        try:
            pk[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pass
    rel = None
    try:  # tools/hunt_diplo.py install saves which DIPLO release this environment runs, and its git commit
        with open(os.path.join(sys.prefix, 'diplo-release.json')) as fh:
            rel = json.load(fh)
    except (OSError, ValueError):
        pass
    return {
        'diplo_release': rel,
        'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'git_sha': _git('rev-parse', 'HEAD'),
        'git_dirty': bool(_git('status', '--porcelain')),
        'command': sys.argv,
        'model': model,
        'python': platform.python_version(),
        'packages': pk,
        'inputs': {p: _sha(p) for p in inputs},
        'calibration': {p: _sha(p) for p in calibration},
        **(extra or {}),
    }


def write(out_dir, inputs=(), calibration=(), extra=None, model=None):
    os.makedirs(out_dir, exist_ok=True)
    rec = record(inputs, calibration, extra, model)
    path = os.path.join(out_dir, 'provenance.json')
    with open(path, 'w') as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    return path
