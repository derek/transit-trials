"""Case and search numbers: TTC-NNNN (Transit Trials Case) and TTS-NNNN (Transit Trials Search).

Every case lives in cases/TTC-NNNN/ and every search in searches/TTS-NNNN/ (folder name = number,
renamed from cases/TIC<id>/ and searches/<name>-<date>/ on 28 Nov 2026; old -> new in
docs/renamed_folders.csv). Numbers run in the order things were added and are never reused.

    import case_ids
    case_ids.case_dir(38699429)        # '/.../cases/TTC-0007' (the folder of the case on that star)
    case_ids.next_case()               # 'TTC-0025'
    case_ids.next_search()             # 'TTS-0055'
"""
import csv
import glob
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASE_RE, SEARCH_RE = re.compile(r'TTC-(\d{4})'), re.compile(r'TTS-(\d{4})')


def _tic(x):
    return int(re.sub(r'\D', '', str(x)))


def cases(root=None):
    """{tic: folder name} for every cases/*/case.yaml (case id "TIC 38699429" -> "TTC-0007")."""
    out = {}
    for p in glob.glob(os.path.join(root or ROOT, 'cases', '*', 'case.yaml')):
        with open(p, encoding='utf-8') as fh:
            c = yaml.safe_load(fh) or {}
        out[_tic(c.get('id', ''))] = os.path.basename(os.path.dirname(p))
    return out


def case_dir(tic, root=None):
    """Absolute folder of the case on this TIC star, or None if it has no case yet."""
    f = cases(root).get(_tic(tic))
    return os.path.join(root or ROOT, 'cases', f) if f else None


def _next(pattern, prefix, names):
    nums = [int(m.group(1)) for n in names for m in [pattern.fullmatch(str(n))] if m]
    return f'{prefix}-{max(nums, default=0) + 1:04d}'


def next_case(root=None):
    root = root or ROOT
    names = [os.path.basename(p.rstrip('/')) for p in glob.glob(os.path.join(root, 'cases', '*/'))]
    for p in glob.glob(os.path.join(root, 'cases', '*', 'case.yaml')):
        with open(p, encoding='utf-8') as fh:
            names.append((yaml.safe_load(fh) or {}).get('number', ''))
    return _next(CASE_RE, 'TTC', names)


def next_search(root=None):
    root = root or ROOT
    names = [os.path.basename(p.rstrip('/')) for p in glob.glob(os.path.join(root, 'searches', '*/'))]
    runs = os.path.join(root, 'site', 'content', 'runs.yaml')
    if os.path.exists(runs):
        with open(runs, encoding='utf-8') as fh:
            names += [r.get('number', '') for r in yaml.safe_load(fh) or []]
    return _next(SEARCH_RE, 'TTS', names)


def renamed(path, root=None):
    """Where an old path (cases/TIC38699429/..., searches/eb-search-2026-11-24/...) lives now.
    Paths that were never renamed come back unchanged."""
    p = str(path)
    with open(os.path.join(root or ROOT, 'docs', 'renamed_folders.csv'), encoding='utf-8') as fh:
        rows = sorted(csv.DictReader(fh), key=lambda r: -len(r['old']))
    for r in rows:
        if p == r['old'] or p.startswith(r['old'] + '/'):
            return r['new'] + p[len(r['old']):]
    return p
