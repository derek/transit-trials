#!/usr/bin/env python3
"""Automatic releases: tag the next method version when the method changes (docs/VERSIONING.md).

    python3 tools/release.py plan            # print what a release now would be: version and notes (no changes)
    python3 tools/release.py plan --json     # the same as JSON: {"release": bool, "version", "previous", "notes"}
    python3 tools/release.py latest          # print the latest released version (v1.0), or nothing

Run by .github/workflows/release.yml after every merge to main. A release is made when a file that can
change how a signal is found, measured or judged (METHOD_PATHS, the "testing-flow" files of AGENTS.md)
changed since the last release, or when there is no release yet (the first one is v1.0). Results-only
merges (cases, searches, reports, website, docs) make no release: they are covered by the latest one.

The next version is the last one with its minor number raised (v1.0 -> v1.1). For a major step (v2.0),
add a heading `## v2.0` at the top of CHANGELOG.md in the pull request; the release then uses it.
The notes are the CHANGELOG.md section for that version, if there is one, followed by the list of merged
pull requests since the last release, method changes first.

Releases are made on GitHub only. Zenodo archives them only if the repository is switched on in Zenodo's
GitHub settings, which it is not (Derek, 28 Nov 2026); switching it on makes every later release a
permanent public record with a DOI, so that needs Derek.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANGELOG = os.path.join(ROOT, 'CHANGELOG.md')

# Files that can change a verdict or a score. Keep in step with the "Testing-flow PR" list in AGENTS.md.
# Since the switch to DIPLO (docs/SWITCH_TO_DIPLO.md) the toolkit is the pinned DIPLO version in requirements.lock;
# the old in-repo paths stay listed so releases before the switch are still read correctly.
METHOD_PATHS = ('requirements.lock', 'tools/transit/', 'tools/gates.py', 'tools/vetting_gates.py',
                'tools/cometgates.py', 'tools/lccache.py', 'calibration/')
FIRST = 'v1.0'
VERSION = re.compile(r'^v(\d+)\.(\d+)$')


def is_method_change(path):
    return path.startswith(METHOD_PATHS)


def vkey(v):
    m = VERSION.match(v)
    if not m:
        raise ValueError(f'not a version: {v!r} (expected vMAJOR.MINOR)')
    return int(m.group(1)), int(m.group(2))


def changelog_versions(path=CHANGELOG):
    """Versions named in CHANGELOG.md headings (`## v1.1`, optionally followed by text), top first, with their notes."""
    out, cur = {}, None
    if not os.path.exists(path):
        return out
    for line in open(path, encoding='utf-8'):
        if line.startswith('## '):
            m = re.match(r'## (v\d+\.\d+)\b', line)
            if not m:
                raise ValueError(f'CHANGELOG.md: heading "{line.strip()}" must start with a version, such as "## v1.1"')
            cur = m.group(1)
            if cur in out:
                raise ValueError(f'CHANGELOG.md: {cur} is listed twice')
            out[cur] = []
        elif cur:
            out[cur].append(line.rstrip('\n'))
    return {v: '\n'.join(lines).strip() for v, lines in out.items()}


def next_version(released, changelog=()):
    """The version the next release gets. `released`: existing release tags; `changelog`: CHANGELOG.md versions."""
    if not released:
        tops = sorted(changelog, key=vkey, reverse=True)
        return tops[0] if tops and vkey(tops[0]) >= vkey(FIRST) else FIRST
    last = max(released, key=vkey)
    bumped = f'v{vkey(last)[0]}.{vkey(last)[1] + 1}'
    ahead = [v for v in changelog if vkey(v) > vkey(last)]
    return max(ahead + [bumped], key=vkey)


def _git(*args):
    try:
        return subprocess.run(['git', *args], capture_output=True, text=True, check=True, cwd=ROOT).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def released_versions():
    """Release tags in this clone: {'v1.0': '2026-11-28', ...}. Empty if git or the tags are not there."""
    out = _git('tag', '-l', 'v*', '--format=%(refname:short) %(creatordate:short)')
    tags = {}
    for line in (out or '').splitlines():
        name, _, date = line.partition(' ')
        if VERSION.match(name):
            tags[name] = date
    return tags


def latest():
    tags = released_versions()
    return max(tags, key=vkey) if tags else None


def merges_since(ref):
    """Merged pull requests on main since `ref` (None: all), oldest first: [{'pr', 'title', 'method'}]."""
    rng = f'{ref}..HEAD' if ref else 'HEAD'
    out = _git('log', '--first-parent', '--merges', '--reverse', '--format=%H%x00%s%x00%b%x1e', rng) or ''
    prs = []
    for rec in out.split('\x1e'):
        rec = rec.strip()
        if not rec:
            continue
        sha, subj, body = (rec.split('\x00') + ['', ''])[:3]
        m = re.match(r'Merge pull request #(\d+)', subj)
        if not m:               # a branch merged into itself, not a pull request
            continue
        title = (body.strip().splitlines() or [subj])[0]
        files = (_git('diff', '--name-only', f'{sha}^1', sha) or '').splitlines()
        prs.append({'pr': int(m.group(1)), 'title': title,
                    'method': any(is_method_change(f) for f in files)})
    return prs


def changed_since(ref):
    return (_git('diff', '--name-only', ref, 'HEAD') or '').splitlines() if ref else None


def notes_for(version, previous, prs, changelog):
    lines = []
    if changelog.get(version):
        lines += [changelog[version], '']
    if previous is None:        # the first release: everything so far, too long to list (see the git history)
        prs = []
    method = [p for p in prs if p['method']]
    other = [p for p in prs if not p['method']]
    since = f'since {previous}' if previous else 'in this first release'
    if method:
        lines += [f'### Changes to the method {since}', *[f'- {p["title"]} (#{p["pr"]})' for p in method], '']
    if other:
        lines += [f'### Cases, searches, website and docs {since}', *[f'- {p["title"]} (#{p["pr"]})' for p in other], '']
    lines += ['Every find is a candidate, not a confirmed planet. How versions work: docs/VERSIONING.md.']
    return '\n'.join(lines).strip() + '\n'


def plan():
    tags = released_versions()
    prev = max(tags, key=vkey) if tags else None
    cl = changelog_versions()
    version = next_version(tags, cl)
    if prev is None:
        release, why = True, 'no release yet'
    else:
        changed = [f for f in changed_since(prev) if is_method_change(f)]
        major = [v for v in cl if vkey(v) > vkey(prev)]
        release = bool(changed or major)
        why = (f'{len(changed)} method file(s) changed since {prev}' if changed
               else f'CHANGELOG.md names {max(major, key=vkey)}' if major else f'no method change since {prev}')
    prs = merges_since(prev)
    return {'release': release, 'why': why, 'version': version, 'previous': prev,
            'notes': notes_for(version, prev, prs, cl)}


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    if cmd == 'latest':
        print(latest() or '')
    elif cmd == 'plan':
        p = plan()
        if '--json' in sys.argv:
            print(json.dumps(p))
        else:
            print(f'release: {p["release"]} ({p["why"]})\nversion: {p["version"]} (previous: {p["previous"]})\n\n{p["notes"]}')
    else:
        sys.exit(__doc__)
