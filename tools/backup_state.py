#!/usr/bin/env python3
"""Copy the project's live working files into the repo (ops/), so the project can be rebuilt without them.

In plain words: a few files that searches use every day live in the shared project folder, not in
this repo: the hourly search ledger, the Gaia DR4 search plan and scripts, and the verdicts table
(every test on every star). If that folder were lost, so would they. This script copies them into
`ops/` here, where git keeps them. It is run once a night by a scheduled task (docs/SCHEDULE.md), and
the copy arrives on main through an ordinary pull request.

    python3 tools/backup_state.py              # copy what changed, print a summary
    python3 tools/backup_state.py --check      # only say what would change

Rules it keeps (AGENTS.md):
- it copies only the files named in SOURCES below, never a whole folder tree it does not know;
- it never copies a path with a part named in NEVER (the blind test's sealed answer key, private
  paper drafts): those must stay out of a public repo;
- it never copies a file over 5 MB, and refuses a text file that holds an e-mail address;
- it never deletes a copy: a file that disappears from the project folder stays here, listed
  under "gone from the source" so someone can look.

Before copying, old "Done" lines of the ledger are moved to LEDGER_DONE_ARCHIVE.md beside it (tools/ledger_archive.py;
--no-archive skips that), so the live ledger hourly runs read stays short. Since 6 Dec 2026 the ledger is retired (the
queue, hunches and findings are files in hunts/), so that step leaves it alone; instead the backup writes
ops/hourly/QUEUE.md, a one-page overview of hunts/ (tools/hunt_queue.py overview) that Astrobot's What's-next page reads.

The project-folder copy stays the one that is edited (several runs write it at once); the repo copy
is the dated backup. Recovery steps: docs/RECOVERY.md.
"""
import argparse
import fnmatch
import gzip
import hashlib
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = os.environ.get('TT_PROJECT_FILES', '/mnt/project-files')
DEST = os.path.join(ROOT, 'ops')
MAX_BYTES = 5 * 1024 * 1024

# (source folder in the project folder, file patterns, destination folder under ops/, recurse?)
SOURCES = [
    ('hourly-searches', ['LEDGER.md', 'LEDGER_DONE_ARCHIVE.md'], 'hourly', False),
    ('discovery-gaia-dr4', ['PLAN.md', 'PROCESS_NOTES.md', 'companion_predictions.md'], 'gaia-dr4', False),
    ('discovery-gaia-dr4/scripts', ['*.py'], 'gaia-dr4/scripts', False),
    # the project's own derived tables; public catalogue downloads (NSS orbits 21 MB, TOI list) are re-fetched instead
    ('discovery-gaia-dr4/data', ['companion_targets_*.csv', 'dr3_cands_truth.csv', 'dr3_nss_lowmass.csv',
                                 'dr3_wobble_masses.csv', 'dr3_vari_planetary_transit.csv', 'inject_v*.csv'],
     'gaia-dr4/data', False),
    ('shared-data/verdicts', ['README.md', 'tests.csv'], 'verdicts', False),
    ('shared-data/verdicts/runs', ['*.csv.gz', '*.csv'], 'verdicts/runs', True),
    ('shared-data/verdicts/supersede', ['*.csv'], 'verdicts/supersede', True),
    ('shared-data/verdicts/backfill', ['*.py'], 'verdicts/backfill', False),
]

# Never copied, wherever they appear in a path.
NEVER = ('sealed', 'papers-private', '__pycache__', 'RUNNING', '.git')

EMAIL = re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
EMAIL_OK = (b'noreply@anthropic.com',)


class BackupRefused(Exception):
    pass


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _text_of(path):
    """The bytes to scan for an e-mail address (decompressed for .gz), or None for other binary files."""
    if path.endswith('.gz'):
        with gzip.open(path, 'rb') as fh:
            return fh.read()
    if path.endswith(('.md', '.csv', '.py', '.txt', '.json', '.yaml', '.yml')):
        with open(path, 'rb') as fh:
            return fh.read()
    return None


def check_file(path):
    """Raise BackupRefused if this file may not go into the public repo."""
    parts = path.replace('\\', '/').split('/')
    if any(p in NEVER for p in parts):
        raise BackupRefused(f'{path}: a path part is on the never-copy list {NEVER}')
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise BackupRefused(f'{path}: {size / 1e6:.1f} MB is over the 5 MB limit for repo files')
    text = _text_of(path)
    if text is not None:
        for m in EMAIL.finditer(text):
            if m.group(0) not in EMAIL_OK:
                raise BackupRefused(f'{path}: holds an e-mail address ({m.group(0)[:3].decode(errors="replace")}...)')


