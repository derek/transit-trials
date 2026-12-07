"""Move Transit Trials to a new official DIPLO release: the pin bump, done by a bot (Derek, 2 Dec 2026).

DIPLO releases itself (derek/diplo docs/RELEASING.md). Its official release pull request runs this project's deep
scorecard against the release commit; that run is the version's record. This tool turns a release into the pin-bump
pull request that a person used to write by hand (e.g. PR #355). The deep scorecard is not run again: Derek, 1 Dec
2026, "These are expensive tests, so we don't want to re-run them".

    python3 tools/diplo_pin_bump.py check                     # prints the version to move to, or nothing
    python3 tools/diplo_pin_bump.py nudge                     # starts the workflow now if the pin is behind PyPI
    python3 tools/diplo_pin_bump.py apply --version 0.5.0 --diplo-src diplo-src --scorecard sc/ --body body.md

`apply` copies and registers DIPLO's new cutoff files, moves the pin in requirements.in (the workflow then
re-locks with uv), saves the scorecard record (scorecards/diplo-<version>.json and its README column), raises the
baseline if a number improved, and writes the pull request text. It writes `hold=true` to $GITHUB_OUTPUT when a
person must look first: a number got worse or was not measured, the scorecard record is missing, or a new cutoff
file names a star that prompted it (`motivated_by:`) and docs/MOTIVATED_BY.md has no row for it yet.
Run by .github/workflows/diplo-pin-bump.yml.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
REQ_IN = os.path.join(ROOT, 'requirements.in')
PIN = re.compile(r'(diplo\[leo\]==)(\S+)')


def parse_version(v):
    """'0.5.0' -> (0, 5, 0); a pre-release ('0.5.0rc1', '0.5.0-rc1') or anything else -> None."""
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', v.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def pinned(text):
    m = PIN.search(text)
    if not m:
        raise SystemExit('requirements.in has no diplo[leo]==X.Y.Z line')
    return m.group(2)


def set_pin(text, version):
    return PIN.sub(lambda m: m.group(1) + version, text, count=1)


def next_version(pin, released):
    """The newest official release above the pin, or None. Pre-releases and 1.0 or later are left to people."""
    cur = parse_version(pin)
    ok = [v for v in released if parse_version(v) and parse_version(v) > cur and parse_version(v)[0] < 1]
    return max(ok, key=parse_version) if ok else None


def new_cutoff_files(diplo_cal, tt_cal):
    """DIPLO's cutoff files that this project does not have yet."""
    return sorted(f for f in os.listdir(diplo_cal) if f.endswith('.yaml') and not os.path.exists(os.path.join(tt_cal, f)))


# Data that DIPLO builds and this project keeps its own copy of, because tools/scorecard.py reads it from here
# (0.5.0: the single-dip replay table and the empty-sky control coverage). A pin bump copies every data file under
# these folders that DIPLO's release has and this copy lacks or differs from.
MIRRORED_DATA = ('tests/data/single_dip/',)
DATA_SUFFIXES = ('.csv', '.csv.gz', '.json', '.json.gz')


def mirrored_data(diplo_src, tt_root=ROOT):
    """Paths (relative) of mirrored data files that DIPLO has and this project lacks or has differently."""
    out = []
    for d in MIRRORED_DATA:
        src = os.path.join(diplo_src, d)
        if not os.path.isdir(src):
            continue
        for dirpath, _, files in os.walk(src):
            for f in files:
                if not f.endswith(DATA_SUFFIXES):
                    continue
                rel = os.path.relpath(os.path.join(dirpath, f), diplo_src)
                mine = os.path.join(tt_root, rel)
                if not os.path.exists(mine) or open(mine, 'rb').read() != open(os.path.join(dirpath, f), 'rb').read():
                    out.append(rel)
    return sorted(out)


def motivated_by(path):
    """The `motivated_by:` value of a cutoff file, or None."""
    for line in open(path):
        m = re.match(r'\s*motivated_by:\s*(.+?)\s*$', line)
        if m and m.group(1) not in ('null', '~', "''", '""', '[]'):
            return m.group(1).strip('\'"')
    return None


def add_readme_column(text, version, run_url, metrics, note):
    """Add a version's column to scorecards/README.md's table and its run-dates note."""
    lines = text.split('\n')
    head = next(i for i, l in enumerate(lines) if l.startswith('| Metric |'))
    if f'[{version}]' in lines[head]:
        return text                                         # already recorded
    lines[head] += f' [{version}]({run_url}) |'
    lines[head + 1] += ' ---: |'
    i = head + 2
    seen = set()
    while i < len(lines) and lines[i].startswith('| `'):
        k = lines[i].split('`')[1]
        seen.add(k)
        v = metrics.get(k)
        lines[i] += f" {'' if v is None else v} |"
        i += 1
    ncols = lines[head].count('|') - 1
    for k, v in metrics.items():                            # a metric the older versions did not have
        if k not in seen:
            lines.insert(i, f'| `{k}` |' + ' |' * (ncols - 2) + f' {v} |')
            i += 1
    for j in range(i, len(lines)):
        if lines[j].startswith('Run dates:'):
            m = re.match(r'(Run dates: .*?)(\. |\.$|$)(.*)', lines[j])
            lines[j] = f'{m.group(1)}, {version} {note}.' + (f' {m.group(3)}' if m.group(3) else '')
            break
    return '\n'.join(lines)


