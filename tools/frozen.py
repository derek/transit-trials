"""Frozen-threshold registry check.

In plain words: once a set of cutoffs has been used for a run, it must never change, or old
results can no longer be reproduced or trusted. calibration/REGISTRY.csv lists every cutoff
file with its SHA-256 fingerprint. This check fails if a registered file was edited, if a
calibration file is missing from the registry, or if the registry itself lost or changed a
row (it is append-only: new versions are added, old rows stay). The project's DIPLO rule file and configs in
rules/ (since DIPLO 0.2) are frozen the same way.

    python3 tools/frozen.py            # check
    python3 tools/frozen.py --add calibration/periodic_gates_v3.yaml "why this version exists"
"""
import csv, datetime, glob, hashlib, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, 'calibration', 'REGISTRY.csv')
FIELDS = ['file', 'sha256', 'registered_utc', 'note']


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def rows(text=None):
    if text is None:
        with open(REG, newline='') as fh:
            text = fh.read()
    return list(csv.DictReader(text.splitlines()))


def problems(base_ref='origin/main'):
    out = []
    reg = rows()
    seen = {}
    for r in reg:
        if r['file'] in seen:
            out.append(f"{r['file']} is registered twice")
        seen[r['file']] = r
        p = os.path.join(ROOT, r['file'])
        if not os.path.exists(p):
            out.append(f"{r['file']} is registered but missing")
        elif sha256(p) != r['sha256']:
            out.append(f"{r['file']} CHANGED after it was frozen. Restore it and add a new version instead")
    for p in sorted(glob.glob(os.path.join(ROOT, 'calibration', '*.yaml')) + glob.glob(os.path.join(ROOT, 'rules', '*.yaml'))):
        rel = os.path.relpath(p, ROOT)
        if rel not in seen:
            out.append(f"{rel} is not registered (run tools/frozen.py --add {rel} 'note')")
    # append-only: the registry on the base branch must be an unchanged prefix of this one
    try:
        old = subprocess.run(['git', '-C', ROOT, 'show', f'{base_ref}:calibration/REGISTRY.csv'],
                             capture_output=True, text=True, check=True).stdout
        old_rows = rows(old)
        if reg[:len(old_rows)] != old_rows:
            out.append(f'REGISTRY.csv rows were edited or removed compared with {base_ref} (append-only)')
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass                                   # no base yet (first registration) or no git
    return out


def add(path, note):
    rel = os.path.relpath(os.path.abspath(path), ROOT)
    if any(r['file'] == rel for r in rows()):
        sys.exit(f'{rel} is already registered; frozen files are never re-registered')
    with open(REG, 'a', newline='') as fh:
        csv.DictWriter(fh, FIELDS).writerow(dict(file=rel, sha256=sha256(path),
            registered_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), note=note))
    print('registered', rel)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--add':
        add(sys.argv[2], ' '.join(sys.argv[3:]))
    else:
        bad = problems()
        print('\n'.join(bad) if bad else 'calibration registry OK')
        sys.exit(1 if bad else 0)
