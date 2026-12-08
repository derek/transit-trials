#!/usr/bin/env python3
"""Reserve a search number (TTS-NNNN) so two parallel runs never pick the same one.

In plain words: runs and threads used to take "the next free number" from main, so two at once both took it
(TTS-0227, 0240 and 0242 each collided on 6-7 Dec 2026) and one had to renumber. Now you reserve first. A reservation
is a tiny branch named `claude/reserve-TTS-NNNN` pushed to GitHub. A push to a branch name that already exists with
other history is refused, so exactly one run gets each number, with no waiting and no pull request.

    python3 tools/tts_reserve.py reserve --session S   # picks the next free number, reserves it, prints it
    python3 tools/tts_reserve.py next                   # shows the next free number without reserving
    python3 tools/tts_reserve.py check [--base origin/main]
        # CI: fails if this branch adds a searches/TTS-NNNN folder that main already has or that another open
        # pull request adds, or if site/content/runs.yaml gives one number twice. Unreachable GitHub = note, not failure.

A reserved number that is never used stays a gap; that is fine. Taken numbers are never reused.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'derek/transit-trials'
PREFIX = 'claude/reserve-'
TTS = re.compile(r'TTS-(\d{4})')
FOLDER = re.compile(r'^searches/(TTS-\d{4})/')
README = re.compile(r'^searches/(TTS-\d{4})/README\.md$')


def _run(*args, cwd=ROOT, check=False):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=check)


def reserved_numbers(remote='origin', root=ROOT):
    """Numbers held by reservation branches on the remote ([] and a note if it can't be read)."""
    r = _run('git', 'ls-remote', '--heads', remote, PREFIX + 'TTS-*', cwd=root)
    if r.returncode != 0:
        print('note: reservation branches could not be read', file=sys.stderr)
        return []
    return [int(m.group(1)) for m in TTS.finditer(r.stdout)]


def used_numbers(root=ROOT, ref=None):
    """Numbers already in searches/ and in runs.yaml (from a git ref such as origin/main, or the working tree)."""
    nums = set()
    if ref:
        files = _run('git', 'ls-tree', '-r', '--name-only', ref, 'searches/', cwd=root).stdout.split('\n')
        runs = _run('git', 'show', f'{ref}:site/content/runs.yaml', cwd=root).stdout
    else:
        files = []
        sd = os.path.join(root, 'searches')
        if os.path.isdir(sd):
            files = [f'searches/{n}/x' for n in os.listdir(sd)]
        p = os.path.join(root, 'site', 'content', 'runs.yaml')
        runs = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    for f in files:
        m = FOLDER.match(f)
        if m:
            nums.add(int(m.group(1)[4:]))
    for r in yaml.safe_load(runs or '[]') or []:
        m = TTS.fullmatch(str(r.get('number', '')))
        if m:
            nums.add(int(m.group(1)))
    return nums


def next_free(root=ROOT, ref=None, reserved=()):
    return max(set(used_numbers(root, ref)) | set(reserved) | {0}) + 1


def reserve(session, root=ROOT, remote='origin'):
    _run('git', 'fetch', '-q', remote, 'main', cwd=root)
    tmp = tempfile.mkdtemp(prefix='reserve-')
    _run('git', 'worktree', 'add', '-q', '--detach', tmp, f'{remote}/main', cwd=root, check=True)
    try:
        stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        for _ in range(30):
            _run('git', 'reset', '-q', '--hard', f'{remote}/main', cwd=tmp)
            n = next_free(root, f'{remote}/main', reserved_numbers(remote, root))
            name = f'TTS-{n:04d}'
            _run('git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q',
                 '--allow-empty', '-m', f'chore: reserve {name} for {session} ({stamp})', cwd=tmp, check=True)
            r = _run('git', 'push', '-q', remote, f'HEAD:refs/heads/{PREFIX}{name}', cwd=tmp)
            if r.returncode == 0:
                return name
            if 'rejected' not in r.stderr and 'already exists' not in r.stderr:
                raise SystemExit(f'push failed (not a collision): {r.stderr.strip()[:300]}')
            # someone else holds it: look again (their branch is now visible) and take the next one
    finally:
        _run('git', 'worktree', 'remove', '--force', tmp, cwd=root)
    raise SystemExit('could not reserve a number after 30 tries')


def folders_added(files):
    """Search folders a change creates: the ones whose README.md it adds (every search folder has one). A report or
    run file added to a folder that already exists (a graded blind set's runs/, say) is not a new search number."""
    return sorted({m.group(1) for f in files for m in [README.match(f)] if m})


def other_open_prs(my_branch=None):
    """{PR number: set of TTS folders it touches} for open pull requests (empty if GitHub can't be read)."""
    r = _run('gh', 'api', f'repos/{REPO}/pulls?state=open&per_page=100')
    if r.returncode != 0:
        print('note: open pull requests could not be read; collisions with them not checked', file=sys.stderr)
        return {}
    out = {}
    for pr in json.loads(r.stdout):
        if my_branch and pr['head']['ref'] == my_branch:
            continue
        f = _run('gh', 'api', f'repos/{REPO}/pulls/{pr["number"]}/files?per_page=100')
        if f.returncode == 0:
            out[pr['number']] = set(folders_added(x['filename'] for x in json.loads(f.stdout)
                                                  if x.get('status') == 'added'))
    return out


def check(base='origin/main', root=ROOT, prs=None):
    """-> list of problems for this branch compared with base (and other open PRs)."""
    probs = []
    changed = _run('git', 'diff', '--name-status', f'{base}...HEAD', cwd=root).stdout.split('\n')
    added = [l.split('\t', 1)[1] for l in changed if l.startswith('A\t')]
    mine = set(folders_added(added))
    on_main = {f'TTS-{n:04d}' for n in used_numbers(root, base)}
    for f in sorted(mine & on_main):
        probs.append(f'{f} already exists on {base}: reserve a new number with tools/tts_reserve.py and rename')
    prs = other_open_prs(os.environ.get('GITHUB_HEAD_REF')) if prs is None else prs
    for num, folders in sorted(prs.items()):
        for f in sorted(mine & folders):
            probs.append(f'{f} is also added by open PR #{num}: the lower PR number keeps it, the other renumbers')
    nums = [str(r.get('number', '')) for r in
            yaml.safe_load(open(os.path.join(root, 'site', 'content', 'runs.yaml'), encoding='utf-8')) or []]
    for n in sorted({n for n in nums if n.startswith('TTS-') and nums.count(n) > 1}):
        probs.append(f'site/content/runs.yaml has {n} more than once')
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('reserve')
    p.add_argument('--session', default='unknown')
    sub.add_parser('next')
    p = sub.add_parser('check')
    p.add_argument('--base', default='origin/main')
    a = ap.parse_args(argv)
    if a.cmd == 'reserve':
        print(reserve(a.session))
    elif a.cmd == 'next':
        _run('git', 'fetch', '-q', 'origin', 'main')
        print(f'TTS-{next_free(ROOT, "origin/main", reserved_numbers()):04d}')
    else:
        probs = check(a.base)
        for pr in probs:
            print('PROBLEM:', pr)
        print('search numbers: ' + (f'{len(probs)} problem(s)' if probs else 'ok'))
        return 1 if probs else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