def plan(project=PROJECT, dest=DEST):
    """List (source, destination, action) for every file in SOURCES; action is new, changed or same."""
    out = []
    for src_dir, patterns, dst_dir, recurse in SOURCES:
        top = os.path.join(project, src_dir)
        if not os.path.isdir(top):
            out.append((top, None, 'missing'))
            continue
        for d, dirs, names in os.walk(top):
            dirs[:] = sorted(x for x in dirs if x not in NEVER) if recurse else []
            for n in sorted(names):
                if not any(fnmatch.fnmatch(n, p) for p in patterns):
                    continue
                src = os.path.join(d, n)
                dst = os.path.join(dest, dst_dir, os.path.relpath(src, top))
                if not os.path.exists(dst):
                    act = 'new'
                elif _sha(dst) != _sha(src):
                    act = 'changed'
                else:
                    act = 'same'
                out.append((src, dst, act))
    return out


def gone(project=PROJECT, dest=DEST):
    """Copies here whose source file no longer exists (kept, never deleted)."""
    out = []
    for src_dir, patterns, dst_dir, recurse in SOURCES:
        top = os.path.join(dest, dst_dir)
        if not os.path.isdir(top):
            continue
        for d, dirs, names in os.walk(top):
            if not recurse:
                dirs[:] = []
            for n in names:
                if any(fnmatch.fnmatch(n, p) for p in patterns):
                    rel = os.path.relpath(os.path.join(d, n), top)
                    if not os.path.exists(os.path.join(project, src_dir, rel)):
                        out.append(os.path.join(d, n))
    return out


def run(project=PROJECT, dest=DEST, check=False):
    """Copy new and changed files. Returns a dict of lists: new, changed, same, refused, missing, gone."""
    res = {k: [] for k in ('new', 'changed', 'same', 'refused', 'missing', 'gone')}
    for src, dst, act in plan(project, dest):
        if act == 'missing':
            res['missing'].append(src)
            continue
        if act == 'same':
            res['same'].append(dst)
            continue
        try:
            check_file(src)
        except BackupRefused as e:
            res['refused'].append(str(e))
            continue
        res[act].append(dst)
        if not check:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
    res['gone'] = gone(project, dest)
    return res


def write_overview(dest=DEST, check=False):
    """ops/hourly/QUEUE.md from hunts/ (no project-folder source: it is built from the repo itself)."""
    if not os.path.isdir(os.path.join(ROOT, 'hunts', 'queue')):
        return 'no hunts/ folder'
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import hunt_queue
    text = hunt_queue.overview()
    p = os.path.join(dest, 'hourly', 'QUEUE.md')
    if os.path.exists(p) and open(p, encoding='utf-8').read() == text:
        return 'unchanged'
    if not check:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(text)
    return 'would write' if check else 'written'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--check', action='store_true', help='only report what would change')
    ap.add_argument('--project', default=PROJECT)
    ap.add_argument('--dest', default=DEST)
    ap.add_argument('--no-archive', action='store_true', help='do not move old ledger "Done" lines first')
    a = ap.parse_args(argv)
    ledger = os.path.join(a.project, 'hourly-searches', 'LEDGER.md')
    if not a.no_archive and os.path.exists(ledger):
        # keep the live ledger short before backing it up (tools/ledger_archive.py; ops/hourly/RUNBOOK.md section 1)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ledger_archive
        print('ledger archive:', ledger_archive.run(ledger, check=a.check))
    res = run(a.project, a.dest, check=a.check)
    print('queue overview:', write_overview(a.dest, check=a.check))
    verb = 'would copy' if a.check else 'copied'
    print(f"{verb}: {len(res['new'])} new, {len(res['changed'])} changed; {len(res['same'])} unchanged")
    for k in ('new', 'changed'):
        for p in res[k][:50]:
            print(f'  {k}: {os.path.relpath(p, ROOT)}')
    for k, label in (('refused', 'refused'), ('missing', 'source folder missing'), ('gone', 'gone from the source (copy kept)')):
        for p in res[k]:
            print(f'  {label}: {p}')
    return 1 if res['refused'] or res['missing'] else 0


if __name__ == '__main__':
    sys.exit(main())
