#!/usr/bin/env python3
"""Decide how much of the test suite a pull request needs.

Reads the changed file paths (one per line) on stdin and prints one word:

  site   every changed file is website-only, so only the website tests need to run
  full   anything else, or nothing to go on: run everything

It fails towards "full": an empty list, or any file outside the website, means the whole suite runs.
The website's templates, styles, scripts and wording cannot change how a signal is found or judged.
`site/content/tests.yaml` and `site/content/runs.yaml` are website wording too; case files, search
folders, calibration files and tools are not, and always get the full suite.
"""
import sys

SITE_ONLY = ('site/',)
SITE_FILES = ('tests/test_site.py',)


def scope(paths):
    paths = [p.strip() for p in paths if p.strip()]
    if not paths:
        return 'full'
    for p in paths:
        if p.startswith('/') or '..' in p.split('/'):
            return 'full'
        if not (p.startswith(SITE_ONLY) or p in SITE_FILES):
            return 'full'
    return 'site'


if __name__ == '__main__':
    print(scope(sys.stdin.read().splitlines()))