def record(version, meta, sc, cal_names):
    return dict(diplo=version,
                diplo_ref=f"derek/diplo release pull request {meta.get('diplo_ref', '?')} at {meta.get('diplo_sha', '?')[:7]} "
                          f"(the released {version}), Transit Trials at {meta.get('tt_sha', '?')[:7]}",
                date=datetime.date.today().isoformat(), tier='deep', run=meta.get('run_url'),
                calibration=sc.get('info', {}).get('calibration', ', '.join(cal_names)),
                seconds=sc.get('seconds'), metrics=sc['metrics'])


def pypi_releases():
    with urllib.request.urlopen('https://pypi.org/pypi/diplo/json', timeout=60) as r:
        return list(json.load(r)['releases'])


def check():
    v = next_version(pinned(open(REQ_IN).read()), pypi_releases())
    print(v or '')


WORKFLOW = 'repos/derek/transit-trials/actions/workflows/diplo-pin-bump.yml'


def nudge_decision(target, open_bumps, active_runs):
    """Whether to start diplo-pin-bump.yml by hand, as (start, reason).

    The workflow is scheduled hourly, but GitHub skips scheduled runs when it is busy: on 6 Dec 2026 it ran only
    3 times in 23 hours, so DIPLO 0.9.0 waited about 3 hours for its bump and 0.10.0 longer. Hourly hunts and release
    threads call `nudge` so a new release is picked up within the hour without a cross-repository token.
    target: the version check() would move to ('' when the pin is newest); open_bumps: versions of open diplo-pin/*
    pull requests; active_runs: how many runs of the workflow are queued or running."""
    if not target:
        return False, 'the pin is already the newest official release'
    if target in open_bumps:
        return False, f'the pin bump for {target} is already open (its CI merges it when green)'
    if active_runs:
        return False, 'a pin-bump run is already queued or running'
    return True, f'the pin is behind PyPI ({target}): starting diplo-pin-bump.yml'


def nudge():
    import subprocess as sp
    target = next_version(pinned(open(REQ_IN).read()), pypi_releases()) or ''
    def gh(path, *extra):
        return sp.run(['gh', 'api', path, *extra], capture_output=True, text=True, check=True).stdout
    pulls = json.loads(gh('repos/derek/transit-trials/pulls?state=open&per_page=100'))
    open_bumps = {p['head']['ref'][len('diplo-pin/'):] for p in pulls if p['head']['ref'].startswith('diplo-pin/')}
    active = sum(json.loads(gh(f'{WORKFLOW}/runs?status={st}&per_page=5'))['total_count'] for st in ('queued', 'in_progress'))
    start, why = nudge_decision(target, open_bumps, active)
    print(why)
    if start:
        gh(f'{WORKFLOW}/dispatches', '-X', 'POST', '-f', 'ref=main')


