"""Hunts run on the newest official DIPLO release, not the pinned one (Derek, 8 Dec 2026).

The pin in requirements.in / requirements.lock stays for CI, the tests and the scorecard, where the same code must give
the same answer every time. A hunt is a one-off search that records what made it, so it can use the newest release:

    python3 tools/hunt_diplo.py install    # after the lock install: move this environment to the newest official release
    python3 tools/hunt_diplo.py show       # what this environment runs, the pin, and the release commit

`install` picks the newest official release below 1.0 on PyPI (the same rule the pin-bump bot uses), installs
`diplo[leo]==X.Y.Z` over the locked one, and saves `diplo-release.json` in the environment (version, git commit of
the release tag, pinned version, source). tools/provenance.py copies that into every run's provenance.json, so a result
names the exact DIPLO that made it. If PyPI or the install fails, the environment keeps the pinned version and
`diplo-release.json` says `source: pin` with the reason: say so in the search README (never silently run on a guess).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diplo_pin_bump as pb  # noqa: E402

RECORD = os.path.join(sys.prefix, 'diplo-release.json')


def tag_sha(version):
    """Git commit of DIPLO's release tag (the dereferenced one if the tag is annotated), or None."""
    try:
        out = subprocess.run(['git', 'ls-remote', 'https://github.com/derek/diplo',
                              f'refs/tags/v{version}', f'refs/tags/v{version}^{{}}'],
                             capture_output=True, text=True, check=True, timeout=60).stdout.split('\n')
    except Exception:
        return None
    rows = {l.split('\t')[1]: l.split('\t')[0] for l in out if '\t' in l}
    return rows.get(f'refs/tags/v{version}^{{}}') or rows.get(f'refs/tags/v{version}')


def installed():
    from importlib import metadata
    return metadata.version('diplo')


def read_record():
    try:
        with open(RECORD) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def install():
    pin = pb.pinned(open(pb.REQ_IN).read())
    why = None
    target = pin
    try:
        newest = max((v for v in pb.pypi_releases() if pb.parse_version(v) and pb.parse_version(v)[0] < 1),
                     key=pb.parse_version)
        target = newest
    except Exception as e:
        why = f'PyPI did not answer ({e.__class__.__name__}); kept the pinned version'
    source = 'pin'
    if target != installed():
        r = subprocess.run(['uv', 'pip', 'install', '-q', f'diplo[leo]=={target}'], capture_output=True, text=True)
        if r.returncode:
            r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', f'diplo[leo]=={target}'],
                               capture_output=True, text=True)
        if r.returncode:
            why = f'installing {target} failed ({r.stderr.strip()[-200:]}); kept {installed()}'
            target = installed()
    if target == installed() and why is None:
        source = 'pypi-latest'
    rec = {'version': installed(), 'git_sha': tag_sha(installed()), 'pinned': pin,
           'source': source if installed() != pin or why is None else 'pin'}
    if why:
        rec['note'] = why
        rec['source'] = 'pin'
    subprocess.run(['diplo-setup'], check=False)  # new releases may need their data files
    with open(RECORD, 'w') as fh:
        json.dump(rec, fh, indent=1, sort_keys=True)
    print(json.dumps(rec, indent=1))


def show():
    rec = read_record() or {'version': installed(), 'git_sha': None, 'pinned': pb.pinned(open(pb.REQ_IN).read()),
                            'source': 'unrecorded (run: python3 tools/hunt_diplo.py install)'}
    print(json.dumps(rec, indent=1))


if __name__ == '__main__':
    {'install': install, 'show': show}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: sys.exit(__doc__))()
