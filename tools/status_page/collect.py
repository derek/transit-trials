#!/usr/bin/env python3
"""Build status.json for the "Project status" page.

Reads only public data: GitHub (via `gh api`) and two clones of derek/transit-trials and derek/diplo.
Writes no secrets and reads none. Anything it cannot read is written as {"state": "not_measured", "why": ...}
(never as a pass).

usage: collect.py --tt /path/to/transit-trials --diplo /path/to/diplo --out status.json
"""
import argparse, datetime as dt, glob, json, re, subprocess, sys

import yaml

TT, DP = 'derek/transit-trials', 'derek/diplo'
TIER = {'strong': 'Strong candidate', 'survives': 'Vetted', 'weak': 'Weak candidate', 'lead': 'Unconfirmed signal',
        'convicted': 'Ruled out', 'established': 'Known system'}
TIER_ORDER = ['Strong candidate', 'Vetted', 'Weak candidate', 'Unconfirmed signal', 'Known system', 'Ruled out']
# (key, plain label, higher is better, headline pair) - labels follow diplo scripts/trackway.py
LINES = [
    ('planets_found', 'Known planets found at their period', 1),
    ('planets_within', 'Known planets kept (every test within its cutoff)', 1),
    ('false_positives_caught', 'Known false positives caught', 1),
    ('fakes_found', 'Planted fake planets found', 1),
    ('fakes_within', 'Planted fakes kept (every quick test within its cutoff)', 1),
    ('long_found', 'Long-orbit planets (20-100 days) found blind', 1),
    ('blind_giant_found', 'Giant planets found blind', 1),
    ('blind_giant_within', 'Giant planets found blind and kept', 1),
    ('blind_small_found', 'Small planets found blind', 1),
    ('blind_small_within', 'Small planets found blind and kept', 1),
    ('fp_h_caught', 'More known false positives caught (group H)', 1),
    ('fp_qlp_caught', 'False positives with no full-frame curve caught', 1),
    ('blind_qlp_found', 'Planets with no full-frame curve found blind', 1),
    ('pixel_found', 'Known planets found on curves built from images', 1),
    ('upside_down_false_alarms', 'False alarms on upside-down light curves', -1),
    ('tests_not_measured', 'Tests that came back "not measured"', -1),
]


def sh(*a, cwd=None, check=True):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(a)[:120]}: {r.stderr.strip()[:200]}")
    return r.stdout


def gh(path):
    return json.loads(sh('gh', 'api', path))


def nm(why):
    return {'state': 'not_measured', 'why': why}


def guard(fn, name):
    try:
        return fn()
    except Exception as e:  # an outage is "not measured", never a pass
        print(f'{name}: {e}', file=sys.stderr)
        return nm(f'{name} could not be read ({str(e)[:90]})')


def prs(repo):
    out = []
    for p in gh(f'repos/{repo}/pulls?state=open&per_page=100'):
        out.append(dict(repo=repo, n=p['number'], title=p['title'], draft=p['draft'], url=p['html_url'],
                        updated=p['updated_at'], labels=[l['name'] for l in p['labels']], sha=p['head']['sha'],
                        body=p.get('body') or ''))
    return out


def check_summary(repo, sha):
    runs = gh(f'repos/{repo}/commits/{sha}/check-runs?per_page=100')['check_runs']
    c = {'ok': 0, 'running': 0, 'queued': 0, 'red': 0, 'skipped': 0}
    for r in runs:
        s, k = r['status'], r['conclusion']
        if s == 'completed':
            if k in ('success', 'neutral'): c['ok'] += 1
            elif k == 'skipped': c['skipped'] += 1
            elif k in ('failure', 'timed_out', 'cancelled', 'action_required'): c['red'] += 1 if k != 'cancelled' else 0
        elif s == 'in_progress': c['running'] += 1
        else: c['queued'] += 1
    c['total'] = len(runs)
    return c