def apply(a):
    out = {}
    version = a.version
    notes = []
    hold = []

    # 1. cutoff files: copy and register, byte for byte as DIPLO ships them
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import frozen
    diplo_cal = os.path.join(a.diplo_src, 'calibration')
    tt_cal = os.path.join(ROOT, 'calibration')
    new = new_cutoff_files(diplo_cal, tt_cal)
    motivated = {}
    for f in new:
        shutil.copyfile(os.path.join(diplo_cal, f), os.path.join(tt_cal, f))
        mb = motivated_by(os.path.join(tt_cal, f))
        frozen.add(os.path.join(tt_cal, f), f'DIPLO {version} (byte-identical to derek/diplo calibration/{f}), added by '
                   f'the pin-bump bot; see DIPLO CHANGELOG {version}' + (f'; motivated_by {mb}' if mb else ''))
        if mb:
            motivated[f] = mb
    mot_doc = open(os.path.join(ROOT, 'docs', 'MOTIVATED_BY.md')).read()
    for f, mb in motivated.items():
        if f not in mot_doc:
            hold.append(f'`{f}` was prompted by {mb}, and docs/MOTIVATED_BY.md has no row for it yet. Add the row '
                        '(result on that star before and after) and remove the `hold` label.')

    # 1b. data the scorecard reads from this project's own copy
    data = mirrored_data(a.diplo_src)
    for rel in data:
        os.makedirs(os.path.dirname(os.path.join(ROOT, rel)), exist_ok=True)
        shutil.copyfile(os.path.join(a.diplo_src, rel), os.path.join(ROOT, rel))

    # 2. the pin
    text = set_pin(open(REQ_IN).read(), version)
    open(REQ_IN, 'w').write(text)

    # 3. the scorecard record from DIPLO's release pull request
    sc_path, meta_path = os.path.join(a.scorecard, 'scorecard.json'), os.path.join(a.scorecard, 'meta.json')
    table = ''
    if os.path.exists(sc_path) and os.path.exists(meta_path):
        sc, meta = json.load(open(sc_path)), json.load(open(meta_path))
        rec = record(version, meta, sc, new)
        json.dump(rec, open(os.path.join(ROOT, 'scorecards', f'diplo-{version}.json'), 'w'), indent=1)
        open(os.path.join(ROOT, 'scorecards', f'diplo-{version}.json'), 'a').write('\n')
        readme = os.path.join(ROOT, 'scorecards', 'README.md')
        text = add_readme_column(open(readme).read(), version, meta.get('run_url', ''), sc['metrics'],
                                 f'{rec["date"]} (run on the release pull request)')
        open(readme, 'w').write(text)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'scorecard.py'), '--from-run', sc_path,
                            '--markdown'], capture_output=True, text=True, cwd=ROOT)
        table = r.stdout.strip()
        if r.returncode != 0 or not meta.get('passed'):
            hold.append('The deep scorecard has a number worse than the baseline, or something not measured. That is a '
                        'trade-off for Derek.')
        elif '| better |' in table:
            u = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'scorecard.py'), '--from-run', sc_path,
                                '--update-baseline'], capture_output=True, text=True, cwd=ROOT)
            notes.append('A number improved, so the baseline was raised (`--update-baseline`).' if u.returncode == 0
                         else 'A number improved but raising the baseline was refused: ' + u.stdout.strip()[-300:])
        run_line = (f"[Run]({meta.get('run_url')}) on DIPLO's release pull request (commit {meta.get('diplo_sha', '')[:7]}, "
                    f"Transit Trials {meta.get('tt_sha', '')[:7]}). It is not run again here.")
    else:
        hold.append('No deep scorecard record was found on DIPLO\'s release pull request, so nothing shows this version '
                    'is no worse. Run `deep-scorecard-branch.yml` with this version and add its record.')
        run_line = 'No record found.'

    # 4. the pull request text
    body = [f'Moves Transit Trials to **DIPLO {version}** (on PyPI). **Testing-flow PR**, opened by the pin-bump bot '
            '(`.github/workflows/diplo-pin-bump.yml`, derek/diplo docs/RELEASING.md).', '',
            f'What changed in DIPLO: [CHANGELOG {version}](https://github.com/derek/diplo/blob/v{version}/CHANGELOG.md).', '',
            '## Files',
            f'- `requirements.in` / `requirements.lock`: `diplo[leo]=={version}`, re-locked with uv (only DIPLO moves)',
            *(f'- `calibration/{f}`: byte-identical to DIPLO {version}\'s, registered with `tools/frozen.py`' for f in new),
            *(f'- `{rel}`: DIPLO {version}\'s copy (the scorecard reads it from here)' for rel in data),
            f'- `scorecards/diplo-{version}.json` + README column', '',
            '## Deep scorecard', run_line, '', table]
    if notes:
        body += [''] + notes
    if hold:
        body += ['', '## Held for a person (label `hold`)'] + [f'- {h}' for h in hold]
    body += ['', 'CI runs the full suite on this branch and merges it when green, unless it is labelled `hold`.']
    open(a.body, 'w').write('\n'.join(body) + '\n')
    out['hold'] = 'true' if hold else 'false'
    out['new_cal'] = ' '.join(new)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as fh:
            fh.writelines(f'{k}={v}\n' for k, v in out.items())
    print(json.dumps(out))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('check')
    sub.add_parser('nudge', help='start the pin-bump workflow now if the pin is behind PyPI (needs gh)')
    p = sub.add_parser('apply')
    p.add_argument('--version', required=True)
    p.add_argument('--diplo-src', required=True, help='a checkout of derek/diplo at the release tag')
    p.add_argument('--scorecard', required=True, help="folder with the release pull request's scorecard.json + meta.json")
    p.add_argument('--body', required=True, help='write the pull request text here')
    a = ap.parse_args(argv)
    if a.cmd == 'check':
        check()
    elif a.cmd == 'nudge':
        nudge()
    else:
        if parse_version(a.version) is None:
            raise SystemExit(f'{a.version} is not an official version')
        apply(a)


if __name__ == '__main__':
    main()
