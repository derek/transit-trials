#!/usr/bin/env python3
"""Keep the hourly ledger short: move old "Done" lines into LEDGER_DONE_ARCHIVE.md next to it.

In plain words: every hourly run reads /mnt/project-files/hourly-searches/LEDGER.md. By 6 Dec 2026 it was 278 KB, half of
it the "Done" list of every run since 26 Nov, and each run paid to read all of it. This keeps the newest KEEP entries of
"Done" in the ledger and appends the older ones, unchanged and in order, to LEDGER_DONE_ARCHIVE.md in the same folder.
Nothing is deleted. A run that needs the old history (the "never repeat a search" check) searches the archive and
the searches index (README.md in searches/) with grep instead of reading them whole (ops/hourly/RUNBOOK.md section 1).

Other runs write the ledger at any time, so this writes only if the file did not change while it worked, writes the
archive first, then swaps in the shorter ledger, then checks every moved entry is in the archive. The nightly backup
(tools/backup_state.py) runs it before copying, and copies the archive too.

    python3 tools/ledger_archive.py [--keep 30] [--check] [--ledger PATH]

Since 6 Dec 2026 the ledger is retired (one file per lead in hunts/, tools/hunt_queue.py). A ledger whose first lines say
"Hourly search ledger: RETIRED" is left untouched, so the nightly backup keeps a frozen copy and moves nothing.
"""
import argparse
import os
import sys
import time

PROJECT = os.environ.get('TT_PROJECT_FILES', '/mnt/project-files')
LEDGER = os.path.join(PROJECT, 'hourly-searches', 'LEDGER.md')
ARCHIVE_NAME = 'LEDGER_DONE_ARCHIVE.md'
DONE_HEAD = '## Done'
KEEP = 30
RETIRED = 'Hourly search ledger: RETIRED'   # 6 Dec 2026: the ledger moved to hunts/ in the repo and is frozen
HEADER = ('# Hourly search ledger: archived "Done" lines\n\n'
          'Older entries of the "Done" list in LEDGER.md, moved here unchanged by tools/ledger_archive.py '
          '(oldest first). Search it with grep; do not edit it.\n')


def split(text):
    """(before Done section incl. its heading and intro, list of entries, after). An entry is a '- ' line plus any
    following lines up to the next '- ' line, blank line or heading."""
    lines = text.splitlines(keepends=True)
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith(DONE_HEAD))
    except StopIteration:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
    body = lines[start + 1:end]
    first = next((i for i, l in enumerate(body) if l.startswith('- ')), len(body))
    head = lines[:start + 1] + body[:first]
    entries, cur = [], []
    for l in body[first:]:
        if l.startswith('- '):
            if cur:
                entries.append(cur)
            cur = [l]
        elif l.strip() == '':
            if cur:
                entries.append(cur)
                cur = []
        else:
            cur.append(l)
    if cur:
        entries.append(cur)
    return head, entries, lines[end:]


def plan(text, keep=KEEP):
    s = split(text)
    if s is None:
        return None, []
    head, entries, tail = s
    old, new = entries[:-keep] if keep else entries, entries[-keep:] if keep else []
    if not old:
        return text, []
    kept = ''.join(head) + ''.join(''.join(e) for e in new)
    if tail and not kept.endswith('\n\n'):
        kept += '\n'
    return kept + ''.join(tail), [''.join(e) for e in old]


def run(ledger=LEDGER, keep=KEEP, check=False):
    if not os.path.exists(ledger):
        return dict(moved=0, note='no ledger')
    m0 = os.stat(ledger).st_mtime_ns
    with open(ledger) as fh:
        text = fh.read()
    if RETIRED in text[:2000]:
        return dict(moved=0, note='ledger retired (hunts/ in the repo replaced it); left untouched')
    new_text, moved = plan(text, keep)
    if new_text is None:
        return dict(moved=0, note='no "Done" section; nothing moved')
    if not moved or check:
        return dict(moved=len(moved), before=len(text), after=len(new_text), check=check)
    archive = os.path.join(os.path.dirname(ledger), ARCHIVE_NAME)
    if os.stat(ledger).st_mtime_ns != m0:
        return dict(moved=0, note='ledger changed while working; try again later')
    exists = os.path.exists(archive)
    with open(archive, 'a') as fh:
        if not exists:
            fh.write(HEADER)
        fh.write('\n' + ''.join(m if m.endswith('\n') else m + '\n' for m in moved))
    if os.stat(ledger).st_mtime_ns != m0:   # a run wrote meanwhile: leave the ledger alone (archive copies are harmless
        return dict(moved=0, note='ledger changed while working; archive appended, ledger untouched')  # duplicates)
    tmp = ledger + '.archive-tmp'
    with open(tmp, 'w') as fh:
        fh.write(new_text)
    os.replace(tmp, ledger)
    time.sleep(1)
    with open(archive) as fh:
        arch = fh.read()
    lost = [m[:80] for m in moved if m.strip() not in arch]
    if lost:
        raise RuntimeError(f'{len(lost)} moved entries not found in the archive: {lost[:3]}')
    return dict(moved=len(moved), before=len(text), after=len(new_text))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--ledger', default=LEDGER)
    ap.add_argument('--keep', type=int, default=KEEP)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args(argv)
    r = run(a.ledger, a.keep, a.check)
    print(r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
