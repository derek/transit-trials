#!/usr/bin/env python3
"""Give every new case its case number, code name and first verdict-history entry.

    python3 site/tools/new_case_ids.py            # fill in what is missing, in every case.yaml
    python3 site/tools/new_case_ids.py --check    # only report; exit 1 if anything is missing

Case numbers run TT-0001, TT-0002, ... in the order cases were added, and are never reused or changed.
A case without a code name gets the first unused word from the list for its kind below: a plain,
descriptive word, never one that sounds like a confirmed planet. It is a starting point: replace it with
a better one-word description of the find (a sub-Neptune round a red dwarf: Ember) before the PR, if you can.
Lines are appended to the end of case.yaml, so the rest of the file keeps its layout.
"""
import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def main(check=False):
    files = sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml')))
    cases = {f: load(f) for f in files}
    nums = [int(c['number'][3:]) for c in cases.values() if re.fullmatch(r'TT-\d{4}', str(c.get('number', '')))]
    used = {str(c.get('code_name', '')).lower() for c in cases.values()}
    nxt = max(nums, default=0) + 1
    todo = [f for f, c in cases.items() if not c.get('number') or not c.get('code_name') or not c.get('history')]
    todo.sort(key=lambda f: (str(cases[f].get('found', {}).get('date', '')), f))
    for f in todo:
        c, add = cases[f], []
        if not c.get('number'):
            add.append(f'number: TT-{nxt:04d}')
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
        rel = os.path.relpath(f, ROOT)
        print(f'{rel}: ' + '; '.join(a.split('   #')[0] for a in add if not a.startswith('  ')))
        if not check:
            with open(f, encoding='utf-8') as fh:
                text = fh.read().rstrip('\n')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(text + '\n' + '\n'.join(add) + '\n')
    if not todo:
        print('Every case has a number, a code name and a verdict history.')
    return 1 if (check and todo) else 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