def release_line(dp_dir, tt_dir, all_prs):
    rel = gh(f'repos/{DP}/releases?per_page=4')
    shipped = [dict(tag=r['tag_name'], name=r['name'], at=r['published_at'], url=r['html_url']) for r in rel]
    pin = re.search(r'diplo(?:\[[^\]]*\])?==([0-9.]+)', open(f'{tt_dir}/requirements.lock').read())
    road = open(f'{dp_dir}/ROADMAP.md').read()
    now = re.search(r'### Now, being built\n(.*?)\n### Next', road, re.S).group(1)
    nxt = re.search(r'### Next, in order\n(.*?)\n(?:Also in flight|## )', road, re.S).group(1)
    item = lambda m: dict(name=re.sub(r'\*\*', '', m.group(1)).rstrip('.'), url=re.search(r'\]\((docs/ideas/[^)]+)\)', m.group(2)).group(1) if re.search(r'\]\((docs/ideas/[^)]+)\)', m.group(2)) else None)
    now_items = [item(m) for m in re.finditer(r'^- (\*\*.+?\*\*)(.*?)(?=\n- |\Z)', now, re.S | re.M)]
    next_items = [item(m) for m in re.finditer(r'^\d+\. (\*\*.+?\*\*)(.*?)(?=\n\d+\. |\Z)', nxt, re.S | re.M)]
    for i in now_items + next_items:
        if i['url']: i['url'] = f'https://github.com/{DP}/blob/main/{i["url"]}'
    inflight = []
    for p in all_prs:
        if p['repo'] != DP: continue
        if p['title'].startswith(('ci:', 'docs:', 'chore:', 'test:')): continue
        c = check_summary(DP, p['sha']) if not p['draft'] else None
        inflight.append(dict(n=p['n'], title=p['title'], draft=p['draft'], url=p['url'], updated=p['updated'],
                             labels=p['labels'], checks=c))
    return dict(pin=pin.group(1) if pin else None, shipped=shipped, building=now_items, queued=next_items,
                prs=inflight)


def science(dp_dir):
    sh('git', 'fetch', '-q', 'origin', 'trackway-results', cwd=dp_dir)
    files = sh('git', 'ls-tree', '--name-only', 'origin/trackway-results', 'results/trackway-7/', cwd=dp_dir).split()
    key = lambda f: tuple(int(x) for x in re.findall(r'\d+', f.rsplit('/', 1)[1])[:3])
    files = sorted(files, key=key)
    load = lambda f: json.loads(sh('git', 'show', f'origin/trackway-results:{f}', cwd=dp_dir))
    cur, prev = load(files[-1]), load(files[-2])
    lines = []
    for k, label, d in LINES:
        if k not in cur['metrics']: continue
        o = cur['out_of'].get(k)
        lines.append(dict(key=k, label=label, now=cur['metrics'][k], before=prev['metrics'].get(k), of=o, better=d))
    ranked = [l for l in lines if l['of'] and l['better'] == 1]
    ranked.sort(key=lambda l: l['now'] / l['of'])
    imp = yaml.safe_load(open(f'{dp_dir}/docs/RELEASE_IMPACT.yaml'))['releases'][-4:]
    return dict(version=cur['version'], previous=prev['version'], when=cur['when_utc'],
                url=f'https://github.com/{DP}/blob/trackway-results/{files[-1]}',
                weakest=ranked[:6], all=lines,
                speed=dict(median_star_s=cur['timing']['median_star_seconds'], prev=prev['timing']['median_star_seconds']),
                impact=[dict(version=r['version'], idea=r['idea'], note=r.get('note'), metrics=r.get('metrics') or [],
                             evidence=r.get('evidence')) for r in imp])


