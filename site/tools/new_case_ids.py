#!/usr/bin/env python3
"""Give every new case its case number, code name, first verdict-history entry and first case version.

    python3 site/tools/new_case_ids.py --next-case     # print the next free case number (TTC-0025)
    python3 site/tools/new_case_ids.py --next-search   # print the next free search number (TTS-0055)
    python3 site/tools/new_case_ids.py                 # fill in what is missing, in every case.yaml
    python3 site/tools/new_case_ids.py --check         # only report; exit 1 if anything is missing

Case numbers run TTC-0001, TTC-0002, ... (Transit Trials Case) and search numbers TTS-0001, ...
(Transit Trials Search), in the order they were added; they are never reused or changed. The folder is
named after the number: a new case goes in cases/<next case number>/, a new search in
searches/<next search number>/ with the same `number:` on its run in site/content/runs.yaml.
A case.yaml without a number gets the name of its folder when that is a free TTC number, else the next one
(and the folder then has to be renamed to match; the site build checks).
A case without a code name gets the first unused word from the list for its kind below: a plain,
descriptive word, never one that sounds like a confirmed planet. It is a starting point: replace it with
a better one-word description of the find (a sub-Neptune round a red dwarf: Ember) before the PR, if you can.
A case without versions gets case version 1.0, scored with the latest released method version
(docs/VERSIONING.md).
Lines are appended to the end of case.yaml, so the rest of the file keeps its layout.
"""
import glob
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools'))
import case_ids  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE_ROOT = ROOT          # where this script's code lives (tests point ROOT at a copy of the cases)

WORDS = {
    'planet-candidate': ['Pinprick', 'Shade', 'Flicker', 'Notch', 'Speck', 'Eclipse', 'Ripple', 'Shimmer', 'Glint',
                         'Hush', 'Dimmer', 'Wink', 'Murmur', 'Sliver', 'Veil', 'Haze', 'Ash', 'Cinder', 'Frost', 'Drift'],
    'single-transit': ['Lone', 'Once', 'Single', 'Visitor', 'Passer', 'Wanderer', 'Rarity', 'Oneoff', 'Fleeting', 'Glimpse'],
    'impostor': ['Lookalike', 'Mimic', 'Imposter', 'Ruse', 'Feint', 'Bluff', 'Masker', 'Trick', 'Dodge', 'Sham'],
    'eclipsing-binary': ['Twins', 'Couple', 'Pairing', 'Tandem', 'Waltz', 'Mirror', 'Partner', 'Doublet', 'Echo', 'Tango'],
    'triple-star': ['Tug', 'Tether', 'Orbiter', 'Pull', 'Leash', 'Trio', 'Threesome', 'Triad', 'Third', 'Tow'],
}


def load(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def current_pipeline():
    """The method version a new case is scored with: the latest release, or the first one if none exists yet
    (tools/release.py, docs/VERSIONING.md). A case scored in a pull request that changes the method names the
    next version by hand instead (python3 tools/release.py plan)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('tools_release', os.path.join(CODE_ROOT, 'tools', 'release.py'))
    rel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rel)
    rel.ROOT = ROOT
    return rel.latest() or rel.next_version({}, rel.changelog_versions(os.path.join(ROOT, 'CHANGELOG.md')))


def main(check=False):
    files = sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml')))
    cases = {f: load(f) for f in files}
    nums = [int(c['number'][4:]) for c in cases.values() if re.fullmatch(r'TTC-\d{4}', str(c.get('number', '')))]
    used = {str(c.get('code_name', '')).lower() for c in cases.values()}
    nxt = int(case_ids.next_case(ROOT)[4:])
    todo = [f for f, c in cases.items() if not c.get('number') or not c.get('code_name') or not c.get('history')
            or not c.get('versions')]
    todo.sort(key=lambda f: (str(cases[f].get('found', {}).get('date', '')), f))
    for f in todo:
        c, add = cases[f], []
        if not c.get('number'):
            here = os.path.basename(os.path.dirname(f))
            if re.fullmatch(r'TTC-\d{4}', here) and int(here[4:]) not in nums:
                add.append(f'number: {here}')
            else:
                add.append(f'number: TTC-{nxt:04d}')
                print(f'{os.path.relpath(os.path.dirname(f), ROOT)}: rename the folder to cases/TTC-{nxt:04d}/ (git mv)')
                nxt += 1
        if not c.get('code_name'):
            word = next((w for w in WORDS.get(c.get('kind'), []) if w.lower() not in used), None)
            if word is None:
                sys.exit(f'{f}: no unused code name left for kind {c.get("kind")}; add one by hand')
            used.add(word.lower())
            add.append(f'code_name: {word}   # suggested automatically; replace with a better one-word description')
        if not c.get('history'):
            date = (c.get('found') or {}).get('date', '')
            add += ['history:   # verdict history, oldest first; the last entry is the current verdict',
                    f'  - {{date: {date}, verdict: {c.get("verdict")}, why: "First result of the tests."}}']
        if not c.get('versions'):
            hist = c.get('history') or [{'date': (c.get('found') or {}).get('date', '')}]
            date = max([str(h.get('date', '')) for h in hist] + [str(c.get('scores_updated') or '')])
            add += ['versions:   # case versions, oldest first (docs/VERSIONING.md); the last entry is the current version',
                    f'  - {{version: "1.0", date: {date}, verdict: {c.get("verdict")}, pipeline: {current_pipeline()}, '
                    'why: "First version of the case."}']
        rel = os.path.relpath(f, ROOT)
        print(f'{rel}: ' + '; '.join(a.split('   #')[0] for a in add if not a.startswith('  ')))
        if not check:
            with open(f, encoding='utf-8') as fh:
                text = fh.read().rstrip('\n')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(text + '\n' + '\n'.join(add) + '\n')
    if not todo:
        print('Every case has a number, a code name, a verdict history and a case version.')
    for f, c in cases.items():     # the literature look-up is required too (Derek, 28 Nov 2026; the build checks)
        d = os.path.dirname(f)
        if not os.path.exists(os.path.join(d, 'literature', 'literature_lookup.json')):
            rel = os.path.relpath(d, ROOT)
            print(f'{rel}: run the literature look-up: python3 tools/literature.py {(str(c.get("id") or "TIC ?").split() or ["?"])[-1]} '
                  f'--case {rel} --out {rel}/literature, read its hits, then fill in literature: in case.yaml')
    return 1 if (check and todo) else 0


if __name__ == '__main__':
    if '--next-case' in sys.argv:
        print(case_ids.next_case(ROOT))
    elif '--next-search' in sys.argv:
        print('note: this does not reserve the number; use python3 tools/tts_reserve.py reserve --session <id>', file=sys.stderr)
        print(case_ids.next_search(ROOT))
    else:
        sys.exit(main(check='--check' in sys.argv))