def hunts(tt_dir, today):
    # one line per search from each folder's own README (its title and first bold result sentence), dated by the
    # folder's newest commit; the newest 25 folders are looked at
    # a shallow clone dates every untouched folder by its boundary commit: deepen to 3 days, best effort
    sh('git', 'fetch', '-q', '--shallow-since=' + (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=3)).strftime('%Y-%m-%d'), 'origin', 'main', cwd=tt_dir, check=False)
    rows = []
    for d in sorted(glob.glob(f'{tt_dir}/searches/TTS-[0-9][0-9][0-9][0-9]'))[-25:]:
        p = f'{d}/README.md'
        try:
            txt = open(p, encoding='utf-8').read(6000)
        except OSError:
            continue
        tid = d.rsplit('/', 1)[1]
        date = sh('git', 'log', '-1', '--format=%cI', '--', f'searches/{tid}', cwd=tt_dir).strip()
        if not date or dt.datetime.fromisoformat(date) < dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24):
            continue
        m = re.search(r'^#\s+(.*)$', txt, re.M)
        title = re.sub(r'^TTS-\d{4}\s*[:.-]\s*', '', m.group(1).strip()) if m else ''
        # first bold phrase that is a real sentence (skips "In plain words." and short headings)
        res = next((re.sub(r'\s+', ' ', b).strip() for b in re.findall(r'\*\*(.+?)\*\*', txt, re.S)
                    if len(b) > 30 and not b.lower().startswith('in plain words')), '')
        res = re.sub(r'^Result:\s*', '', res)
        rows.append(dict(id=tid, what=title[:160], date=date[:10], result=res[:240],
                         url=f'https://github.com/{TT}/tree/main/searches/{tid}'))
    rows.sort(key=lambda r: r['id'], reverse=True)

    def count(folder, status):
        n = 0
        for f in glob.glob(f'{tt_dir}/hunts/{folder}/*.md'):
            if re.search(rf'^status: {status}$', open(f).read(2000), re.M): n += 1
        return n
    cases = []
    for f in sorted(glob.glob(f'{tt_dir}/cases/TTC-*/case.yaml')):
        d = yaml.safe_load(open(f))
        cases.append(dict(number=d['number'], code=d.get('code_name'), tier=TIER.get(d['verdict'], d['verdict']),
                          headline=(d.get('headline') or '')[:140], date=str(d['history'][-1]['date']),
                          url=f'https://github.com/{TT}/blob/main/{f.split(tt_dir + "/")[1]}'))
    tiers = {t: sum(c['tier'] == t for c in cases) for t in TIER_ORDER}
    recent = sorted([c for c in cases if c['tier'] != 'Ruled out'], key=lambda c: (c['date'], c['number']), reverse=True)[:6]
    top = [c for c in cases if c['tier'] in ('Strong candidate',)]
    return dict(today=rows, queue_open=count('queue', 'open'), queue_running=count('queue', 'running'),
                hunches_open=count('hunches', 'open'), findings_open=count('findings', 'open'),
                tiers=tiers, recent_cases=recent, strong=top, total_cases=len(cases))


def health():
    out = {}
    for repo in (TT, DP):
        runs = gh(f'repos/{repo}/actions/runs?per_page=60')['workflow_runs']
        now = dt.datetime.now(dt.timezone.utc)
        red, slow = [], []
        for r in runs:
            t = dt.datetime.fromisoformat(r['created_at'].replace('Z', '+00:00'))
            age_h = (now - t).total_seconds() / 3600
            if r['conclusion'] == 'failure' and age_h < 24 and r['head_branch'] == 'main':
                red.append(dict(name=r['name'], at=r['created_at'], url=r['html_url']))
            if r['status'] == 'in_progress' and age_h > 2:
                slow.append(dict(name=r['name'], at=r['created_at'], url=r['html_url'], hours=round(age_h, 1)))
        out[repo] = dict(red_main_24h=red, running_over_2h=slow, running=sum(r['status'] == 'in_progress' for r in runs))
    out['api_spend'] = nm('The Console spend limit and usage are not readable from GitHub; no figure is shown rather than a guess.')
    return out


def needs_you(all_prs):
    items = []
    for p in all_prs:
        why = None
        if 'hold' in p['labels']: why = 'Held (label hold): waits for a go-ahead'
        elif p['draft'] and re.search(r'needs Derek|ask Derek|Derek decides|Derek.s call', p['body'], re.I):
            why = 'Draft that says it needs a decision'
        if why: items.append(dict(repo=p['repo'].split('/')[1], n=p['n'], title=p['title'], why=why, url=p['url'], updated=p['updated']))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tt', required=True); ap.add_argument('--diplo', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    today = (now - dt.timedelta(hours=8)).strftime('%Y-%m-%d')   # Pacific day, standard time
    all_prs = guard(lambda: prs(TT) + prs(DP), 'open pull requests')
    ok = isinstance(all_prs, list)
    data = dict(generated=now.strftime('%Y-%m-%dT%H:%M:%SZ'),
                needs_you=needs_you(all_prs) if ok else all_prs,
                release=guard(lambda: release_line(a.diplo, a.tt, all_prs), 'release line') if ok else all_prs,
                science=guard(lambda: science(a.diplo), 'Trackway results'),
                hunts=guard(lambda: hunts(a.tt, (now - dt.timedelta(hours=24)).strftime('%Y-%m-%d')), 'hunts'),
                health=guard(health, 'pipeline health'))
    json.dump(data, open(a.out, 'w'), indent=1)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
