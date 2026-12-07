#!/usr/bin/env python3
"""Build the transit-trial website into site/_site/ (static files, no server needed).

    pip install -r site/requirements.txt
    python3 site/build.py            # build
    python3 site/build.py --serve    # build, then serve http://localhost:8000

Everything on the site is generated from files in this repo:
  cases/TTC-NNNN/case.yaml      one page per case (schema in site/README.md)
  cases/TTC-NNNN/charts.json    chart data (made by site/tools/make_charts.py)
  cases/TTC-NNNN/verdicts.json  machine test log (made by site/tools/export_verdicts.py)
  site/content/*.yaml        test catalogue, search runs, glossary, safeguards, limits
  calibration/*.yaml         the frozen gate cutoffs shown on the process page

Adding a case folder with a case.yaml is all it takes for a new page to appear.
A case.yaml that breaks the schema stops the build with a message saying why.
"""
import copy
import csv
import datetime
import glob
import hashlib
import json
import math
import os
import re
import shutil
import sys

import markdown as md
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import art as artlib  # noqa: E402
import charts as chartlib  # noqa: E402
import interest as interestlib  # noqa: E402
import social  # noqa: E402

OUT = os.path.join(HERE, '_site')
# The typed schema for case.yaml (site/case.schema.json): every field, its type and its allowed values.
# The lists below are read from it, so the schema and the build can never disagree.
CASE_SCHEMA_PATH = os.path.join(HERE, 'case.schema.json')
with open(CASE_SCHEMA_PATH, encoding='utf-8') as _fh:
    CASE_SCHEMA = json.load(_fh)
_ENUM = {k: tuple(v['enum']) for k, v in CASE_SCHEMA['$defs'].items() if 'enum' in v}
# The typed schema for one search in site/content/runs.yaml (site/search.schema.json), and for the
# provenance.json next to a search's output (site/provenance.schema.json; tools/provenance.py writes it).
SEARCH_SCHEMA_PATH = os.path.join(HERE, 'search.schema.json')
PROVENANCE_SCHEMA_PATH = os.path.join(HERE, 'provenance.schema.json')
with open(SEARCH_SCHEMA_PATH, encoding='utf-8') as _fh:
    SEARCH_SCHEMA = json.load(_fh)
with open(PROVENANCE_SCHEMA_PATH, encoding='utf-8') as _fh:
    PROVENANCE_SCHEMA = json.load(_fh)
RUN_KINDS = tuple(SEARCH_SCHEMA['$defs']['run_kind']['enum'])
# Search folders from before provenance.json was the rule (24-26 Nov 2026); every newer search folder needs one.
NO_PROVENANCE = ('TTS-0001', 'TTS-0002', 'TTS-0003', 'TTS-0004', 'TTS-0007', 'TTS-0010', 'TTS-0016')
# docs/MODELS.md: provenance names the exact model id, or "human". These records were written with a
# description instead and are kept as written (a record is not edited after the fact); no new exceptions.
MODEL_ID = re.compile(r'(claude-[a-z0-9-]+(\[1m\])?|human)')
MODEL_ID_EXCEPTIONS = ('searches/TTS-0010/data/prereg/provenance.json', 'searches/TTS-0013/provenance.json',
                       'searches/TTS-0026/provenance.json', 'searches/TTS-0027/provenance.json',
                       'searches/TTS-0057/provenance.json')
KINDS = _ENUM['kind']
# Tier ladder, top to bottom (docs/PROCESS_GUIDE.md, "Tier ladder"). The keys are the case.yaml values;
# the names shown on the site are in site/content/site.yaml: strong = Strong candidate, survives = Vetted,
# weak = Weak candidate, lead = Unconfirmed signal, convicted = Ruled out.
VERDICTS = _ENUM['verdict']
VETTED = ('strong', 'survives')         # passed every vetting test
# Outside the ladder: a system already measured and published by others, shown for what it is (Quartet, 29 Nov 2026).
ESTABLISHED = 'established'
OUTCOMES = _ENUM['outcome']
ORIGINS = _ENUM['origin']            # who first reported the signal
PUB_STATES = _ENUM['pub_state']
FOLLOW_UP_WHO = _ENUM['who']
# Predictions (case.yaml `predictions`): what the follow-up checks should show, with the date it was written down.
PRED_STATUS = ('pending', 'confirmed', 'missed', 'unmeasured', 'withdrawn')
PRED_BLIND = ('full', 'partial')
PRED_RESULT = ('status', 'checked', 'outcome', 'outcome_source')


class SchemaError(Exception):
    pass


def _load_tool(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f'tools_{name}', os.path.join(ROOT, 'tools', f'{name}.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


releaselib = _load_tool('release')     # release tags and CHANGELOG.md versions (docs/VERSIONING.md)

_PIPELINES = None


def load_pipelines(tags=None, changelog=None):
    """Method versions (docs/VERSIONING.md): every release tag, every version named in CHANGELOG.md and the
    next one. {'v1.0': {'released': '2026-11-28' or None}}. Released means a git tag exists (tools/release.py
    makes them automatically); a clone without tags shows every version as not yet released."""
    tags = releaselib.released_versions() if tags is None else tags
    try:
        changelog = releaselib.changelog_versions() if changelog is None else changelog
    except ValueError as e:
        raise SchemaError(str(e))
    out = {v: {'released': d} for v, d in tags.items()}
    for v in list(changelog) + [releaselib.next_version(tags, changelog)]:
        out.setdefault(v, {'released': None})
    return out


def pipelines():
    global _PIPELINES
    if _PIPELINES is None:
        _PIPELINES = load_pipelines()
    return _PIPELINES


def _vkey(v):
    a, b = str(v).split('.')
    return int(a), int(b)


def validate_versions(c, need):
    """Case versions (docs/VERSIONING.md): the major number goes up exactly when the verdict changes, and a new
    verdict or a new score always comes with a new version."""
    fix = ' (docs/VERSIONING.md; a new case gets its first one from python3 site/tools/new_case_ids.py)'
    vs = c.get('versions')
    need(isinstance(vs, list) and vs, 'versions needs at least one entry: {version, date, verdict, pipeline, why}' + fix)
    known = pipelines()
    prev = None
    for v in vs:
        need(isinstance(v, dict) and v.get('date') and v.get('why'), 'every versions entry needs version, date, verdict, pipeline and why' + fix)
        num = str(v.get('version', ''))
        need(isinstance(v.get('version'), str) and re.fullmatch(r'[1-9]\d*\.\d+', num),
             f'case version "{num}" must be "MAJOR.MINOR" in quotes, such as "1.0"')
        need(v.get('verdict') in VERDICTS, f'case version {num}: verdict must be a tier key')
        need(v.get('pipeline') in known, f'case version {num}: pipeline "{v.get("pipeline")}" is not a released, listed or next method version ({", ".join(sorted(known))})')
        if v.get('doi') is not None:
            need(re.fullmatch(r'10\.\d{4,}/\S+', str(v['doi'])), f'case version {num}: doi must look like 10.5281/zenodo.NNN')
        if prev is not None:
            need(_vkey(num) > _vkey(prev['version']), f'case version {num} must be higher than {prev["version"]} before it')
            need(str(v['date']) >= str(prev['date']), 'versions must be oldest first')
            changed = v['verdict'] != prev['verdict']
            major_up = _vkey(num)[0] > _vkey(prev['version'])[0]
            need(changed == major_up, f'case version {num}: the major number goes up exactly when the verdict changes '
                 f'({prev["verdict"]} -> {v["verdict"]}); use {"%d.0" % (_vkey(prev["version"])[0] + 1) if changed else "%d.%d" % (_vkey(prev["version"])[0], _vkey(prev["version"])[1] + 1)}')
        prev = v
    last = vs[-1]
    need(last['verdict'] == c['verdict'], f'the last case version ({last["version"]}) must have the current verdict ({c["verdict"]})')
    newest = max([str(h['date']) for h in c.get('history') or []] + [str(c.get('scores_updated') or '')])
    need(str(last['date']) >= newest, f'the verdict history or the scores changed on {newest}, after case version '
         f'{last["version"]} ({last["date"]}): add a new case version' + fix)


def load_yaml(path):
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh)


def mdown(text):
    return Markup(md.markdown(text or '', extensions=['tables', 'sane_lists']))


def mdinline(text):
    h = md.markdown(text or '')
    return Markup(re.sub(r'^<p>|</p>$', '', h.strip()))


def _plain(v):
    """case.yaml as plain JSON types for the schema check: YAML dates become "YYYY-MM-DD" strings."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_plain(x) for x in v]
    if isinstance(v, datetime.datetime):
        return v.isoformat()            # a date with a time does not match the YYYY-MM-DD pattern
    if isinstance(v, datetime.date):
        return v.isoformat()
    return v


def _hint(err, schema=None):
    """The x-hint nearest the field that failed (site/case.schema.json or another schema), in plain words."""
    schema = schema or CASE_SCHEMA
    node, hint = schema, None
    for seg in err.absolute_schema_path:
        if isinstance(node, dict) and '$ref' in node and (seg == '$ref' or seg not in node):
            node = schema['$defs'][node['$ref'].split('/')[-1]]
            if isinstance(node, dict) and node.get('x-hint') and not hint:
                hint = node['x-hint']
        if seg == '$ref':
            continue
        else:
            try:
                node = node[seg]
            except (KeyError, IndexError, TypeError):
                break
        if isinstance(node, dict) and node.get('x-hint'):
            hint = node['x-hint']
    return hint


def schema_problems(c, schema=None):
    """Every way the case breaks site/case.schema.json (or the given schema, such as SEARCH_SCHEMA),
    as plain sentences naming the field ("tests[2].outcome")."""
    import jsonschema
    schema = schema or CASE_SCHEMA
    validator = jsonschema.Draft202012Validator(schema)
    out = []
    for e in sorted(validator.iter_errors(_plain(c)), key=lambda e: [str(p) for p in e.absolute_path]):
        where = ''.join(f'[{p}]' if isinstance(p, int) else (f'.{p}' if i else p) for i, p in enumerate(e.absolute_path)) or 'the file'
        if e.validator == 'additionalProperties':
            extra = sorted(set(e.instance) - set(e.schema.get('properties', {})))
            msg = (f'unknown field{"s" if len(extra) > 1 else ""} {", ".join(repr(x) for x in extra)} in {where} '
                   f'(a typo? allowed: {", ".join(sorted(e.schema.get("properties", {})))})')
        elif e.validator == 'required':
            field = e.message.replace(' is a required property', '').strip("'")
            msg = f'missing required field "{field}"' + ('' if where == 'the file' else f' in {where}')
        elif e.validator in ('enum', 'const'):
            allowed = e.schema.get('enum') or [e.schema.get('const')]
            msg = f'{where}: {e.instance!r} is not allowed; use one of {", ".join(map(str, allowed))}'
        elif e.validator == 'type':
            want = e.schema['type'] if isinstance(e.schema['type'], str) else ' or '.join(e.schema['type'])
            msg = f'{where}: is {type(e.instance).__name__} {e.instance!r}, should be {want}'
        elif e.validator == 'pattern':
            msg = f'{where}: {e.instance!r} is not in the right form'
        elif e.validator in ('minItems', 'minLength'):
            msg = f'{where}: must not be empty'
        else:
            msg = f'{where}: {e.message}'
        h = _hint(e, schema)
        out.append(msg + (f' ({h})' if h and h not in msg else ''))
    return out


def validate_case(c, path, tests):
    """Fail closed: a missing or misspelt field stops the build."""
    def need(cond, msg):
        if not cond:
            raise SchemaError(f'{path}: {msg}')

    need(isinstance(c, dict), 'not a mapping')
    bad = schema_problems(c)
    need(not bad, 'does not match site/case.schema.json:\n  - ' + '\n  - '.join(bad))

    need(isinstance(c, dict), 'not a mapping')
    need(c.get('schema') == 1, 'schema must be 1')
    for k in ('id', 'name', 'kind', 'verdict', 'headline', 'summary', 'status_line', 'found', 'facts', 'tests'):
        need(c.get(k), f'missing required field "{k}"')
    need(re.fullmatch(r'TIC \d+', c['id']), 'id must look like "TIC 12345"')
    folder = os.path.basename(os.path.dirname(path))
    need(folder == str(c.get('number')), f'the case folder {folder} must be named after its case number, cases/{c.get("number")}/ (git mv it)')
    need(c['kind'] in KINDS, f'kind must be one of {KINDS}')
    need(c['verdict'] in VERDICTS, f'verdict must be one of {VERDICTS}')
    need(isinstance(c['found'], dict) and c['found'].get('date') and c['found'].get('run'), 'found needs date and run')
    for f in c['facts']:
        need(f.get('label') and f.get('value'), 'every fact needs label and value')
        need(f.get('source'), f'fact "{f.get("label")}" needs a source (the file the number comes from)')
    star = c.get('star')
    if star is not None:
        need(isinstance(star, dict) and isinstance(star.get('rows'), list) and star['rows'], 'star needs a non-empty list of rows')
        for r in star['rows']:
            need(isinstance(r, dict) and r.get('label') and r.get('value'), 'every star row needs label and value')
            need(r.get('source'), f'star row "{r.get("label")}" needs a source (a file, catalogue or paper)')
            need(r.get('kind', 'measured') in ('measured', 'estimate', 'not_found'),
                 f'star row "{r.get("label")}": kind must be measured, estimate or not_found')
    for t in c['tests']:
        need(t.get('test') in tests, f'unknown test "{t.get("test")}" (add it to site/content/tests.yaml)')
        need(t.get('outcome') in OUTCOMES, f'test "{t.get("test")}": outcome must be one of {OUTCOMES}')
        need(t.get('result'), f'test "{t.get("test")}" needs a result sentence')
    # The same test run more than once on a case must say which run is which (Derek, 29 Nov 2026: five rows
    # all called "Physically possible?" can't be told apart).
    ids = [t['test'] for t in c['tests']]
    for t in c['tests']:
        if ids.count(t['test']) > 1:
            need(str(t.get('label', '')).strip(), f'test "{t["test"]}" appears {ids.count(t["test"])} times: give each one a short label: telling them apart')
    labels = [(t['test'], t.get('label')) for t in c['tests'] if t.get('label')]
    need(len(labels) == len(set(labels)), 'two runs of the same test share a label')
    # Origin: who first reported it. Anything not found here must cite where the claim comes from.
    origin = c.get('origin', 'own')
    need(origin in ORIGINS, f'origin must be one of {ORIGINS}')
    sources = c.get('sources', [])
    need(isinstance(sources, list), 'sources must be a list')
    need(origin in ('own', 'known') or sources, f'origin "{origin}" needs at least one entry in sources (the paper, preprint or catalogue page)')
    for s in sources:
        need(isinstance(s, dict) and s.get('label'), 'every source needs a label')
        need(re.match(r'https://\S+$', str(s.get('url', ''))), f'source "{s.get("label")}" needs an https url')
        need(s.get('fetched'), f'source "{s.get("label")}" needs the date it was fetched')
        need(s.get('claim'), f'source "{s.get("label")}" needs a claim: what the source itself says, in one sentence')
    # Literature: earlier work that mentions this star or its signal (docs/PROCESS_GUIDE.md, "Already known?").
    # Ids or it doesn't count: every item names a paper id or the exact page of a data product.
    # Every case gets the scripted look-up when it is created (Derek, 28 Nov 2026): tools/literature.py writes
    # literature/literature_lookup.json, and a person or model reads its hits into the literature block.
    lit = c.get('literature')
    run_it = (f' (run: python3 tools/literature.py {str(c.get("id", "TIC ?")).split()[-1]} --case cases/{os.path.basename(os.path.dirname(path))}'
              f' --out cases/{os.path.basename(os.path.dirname(path))}/literature, read its hits, then fill in literature:)')
    need(lit is not None, 'missing literature block: every case records its search for earlier work' + run_it)
    lookup = os.path.join(os.path.dirname(path), 'literature', 'literature_lookup.json')
    need(os.path.exists(lookup), 'no literature/literature_lookup.json: the scripted literature look-up has not been run' + run_it)
    with open(lookup, encoding='utf-8') as fh:
        lk = json.load(fh)
    need(str(lk.get('tic')) == str(c.get('id', '')).split()[-1],
         f'literature/literature_lookup.json is for TIC {lk.get("tic")}, not this case\'s star' + run_it)
    if lit is not None:
        need(isinstance(lit, dict) and lit.get('checked') and lit.get('searched'),
             'literature needs checked (the date of the search) and searched (where we looked, in a few words)')
        need(isinstance(lit.get('items', []), list), 'literature.items must be a list')
        for it in lit.get('items', []):
            need(isinstance(it, dict) and it.get('label'), 'every literature item needs a label')
            need(re.match(r'https://\S+$', str(it.get('url', ''))), f'literature item "{it.get("label")}" needs an https url')
            need(it.get('id'), f'literature item "{it.get("label")}" needs an id (ADS bibcode, DOI, arXiv id or product id)')
            need(it.get('says'), f'literature item "{it.get("label")}" needs says: what the source itself says about this star')
    # Publication: how far the find has gone outside the project. Nothing leaves without Derek's go-ahead.
    pub = c.get('publication', {'state': 'none'})
    need(isinstance(pub, dict) and pub.get('state') in PUB_STATES, f'publication.state must be one of {PUB_STATES}')
    if pub['state'] in ('archived', 'submitted', 'published'):
        need(pub.get('where') and pub.get('date'), f'publication "{pub["state"]}" needs where and date')
        need(pub.get('go_ahead'), 'an archived, submitted or published case needs go_ahead: the date Derek approved sending it out')
    if pub['state'] in ('archived', 'published'):
        need(re.match(r'https://\S+$', str(pub.get('url', ''))), f'a {pub["state"]} case needs an https url')
    # Case number and code name: every case has both (AGENTS.md, "Where things go").
    # A new case gets them from `python3 site/tools/new_case_ids.py`.
    fix = ' (run: python3 site/tools/new_case_ids.py)'
    need(re.fullmatch(r'TTC-\d{4}', str(c.get('number', ''))), 'number must look like "TTC-0001"' + fix)
    cn = c.get('code_name')
    need(isinstance(cn, str) and re.fullmatch(r'[A-Z][a-z]{2,15}', cn),
         'code_name must be one capitalised word of 3-16 letters, such as "Ember"' + fix)
    # Verdict history: oldest first, each step dated and explained, ending on the current verdict.
    hist = c.get('history')
    need(isinstance(hist, list) and hist, 'history needs at least one entry: {date, verdict, why}' + fix)
    for h in hist or []:
        need(isinstance(h, dict) and h.get('date') and h.get('verdict') in VERDICTS and h.get('why'),
             'every history entry needs date, verdict (a tier key) and why')
    need([str(h['date']) for h in hist] == sorted(str(h['date']) for h in hist), 'history must be oldest first')
    need(hist[-1]['verdict'] == c['verdict'], f'the last history entry must be the current verdict ({c["verdict"]})')
    validate_versions(c, need)
    # Worth following up: every case not ruled out names its specific next step.
    steps = c.get('follow_up')
    if c['verdict'] != 'convicted':
        need(isinstance(steps, list) and steps, 'a case that is not ruled out needs follow_up: at least one {who, what} step')
    for st in steps or []:
        need(isinstance(st, dict) and st.get('what'), 'every follow_up step needs what')
        need(st.get('who') in FOLLOW_UP_WHO, f'follow_up who must be one of {FOLLOW_UP_WHO}')
    validate_predictions(c.get('predictions'), need)
    if 'why_it_matters' in c:
        need(isinstance(c['why_it_matters'], str) and c['why_it_matters'].strip(), 'why_it_matters must be one plain sentence')
    # Highlight: puts the case in the homepage Highlights (ordered like the Cases page, site/interest.py; the
    # rank number no longer sets the order, 28 Nov 2026). Everything the card shows comes from the
    # case's own fields (Derek, 27 Nov 2026), so the entry holds nothing but its place in the list.
    hl = c.get('highlight')
    if hl is not None:
        need(isinstance(hl, dict) and set(hl) == {'rank'} and isinstance(hl['rank'], int),
             'highlight holds only rank (a whole number); why_it_matters and follow_up are the case\'s own fields')
        need(c['verdict'] in VETTED, 'only a vetted case (verdict "strong" or "survives") can be a highlight')
        need(c.get('why_it_matters'), 'a highlight needs why_it_matters: one plain sentence on why the find matters')
        need(isinstance(steps, list) and steps, 'a highlight needs follow_up: at least one concrete next step')
    if c['verdict'] == 'convicted':
        need(any(t['outcome'] == 'fail' for t in c['tests']), 'a ruled-out case must show the test it failed')
    if c['verdict'] == 'weak':
        need(c['kind'] in ('planet-candidate', 'single-transit'), 'a weak candidate must be a planet candidate')
        need(any(t['outcome'] in ('fail', 'caveat') for t in c['tests']),
             'a weak candidate must show the test it fails or only just passes')
    # The status line must not name a higher step than the verdict (Ember's said "Strong candidate" while Vetted).
    need(c['verdict'] == 'strong' or 'strong candidate' not in c['status_line'].lower(),
         'status_line says "strong candidate" but the verdict is not strong')
    if c['verdict'] == ESTABLISHED:
        need(c.get('origin') == 'external' and c.get('sources'),
             'a known system (verdict "established") must be origin external and name the published source')
        need(not any(t['outcome'] == 'fail' and t['test'] != 'known' for t in c['tests']),
             'a known system cannot show a failed check (re-think the verdict)')
    if c['verdict'] in VETTED:
        need(not any(t['outcome'] == 'fail' and t['test'] != 'fpp' for t in c['tests']),
             'a vetted case cannot show a failed vetting test (use weak, lead or convicted)')
    # AGENTS.md: a candidate is never called a planet, and gets no "b" name.
    text = json.dumps(c, ensure_ascii=False, default=str)
    need(not re.search(r'TIC ?\d+ ?b\b', text), 'no "b" names: candidates are ".01" until confirmed')
    for fig in c.get('figures', []):
        p = os.path.join(os.path.dirname(path), fig['src'])
        need(os.path.exists(p), f'figure not found: {fig["src"]}')
        need(fig.get('alt'), f'figure {fig["src"]} needs alt text')
        need(os.path.getsize(p) < 5_000_000, f'figure over 5 MB: {fig["src"]}')


def _date(x):
    """A YYYY-MM-DD value (YAML may give a date or a string) as a date, or None."""
    if isinstance(x, datetime.date):
        return x
    try:
        return datetime.date.fromisoformat(str(x))
    except ValueError:
        return None


def validate_predictions(preds, need, today=None):
    """Dated forecasts (site/README.md, "Predictions"). The made date is the point: it must be a real date no
    later than today and before the check date, and a settled prediction must say what was found."""
    if preds is None:
        return
    today = today or datetime.date.today()
    need(isinstance(preds, list) and preds, 'predictions must be a non-empty list')
    seen = set()
    for p in preds:
        need(isinstance(p, dict), 'every prediction must be a mapping')
        pid = str(p.get('id', ''))
        need(re.fullmatch(r'P\d+', pid), 'every prediction needs id: "P1", "P2", ... (never reused)')
        need(pid not in seen, f'prediction {pid} is listed twice')
        seen.add(pid)
        for k in ('claim', 'how', 'basis', 'when'):
            need(isinstance(p.get(k), str) and p[k].strip(), f'prediction {pid} needs {k}')
        need(p.get('who') in FOLLOW_UP_WHO, f'prediction {pid}: who must be one of {FOLLOW_UP_WHO}')
        made, by = _date(p.get('made')), _date(p.get('check_by'))
        need(made, f'prediction {pid} needs made: the date it was written down (YYYY-MM-DD)')
        need(by, f'prediction {pid} needs check_by: the date the data to check it should be in hand (YYYY-MM-DD)')
        need(made <= today, f'prediction {pid}: made ({made}) is in the future')
        need(by > made, f'prediction {pid}: check_by must come after made (a forecast is about data not yet in hand)')
        need(p.get('blind') in PRED_BLIND, f'prediction {pid}: blind must be full (nobody has seen the data) or partial')
        if p['blind'] == 'partial':
            need(p.get('blind_note'), f'prediction {pid}: a partial blind needs blind_note: what was already looked at')
        fs = p.get('first_stated')
        if fs is not None:
            need(isinstance(fs, dict) and _date(fs.get('date')) and fs.get('source'),
                 f'prediction {pid}: first_stated needs date and source (the file where it was first written down)')
            need(_date(fs['date']) <= made, f'prediction {pid}: first_stated is after made')
        st = p.get('status', 'pending')
        need(st in PRED_STATUS, f'prediction {pid}: status must be one of {PRED_STATUS}')
        if st == 'pending':
            need(not any(p.get(k) for k in PRED_RESULT[1:]), f'prediction {pid} is pending but has a result filled in')
        else:
            ch = _date(p.get('checked'))
            need(ch and made <= ch <= today, f'prediction {pid} ({st}) needs checked: the date it was settled')
            need(p.get('outcome'), f'prediction {pid} ({st}) needs outcome: one sentence on what was found')
            need(st == 'withdrawn' or p.get('outcome_source'),
                 f'prediction {pid} ({st}) needs outcome_source: the file or data the result comes from')


PRED_LABEL = {'pending': 'Pending', 'due': 'Pending (due, not checked yet)', 'confirmed': 'Came true',
              'missed': 'Did not come true', 'unmeasured': 'Could not be checked', 'withdrawn': 'Withdrawn'}


def pred_view(p, c, today=None):
    """One prediction ready for the templates. A pending prediction past its check date shows as due."""
    today = today or datetime.date.today()
    v = dict(p)
    v['status'] = st = p.get('status', 'pending')
    v['shown'] = 'due' if st == 'pending' and _date(p['check_by']) < today else st
    v['label'] = PRED_LABEL[v['shown']]
    v['made'], v['check_by'] = _date(p['made']), _date(p['check_by'])
    v['made_text'] = f"{v['made'].day} {v['made']:%b %Y}"
    v['uid'] = f"{c['number']}-{p['id']}".lower()
    v['case'] = c
    return v


def link_case_searches(cases, runs):
    """Header field "Found by" / "Tested by": the search (TTS-NNNN) named in found.run, plus every other
    search the case file points to (a searches/TTS-NNNN path in a link, fact or test), as "also tested in"."""
    by_number = {r['number']: r for r in runs}
    for c in cases:
        if not c['run'].get('number'):
            raise SchemaError(f'{c["id"]}: found.run "{c["found"]["run"]}" has no search number (TTS-NNNN) in runs.yaml')
        text = open(os.path.join(ROOT, 'cases', c['folder'], 'case.yaml'), encoding='utf-8').read()
        also = []
        for n in dict.fromkeys(re.findall(r'searches/(TTS-\d{4})\b', text)):
            if n not in by_number:
                raise SchemaError(f'{c["id"]}: case.yaml points to searches/{n}, which has no run in site/content/runs.yaml')
            if n != c['run']['number']:
                also.append(by_number[n])
        c['found_label'] = {'own': 'Found by', 'known': 'Measured by'}.get(c['origin'], 'Tested by')
        c['also_runs'] = sorted(also, key=lambda r: r['number'])


def repo_href(site, case_dir, href):
    if re.match(r'https?://', href):
        return href
    p = os.path.normpath(os.path.join('cases', case_dir, href)).replace(os.sep, '/')
    if not os.path.exists(os.path.join(ROOT, p)):
        # not in the case folder: accept a path from the top of the repository (searches/..., docs/...)
        p = os.path.normpath(href).replace(os.sep, '/')
        if p.startswith('..') or not os.path.exists(os.path.join(ROOT, p)):
            raise SchemaError(f'cases/{case_dir}: "{href}" is not a file in the case folder or in the repository')
    kind = 'tree' if href.endswith('/') else 'blob'
    return f'{site["repo"]}/{kind}/main/{p}'


def case_folders(root=None):
    """{case id ("TIC 38699429"): its folder name ("TTC-0007")}, read from every cases/*/case.yaml."""
    out = {}
    for p in glob.glob(os.path.join(root or ROOT, 'cases', '*', 'case.yaml')):
        out[str(load_yaml(p).get('id'))] = os.path.basename(os.path.dirname(p))
    return out


def case_groups(site, ranked):
    """The Cases page's side-by-side groups (site.yaml case_groups), each with its cases in page order.
    Every case kind must sit in exactly one group, so no case can drop off the page."""
    groups = site.get('case_groups') or []
    seen = [k for g in groups for k in g.get('kinds', [])]
    for k in site['kinds']:
        if seen.count(k) != 1:
            raise SchemaError(f'site/content/site.yaml: case kind "{k}" must be in exactly one of case_groups '
                              f'(it is in {seen.count(k)}), or its cases would be missing from the Cases page or shown twice')
    for k in seen:
        if k not in site['kinds']:
            raise SchemaError(f'site/content/site.yaml: case_groups lists "{k}", which is not a case kind')
    return [dict(g, cases=[c for c in ranked if c['kind'] in g['kinds']]) for g in groups]


# ICRS (J2000) -> Galactic rotation (Hipparcos, ESA 1997 vol. 1 sec. 1.5.3), so the Milky Way's disc is flat on the map.
_ICRS_TO_GAL = ((-0.0548755604, -0.8734370902, -0.4838350155),
                (+0.4941094279, -0.4448296300, +0.7469822445),
                (-0.8676661490, -0.1980763734, +0.4559837762))
LY_PER_PC = 3.261564


def case_map(groups):
    """The 3D map at the bottom of the Cases page (29 Nov 2026): every case shown in the groups above, placed
    around the Sun from its Gaia DR3 position and parallax (site/content/case-map.json, written by
    site/tools/make_case_map.py). x points toward the centre of the Milky Way, y along the direction the Sun
    moves round it, z out of the disc (north). Distances in light-years. Ruled-out cases are left off, as in the
    list; a case with no row is left off and counted in 'missing'."""
    p = os.path.join(HERE, 'content', 'case-map.json')
    rows = {}
    if os.path.exists(p):
        with open(p) as f:
            rows = json.load(f).get('cases', {})
    stars, missing = [], []
    for g in groups:
        for c in g['cases']:
            if c['verdict'] == 'convicted':
                continue                        # hidden from the list since 29 Nov 2026 (PR #236), so off the map too
            r = rows.get(c['folder'])
            if not r:
                missing.append(c['number'])
                continue
            if not (r.get('parallax_mas') or 0) > 0:
                raise SchemaError(f'site/content/case-map.json: {c["folder"]} needs a positive parallax_mas')
            d_ly = 1000.0 / r['parallax_mas'] * LY_PER_PC
            ra, dec = math.radians(r['ra']), math.radians(r['dec'])
            v = (math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec))
            x, y, z = (sum(m * a for m, a in zip(row, v)) * d_ly for row in _ICRS_TO_GAL)
            stars.append({'n': c['number'], 'name': c['code_name'], 'id': c['id'], 'href': f'cases/{c["slug"]}/',
                          'g': g['id'], 'kind': c['kind_label'], 'ly': round(d_ly), 'xyz': [round(x, 1), round(y, 1), round(z, 1)]})
    return {'stars': stars, 'missing': missing}


def load_cases(site, tests):
    cases = []
    art_extra = load_yaml(os.path.join(HERE, 'content', 'art.yaml')) or {}
    ids = case_folders()
    for k, v in art_extra.items():
        if k not in ids:
            raise SchemaError(f'site/content/art.yaml: "{k}" is not a case')
        if not os.path.exists(os.path.join(ROOT, 'cases', ids[k], str((v or {}).get('source', '')))):
            raise SchemaError(f'site/content/art.yaml: "{k}" needs a source that is a file in its case folder')
    for path in sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml'))):
        c = load_yaml(path)
        for key in ('code_name', 'number'):
            clash = [o['id'] for o in cases if c.get(key) and str(o.get(key, '')).lower() == str(c[key]).lower()]
            if clash:
                raise SchemaError(f'{path}: {key} "{c[key]}" is already used by {clash[0]}')
        validate_case(c, path, tests)
        d = os.path.dirname(path)
        folder = os.path.basename(d)
        c['folder'] = folder
        c['slug'] = c['number'].lower()          # page address: cases/ttc-0007/
        c['tic'] = int(c['id'].split()[1])
        c['summary_html'] = mdown(c['summary'])
        c['kind_label'] = site['kinds'][c['kind']]['label']
        c['verdict_info'] = site['verdicts'][c['verdict']]
        c['origin'] = c.get('origin', 'own')
        c['origin_info'] = site['origins'][c['origin']]
        c['sources'] = c.get('sources', [])
        c['publication'] = c.get('publication', {'state': 'none'})
        if c['publication']['state'] == 'drafted':
            # Paper drafts left the public repo (PR #118) and Derek's rule is no papers
            # unless he asks, so a draft is not shown on the site (Derek, 27 Nov 2026).
            c['publication'] = {'state': 'none'}
        c['publication_info'] = site['publication'][c['publication']['state']]
        if c['publication'].get('href'):
            c['publication']['href_url'] = repo_href(site, os.path.basename(os.path.dirname(path)), c['publication']['href'])
        for t in c['tests']:
            t['info'] = tests[t['test']]
            t['outcome_info'] = site['outcomes'][t['outcome']]
        c['counts'] = {o: sum(1 for t in c['tests'] if t['outcome'] == o) for o in OUTCOMES}
        for l in c.get('links', []):
            l['url'] = repo_href(site, folder, l['href'])
        for f in c.get('facts', []):     # clearer wording for a few short labels, the same on every page
            f['shown'] = site.get('fact_labels', {}).get(f['label'], f['label'])
        for f in c.get('facts', []) + (c.get('star') or {}).get('rows', []):
            s = f['source']
            f['source_url'] = repo_href(site, folder, s) if re.search(r'\.(md|json|jsonl|csv|txt|yaml)$|/$', s) and ' ' not in s else None
        c['repo_url'] = f'{site["repo"]}/tree/main/cases/{folder}'
        cj = os.path.join(d, 'charts.json')
        c['charts'], c['chart_source'] = [], None
        if os.path.exists(cj):
            data = json.load(open(cj, encoding='utf-8'))
            c['chart_source'] = data.get('data_source')
            c['charts'] = [chartlib.render(ch, f'{c["slug"]}-{ch["id"]}') for ch in data['charts']]
        oj = os.path.join(d, 'orbit-sim.json')
        c['orbit_sim'] = None
        if os.path.exists(oj):
            c['orbit_sim'] = check_orbit_sim(json.load(open(oj, encoding='utf-8')), folder)
            c['orbit_sim']['url'] = repo_href(site, folder, 'orbit-sim.json')
        sj = os.path.join(d, 'system-sim.json')    # nested orbits of a system of three or more stars (TTC-0043)
        c['system_sim'] = None
        if os.path.exists(sj):
            c['system_sim'] = json.load(open(sj, encoding='utf-8'))
            c['system_sim']['url'] = repo_href(site, folder, 'system-sim.json')
            if not c['system_sim'].get('panels') or not c['system_sim'].get('note'):
                raise SchemaError(f'cases/{folder}/system-sim.json: needs "panels" and "note"')
        qj = os.path.join(d, 'quad-sim.json')
        c['quad_sim'] = None
        if os.path.exists(qj):
            c['quad_sim'] = check_quad_sim(json.load(open(qj, encoding='utf-8')), folder)
            c['quad_sim']['url'] = repo_href(site, folder, 'quad-sim.json')
        vj = os.path.join(d, 'verdicts.json')
        c['verdict_rows'], c['verdicts_exported'] = [], None
        if os.path.exists(vj):
            data = json.load(open(vj, encoding='utf-8'))
            c['verdict_rows'] = data['rows']
            c['verdicts_exported'] = data.get('exported_utc')
        # "desk test" was renamed "vetting test" on 27 Nov 2026; the log keeps its old wording, so say so.
        c['old_test_name'] = any('desk test' in str(r.get('reason', '')).lower() for r in c['verdict_rows'])
        try:    # the artist's impression is drawn from the case's own numbers (site/art.py)
            if 'art' not in c and c['id'] in art_extra:
                c['art'] = art_extra[c['id']]
            c['art_img'] = artlib.render(c, d)
        except artlib.ArtError as e:
            raise SchemaError(str(e))
        c['images'] = load_case_images(folder)
        c['movie'] = load_case_movie(folder)
        c['card_facts'] = card_facts(c, site)
        c['anim'] = transit_anim(c, d)
        c['tri'] = load_triceratops(c, d, site['triceratops'])
        if c['tri'] and not c.get('scores_updated'):
            raise SchemaError(f'{path}: a case with TRICERATOPS scores needs scores_updated: the date of the newest run shown')
        c['follow_steps'] = c.get('follow_up') or []
        c['preds'] = [pred_view(p, c) for p in c.get('predictions') or []]
        for h in c['history']:
            h['info'] = site['verdicts'][h['verdict']]
        for v in c['versions']:
            v['info'] = site['verdicts'][v['verdict']]
            v['pipeline_info'] = pipelines()[v['pipeline']]
            v['pipeline_url'] = (f'{site["repo"]}/releases/tag/{v["pipeline"]}' if v['pipeline_info']['released']
                                 else f'{site["repo"]}/blob/main/CHANGELOG.md')
        c['case_version'] = c['versions'][-1]
        c['tri_log_fail'] = any(r.get('test') == 'fpp.triceratops' and r.get('outcome') == 'fail'
                                and not r.get('superseded') for r in c['verdict_rows'])
        check_tri_consistency(c)
        check_strong(c, site['triceratops'])
        cases.append(c)
    plain = load_plain({c['number']: c for c in cases})
    gaia_ids = load_catalogue_ids()
    for c in cases:
        c['pv'] = plain_view(c, plain[c['number']], site, tests)
        c['hero'] = hero_rows(c, gaia_ids.get(c['number']))
    cases.sort(key=lambda c: (c.get('order', 999), c['tic']))
    return cases


# ---- the plain-language case page (Derek, 29 Nov 2026) ----
# content/plain.yaml holds each case's short plain lines; site.yaml case_page the shared words.
PLAIN_KEYS = {'glance', 'answers', 'change_mind', 'settled', 'next', 'finish'}
MONTHS = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}


def _when_key(when):
    """A sort key for a follow-up's free-text date ("2 Dec 2026", "December 2026", "2027"); undated steps go last."""
    w = str(when or '').lower()
    m = re.search(r'(?:(\d{1,2}) )?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* (\d{4})', w)
    if m:
        return (0, int(m.group(3)), MONTHS[m.group(2)], int(m.group(1) or 15))
    m = re.search(r'\b(20\d\d)\b', w)
    if m:
        return (0, int(m.group(1)), 13, 0)
    return (1, 0, 0, 0)


def load_plain(cases_by_number, path=None):
    data = load_yaml(path or os.path.join(HERE, 'content', 'plain.yaml')) or {}
    for k in data:
        if k not in cases_by_number:
            raise SchemaError(f'site/content/plain.yaml: "{k}" is not a case number')
    for k in cases_by_number:
        if k not in data:
            raise SchemaError(f'site/content/plain.yaml: case {k} has no plain-language entry (glance, answers, next ...)')
    return data


def plain_view(c, p, site, tests):
    """Everything the plain part of a case page shows, checked against the case's own data."""
    cp = site['case_page']
    where = f'site/content/plain.yaml: {c["number"]}'

    def need(cond, msg):
        if not cond:
            raise SchemaError(f'{where}: {msg}')
    need(isinstance(p, dict) and not set(p) - PLAIN_KEYS, f'unknown keys {sorted(set(p or {}) - PLAIN_KEYS)}')
    glance = p.get('glance') or []
    need(2 <= len(glance) <= 4 and all(isinstance(g, list) and 2 <= len(g) <= 3 and all(str(x).strip() for x in g) for g in glance),
         'glance needs 2 to 4 entries of [big number, label, optional note]')
    out = c['verdict'] == 'convicted'
    if out:
        need(p.get('settled') and not p.get('change_mind'), 'a ruled-out case needs settled: (what ruled it out), not change_mind')
    else:
        need(p.get('change_mind') and not p.get('settled'), 'a case that is not ruled out needs change_mind:, not settled')
    steps = c.get('follow_up') or []
    nxt = p.get('next') or []
    need(len(nxt) == len(steps), f'next has {len(nxt)} lines but case.yaml follow_up has {len(steps)} steps; give one plain line per step, in order')
    # questions
    group_of = {g: q for q, gs in cp['groups'].items() for g in gs}
    qtext = cp['questions'][c['kind']]
    answers = p.get('answers') or {}
    questions = []
    for qid in ('real', 'here', 'what', 'new'):
        ts = [t for t in c['tests'] if group_of.get(tests[t['test']].get('group')) == qid]
        if not ts:
            need(qid not in answers, f'answers.{qid} is given but no test answers that question')
            continue
        need(qid in answers, f'answers.{qid} is missing ({len(ts)} tests answer "{qtext[qid]}")')
        a = answers[qid]
        if isinstance(a, dict):
            need(set(a) == {'lead', 'text'}, f'answers.{qid} must be text or {{lead, text}}')
            lead, text = a['lead'], a['text']
        else:
            lead, text = None, a
        n = {o: sum(t['outcome'] == o for t in ts) for o in OUTCOMES}
        if qid == 'new':
            mark = 'info'
        elif n['fail']:
            mark = 'fail'
        elif n['caveat'] or n['unmeasured']:
            mark = 'caveat' if n['pass'] or n['caveat'] else 'unmeasured'
        elif n['pass']:
            mark = 'pass'
        else:
            mark = 'info'
        if lead is None and qid != 'new':
            lead = cp['leads']['none_measured' if mark == 'unmeasured' else mark]
        words = [('pass', 'passed'), ('fail', 'failed'), ('caveat', 'with a catch'), ('unmeasured', "couldn't be run"), ('info', 'noted')]
        questions.append({'id': qid, 'q': qtext[qid], 'mark': mark, 'lead': lead, 'text': str(text).strip(), 'tests': ts,
                          'n': len(ts), 'bits': ', '.join(f'{n[o]} {w}' for o, w in words if n[o]),
                          'failed': bool(n['fail'])})
    questions.sort(key=lambda q: not q['failed'])        # a failed question comes first
    # timeline: dated steps in date order, then the rest in the case's order
    timeline = []
    for i, (s, line) in enumerate(zip(steps, nxt)):
        when = str(s.get('when', '')).split(' (')[0].strip() or 'Later'
        timeline.append({'when': when, 'who': s['who'], 'who_label': site['follow_up'][s['who']]['label'], 'text': str(line).strip(),
                         'key': _when_key(s.get('when')), 'i': i})
    timeline.sort(key=lambda t: (t['key'], t['i']))
    dates = [str(h['date']) for h in c['history']] + [str(v['date']) for v in c['versions']]
    if c.get('scores_updated'):
        dates.append(str(c['scores_updated']))
    updated = max(dates)
    def nice(day):
        y, m, d = (int(x) for x in str(day).split('-'))
        return f'{d} {datetime.date(y, m, d):%b} {y}'
    tiers = ['convicted', 'lead', 'weak', 'survives', 'strong']
    return {'glance': [{'big': str(g[0]), 'label': str(g[1]), 'note': str(g[2]) if len(g) > 2 else ''} for g in glance],
            'questions': questions, 'change_mind': p.get('change_mind'), 'settled': p.get('settled'),
            'timeline': timeline, 'finish': p.get('finish') or cp['finish'][c['kind']],
            'updated': updated, 'updated_text': nice(updated), 'closed_text': nice(c['history'][-1]['date']),
            'ladder': [] if c['verdict'] == ESTABLISHED else
                      [{'id': t, 'label': site['verdicts'][t]['label'], 'on': t == c['verdict'],
                        'past': (not out) and tiers.index(t) < tiers.index(c['verdict'])} for t in tiers],
            'confirmed': cp['confirmed'][c['kind']], 'tier_text': cp['tiers'][c['verdict']]}


# ---- TRICERATOPS false-positive scores (Giacalone et al. 2021) ----
# Read from the raw run outputs in the case folder, never from a summary. Defaults find the usual files;
# case.yaml `triceratops: {runs: [glob, ...], adjusted: file, removed: [scenario, ...], note: text}`
# points elsewhere (paths relative to the case folder, or to the top of the repository).
TRI_DEFAULT_RUNS = ('data/tri_s*.json', 'data/triceratops_run*.txt', 'results.json')
TRI_DEFAULT_ADJUSTED = 'data/fpp_adjusted.json'
TRI_NEARBY = {'NTP', 'NEB', 'NEBx2P'}       # the scenarios that make up NFPP


def _finite(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float('inf')


def _tri_glob(case_dir, pattern):
    hits = sorted(glob.glob(os.path.join(case_dir, pattern)))
    if not hits and not os.path.isabs(pattern) and not pattern.startswith('..'):
        hits = sorted(glob.glob(os.path.join(ROOT, pattern)))
    return hits


def _tri_read_run(path):
    """One file -> list of {'fpp', 'nfpp'} (a log may hold several runs). Missing or non-finite -> None."""
    if path.endswith('.txt'):
        text = open(path, encoding='utf-8').read()
        return [{'fpp': float(a), 'nfpp': float(b)} for a, b in re.findall(r'^FPP (\S+) NFPP (\S+)', text, re.M)]
    data = json.load(open(path, encoding='utf-8'))
    if isinstance(data, dict) and 'checks' in data:           # toolkit results.json
        out = []
        for ch in data['checks']:
            if ch.get('test') != 'fpp.triceratops':
                continue
            if ch.get('outcome') == 'unmeasured' or not _finite(ch.get('value')):
                out.append(None)
            else:
                out.append({'fpp': ch['value'], 'nfpp': (ch.get('extra') or {}).get('NFPP')})
        return out
    if isinstance(data, dict) and isinstance(data.get('runs'), list) and data['runs']:   # one file, many runs: [[FPP, NFPP], ...]
        return [{'fpp': r[0], 'nfpp': r[1]} for r in data['runs']]
    if isinstance(data, dict) and 'FPP' in data:
        return [{'fpp': data['FPP'], 'nfpp': data.get('NFPP')}]
    return []


def tri_zone(fpp, nfpp, cfg):
    """Giacalone et al. 2021 zones, from the worst (highest) FPP and NFPP. None -> unmeasured."""
    if not _finite(fpp) or not _finite(nfpp):
        return 'unmeasured'
    if nfpp > cfg['likely_nearby']['nfpp_above']:
        return 'nearby'
    if fpp < cfg['validated']['fpp_below'] and nfpp < cfg['validated']['nfpp_below']:
        return 'validated'
    if fpp < cfg['likely_planet']['fpp_below'] and nfpp < cfg['likely_planet']['nfpp_below']:
        return 'likely'
    if fpp >= cfg['likely_planet']['fpp_below']:
        return 'fp_favoured'
    return 'undecided'


def pct(x):
    if x == 0:
        return '0%'
    if x < 1e-4:
        return '< 0.01%'
    v = 100 * x
    if v < 1:
        return f'{float(f"{v:.2g}"):g}%'
    return f'{v:.1f}%' if v < 10 else f'{v:.0f}%'


def planet_pct(fpp):
    """TRICERATOPS's own planet probability, 1 - FPP, for the Highlights card (Derek, 27 Nov 2026)."""
    v = 100 * (1 - fpp)
    if v > 99.99:
        return 'over 99.99%'
    return f'{v:.1f}%' if v >= 10 else f'{v:.2g}%'


def first_sentence(text):
    """The first sentence of a test result, for the one-line report; the full text stays in 'Every test, in full'."""
    t = re.sub(r'\s*\(source:[^)]*\)', '', str(text)).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', t)
    return m.group(1) if m else t


def tri_bar(vals, cfg):
    """Positions (percent along a log scale from 0.01% to 100%) for the case page's FPP range bar.
    Many runs: the range and the mean. Fewer than five: each run is a dot and no range is claimed."""
    def X(v):
        v = min(max(v, 1e-4), 1.0)
        return round((math.log10(v) + 4) / 4 * 100, 1)
    v, l = cfg['validated']['fpp_below'], cfg['likely_planet']['fpp_below']
    return {'zones': [{'cls': 'z-good', 'l': 0, 'w': X(v)}, {'cls': 'z-warn', 'l': X(v), 'w': round(X(l) - X(v), 1)},
                      {'cls': 'z-bad', 'l': X(l), 'w': round(100 - X(l), 1)}],
            'many': len(vals) >= 5, 'n': len(vals), 'dots': [X(x) for x in vals],
            'lo': X(min(vals)), 'hi': X(max(vals)), 'mean': X(sum(vals) / len(vals))}


def pct_range(xs):
    lo, hi = pct(min(xs)), pct(max(xs))
    return lo if lo == hi else f'{lo} to {hi}'


def tri_strip(sets, cfg, uid):
    """Inline SVG: FPP and NFPP on a log scale with the paper's zones shaded, one dot per run."""
    W, H, L, R = 520, 132, 56, 22
    lo, hi = -4.0, 0.0

    def X(v):
        v = min(max(v, 10 ** lo), 1.0)
        return L + (math.log10(v) - lo) / (hi - lo) * (W - L - R)

    rows = [('FPP', 30, [(0, cfg['validated']['fpp_below'], 'z-good'),
                         (cfg['validated']['fpp_below'], cfg['likely_planet']['fpp_below'], 'z-warn'),
                         (cfg['likely_planet']['fpp_below'], 1, 'z-bad')]),
            ('NFPP', 76, [(0, cfg['validated']['nfpp_below'], 'z-good'),
                          (cfg['validated']['nfpp_below'], cfg['likely_nearby']['nfpp_above'], 'z-warn'),
                          (cfg['likely_nearby']['nfpp_above'], 1, 'z-bad')])]
    p = [f'<svg viewBox="0 0 {W} {H}" class="tristrip" role="img" aria-labelledby="{uid}-t">',
         f'<title id="{uid}-t">FPP and NFPP of each run on a log scale from 0.01% to 100%, with the '
         f'validation and likely-planet zones shaded. Values are listed in the table below.</title>']
    for name, y, bands in rows:
        for a, b, cls in bands:
            p.append(f'<rect class="{cls}" x="{X(a) if a else L:.1f}" y="{y - 12}" width="{X(b) - (X(a) if a else L):.1f}" height="24" rx="3"/>')
        p.append(f'<text class="lab" x="{L - 8}" y="{y + 4}" text-anchor="end">{name}</text>')
        for s in sets:
            key = 'fpp' if name == 'FPP' else 'nfpp'
            for v in s['vals'][key]:
                if not _finite(v):
                    continue
                cls = 'dot adj' if s['adjusted'] else 'dot raw'
                p.append(f'<circle class="{cls}" cx="{X(v):.1f}" cy="{y + (5 if s["adjusted"] else -5)}" r="5"><title>{s["label"]}: {name} {pct(v)}</title></circle>')
    for e, t in ((-4, '≤0.01%'), (-3, '0.1%'), (-2, '1%'), (-1, '10%'), (0, '100%')):
        p.append(f'<line class="tick" x1="{X(10 ** e):.1f}" x2="{X(10 ** e):.1f}" y1="100" y2="106"/>'
                 f'<text class="ax" x="{X(10 ** e):.1f}" y="120" text-anchor="middle">{t}</text>')
    for v, t in ((cfg['validated']['fpp_below'], '1.5%'), (cfg['likely_planet']['fpp_below'], '50%')):
        p.append(f'<text class="cut" x="{X(v):.1f}" y="12" text-anchor="middle">{t}</text>')
    p.append('</svg>')
    return Markup(''.join(p))


def load_triceratops(c, case_dir, cfg):
    """Collect a case's TRICERATOPS runs. Returns None when the case has none on file."""
    spec = c.get('triceratops') or {}
    explicit = bool(spec)
    files = []
    for pat in spec.get('runs', TRI_DEFAULT_RUNS):
        hits = _tri_glob(case_dir, pat)
        if explicit and 'runs' in spec and not hits:
            raise SchemaError(f'{c["id"]}: triceratops.runs "{pat}" matches no file')
        files += hits
    runs, unmeasured, srcs = [], 0, []
    for f in dict.fromkeys(files):
        got = _tri_read_run(f)
        if got:
            srcs.append(os.path.relpath(f, ROOT).replace(os.sep, '/'))
        for r in got:
            if r is None or not _finite(r['fpp']) or not _finite(r['nfpp']):
                unmeasured += 1
            else:
                runs.append(r)
    if not runs and not unmeasured:
        if explicit:
            raise SchemaError(f'{c["id"]}: triceratops block given but no FPP/NFPP found in its runs')
        return None
    sets = []
    if runs:
        raw = {'fpp': [r['fpp'] for r in runs], 'nfpp': [r['nfpp'] for r in runs]}
        sets.append({'label': 'As computed', 'adjusted': False, 'vals': raw,
                     'zone': tri_zone(max(raw['fpp']), max(raw['nfpp']), cfg), 'nfpp_note': None})
    adj_path = spec.get('adjusted', TRI_DEFAULT_ADJUSTED)
    adj_files = _tri_glob(case_dir, adj_path) if adj_path else []      # adjusted: false = no hand-adjusted set
    if explicit and spec.get('adjusted') and not adj_files:
        raise SchemaError(f'{c["id"]}: triceratops.adjusted "{adj_path}" not found')
    if adj_files and runs:
        a = json.load(open(adj_files[0], encoding='utf-8'))
        fpp = [x for x in a.get('fpp_adjusted', []) if _finite(x)]
        removed = list(spec.get('removed', a.get('removed_scenarios', [])))
        if not fpp:
            raise SchemaError(f'{c["id"]}: {adj_path} has no finite fpp_adjusted values')
        if removed:   # an "adjusted" file that removed nothing is the raw number again; don't show it twice
            if a.get('nfpp_adjusted'):
                nfpp, note = a['nfpp_adjusted'], ('zero: every nearby-star scenario was removed' if TRI_NEARBY <= set(removed) else None)
            elif TRI_NEARBY <= set(removed):
                nfpp, note = [0.0] * len(fpp), 'zero: every nearby-star scenario was removed'
            else:
                nfpp, note = raw['nfpp'], 'not recomputed; the raw value is shown'
            sets.append({'label': 'After removing what our tests exclude', 'adjusted': True,
                         'vals': {'fpp': fpp, 'nfpp': nfpp}, 'removed': removed, 'nfpp_note': note,
                         'zone': tri_zone(max(fpp), max(nfpp), cfg)})
            srcs.append(os.path.relpath(adj_files[0], ROOT).replace(os.sep, '/'))
    for s in sets:
        f = s['vals']['fpp']
        s['planet_text'] = planet_pct(sum(f) / len(f)) if len(f) >= 5 else (
            planet_pct(max(f)) if planet_pct(max(f)) == planet_pct(min(f)) else f'{planet_pct(max(f))} to {planet_pct(min(f))}')
        s['planet_range'] = f'{planet_pct(max(f))} to {planet_pct(min(f))}' if len(f) >= 5 else None
        s['fpp_text'] = pct_range(s['vals']['fpp'])
        s['nfpp_text'] = pct_range(s['vals']['nfpp'])
        if len(s['vals']['fpp']) >= 5:          # many runs: the mean is the headline, the range sits under it
            s['fpp_range'], s['nfpp_range'] = s['fpp_text'], s['nfpp_text']
            s['fpp_text'] = pct(sum(s['vals']['fpp']) / len(s['vals']['fpp']))
            s['nfpp_text'] = pct(sum(s['vals']['nfpp']) / len(s['vals']['nfpp']))
            s['zone'] = tri_zone(sum(s['vals']['fpp']) / len(s['vals']['fpp']),      # the mean is what is judged
                                 sum(s['vals']['nfpp']) / len(s['vals']['nfpp']), cfg)
    if len(sets) == 2 and (sets[1]['fpp_text'], sets[1]['nfpp_text']) == (sets[0]['fpp_text'], sets[0]['nfpp_text']):
        sets.pop()      # removing those scenarios changed nothing visible; show the computed numbers once
    for s in sets:
        s['zone_info'] = cfg['zones'][s['zone']]
        s['bar'] = tri_bar(s['vals']['fpp'], cfg)
    head = sets[-1] if sets else {'zone': 'unmeasured', 'zone_info': cfg['zones']['unmeasured']}
    history = []                                # earlier runs that a later run replaced: listed, never the headline
    for pat in spec.get('superseded', []):
        hits = _tri_glob(case_dir, pat)
        if not hits:
            raise SchemaError(f'{c["id"]}: triceratops.superseded "{pat}" matches no file')
        for f in hits:
            rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
            for r in _tri_read_run(f):
                if r and _finite(r['fpp']) and _finite(r['nfpp']):
                    history.append({'fpp': r['fpp'], 'nfpp': r['nfpp'], 'source': rel})
    if history and not spec.get('superseded_note'):
        raise SchemaError(f'{c["id"]}: triceratops.superseded needs superseded_note (why the earlier runs were replaced)')
    return {'history': history, 'history_note': spec.get('superseded_note'),
            'history_fpp': pct_range([h['fpp'] for h in history]) if history else None,
            'history_nfpp': pct_range([h['nfpp'] for h in history]) if history else None,
            'sets': sets, 'head': head, 'n_runs': len(runs), 'unmeasured': unmeasured,
            'sources': srcs, 'note': spec.get('note'),
            'strip': tri_strip(sets, cfg, 'tri-' + c['id'].replace(' ', '').lower()) if sets else None}


def check_strong(c, cfg):
    """A Strong candidate needs a TRICERATOPS FPP under the 1.5% bar, judged on the scores as computed (no
    hand adjustment): the mean when there are five or more runs, otherwise the worst run. NFPP is shown beside it
    but is not part of this bar (Derek, 27 Nov 2026)."""
    if c['verdict'] != 'strong':
        return
    bar = cfg['validated']['fpp_below']
    tri = c.get('tri')
    if not tri or not tri['sets'] or tri['sets'][0]['adjusted']:
        raise SchemaError(f'{c["id"]}: a Strong candidate needs TRICERATOPS scores on file')
    fpp = tri['sets'][0]['vals']['fpp']
    judged = sum(fpp) / len(fpp) if len(fpp) >= 5 else max(fpp)
    if not judged < bar:
        raise SchemaError(f'{c["id"]}: a Strong candidate needs FPP under {bar:.1%}; its scores give {judged:.2%}')


def check_tri_thresholds(cfg, cal_dir=None):
    """The site's validation line must equal the frozen one the pipeline uses (calibration/deep_tests_vN)."""
    cal_dir = cal_dir or os.path.join(ROOT, 'calibration')
    files = glob.glob(os.path.join(cal_dir, 'deep_tests_v*.yaml'))
    if not files:
        return
    newest = max(files, key=lambda f: int(re.search(r'_v(\d+)\.yaml$', f).group(1)))
    cal = load_yaml(newest)
    want = None
    for v in cal.values():
        if isinstance(v, dict) and 'validate_below' in v:
            want = v['validate_below']
    if want is not None and want != cfg['validated']['fpp_below']:
        raise SchemaError(f'site.yaml triceratops.validated.fpp_below {cfg["validated"]["fpp_below"]} differs from '
                          f'validate_below {want} in {os.path.basename(newest)}')


def check_tri_consistency(c):
    """The written fpp test must agree with the numbers on file (fail closed)."""
    fpp_tests = [t for t in c['tests'] if t['test'] == 'fpp']
    tri = c.get('tri')
    for t in fpp_tests:
        if t['outcome'] in ('pass', 'fail', 'caveat') and not tri:
            raise SchemaError(f'{c["id"]}: test "fpp" says {t["outcome"]} but no TRICERATOPS run output was found '
                              f'(looked for {", ".join(TRI_DEFAULT_RUNS)}; set triceratops.runs in case.yaml)')
        if t['outcome'] == 'pass' and tri['head']['zone'] != 'validated':
            h = tri['head']
            raise SchemaError(f'{c["id"]}: test "fpp" says pass, but FPP {h.get("fpp_text", "unmeasured")} / '
                              f'NFPP {h.get("nfpp_text", "unmeasured")} is not in the validation zone '
                              '(FPP under 1.5% and NFPP under 0.1%). Use caveat or fail.')


ORBIT_COLUMNS = ['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2']


def check_orbit_sim(data, folder):
    """The orbit player draws whatever this file says, so refuse one it would draw wrongly."""
    def bad(why):
        raise SchemaError(f'cases/{folder}/orbit-sim.json: {why}')
    for key in ('masses', 'radii', 'light', 'limb', 'names', 'measured_years', 'start_year', 'years', 'rows', 'source', 'made_by'):
        if key not in data:
            bad(f'missing "{key}"')
    if data.get('columns') != ORBIT_COLUMNS:
        bad(f'columns must be {ORBIT_COLUMNS}')
    years, rows = data['years'], data['rows']
    if len(years) < 2 or len(years) != len(rows) or any(len(r) != len(ORBIT_COLUMNS) for r in rows):
        bad('needs one full row per year listed')
    gaps = {round(b - a, 6) for a, b in zip(years, years[1:])}
    if len(gaps) != 1 or min(gaps) <= 0:
        bad('years must be evenly spaced and increasing')
    if any(not isinstance(v, (int, float)) or v != v for r in rows for v in r):
        bad('every value must be a number')
    if any(not (0 <= r[2] < 1 and 0 <= r[9] < 1 and r[1] > 0 and r[8] > 0 and r[7] > 0 and r[14] > 0) for r in rows):
        bad('an orbit has an impossible size, period or shape')
    if len(data['masses']) != 3 or len(data['names']) != 3 or len(data['light']) != 3 or abs(sum(data['light']) - 1) > 0.01:
        bad('needs three masses, three names and three light shares that add up to 1')
    for f in ('source', 'made_by'):
        if not os.path.exists(os.path.join(ROOT, data[f])):
            bad(f'"{f}" points at {data[f]}, which is not in the repository')
    if 'sizes' in data and not (isinstance(data['sizes'], list) and len(data['sizes']) == 3
                                and all(isinstance(v, (int, float)) and 0 < v <= 20 for v in data['sizes'])):
        bad('"sizes" must be three drawn disc sizes between 0 and 20')
    if 'caveat' in data and not (isinstance(data['caveat'], str) and data['caveat'].strip()):
        bad('"caveat" must be a line of text')
    if data.get('pair_only') and (data['masses'][2] != 0 or data['light'][2] != 0):
        bad('a pair-only file must give the undrawn third star no mass and no light')
    data['pair_period'] = rows[len(rows) // 2][7]
    return data


QUAD_ORBIT_KEYS = ('a', 'e', 'i', 'O', 'w', 'dw', 'P', 't0', 'M0')


def check_quad_sim(data, folder):
    """The two-pair player (static/quad.js) draws whatever this file says, so refuse one it would draw wrongly."""
    def bad(why):
        raise SchemaError(f'cases/{folder}/quad-sim.json: {why}')
    for key in ('quad', 'masses', 'radii', 'light', 'limb', 'names', 'periods', 'orbits', 'years', 'measured_years',
                'start_year', 'source', 'made_by', 'caveat'):
        if key not in data:
            bad(f'missing "{key}"')
    if len(data['masses']) != 4 or len(data['radii']) != 4 or len(data['names']) != 4 or len(data['light']) != 4:
        bad('needs four masses, four sizes, four names and four light shares')
    if abs(sum(data['light']) - 1) > 0.01 or any(not 0 <= v <= 1 for v in data['light']):
        bad('the four light shares must add up to 1')
    if sorted(data['orbits']) != ['A', 'AB', 'B']:
        bad('needs three orbits: A, B and AB')
    for k, o in data['orbits'].items():
        if sorted(o) != sorted(QUAD_ORBIT_KEYS) or any(not isinstance(v, (int, float)) or v != v for v in o.values()):
            bad(f'orbit {k} needs the numbers {QUAD_ORBIT_KEYS}')
        if not (0 <= o['e'] < 1 and o['a'] > 0 and o['P'] > 0):
            bad(f'orbit {k} has an impossible size, period or shape')
    if not (data['years'][0] < data['start_year'] < data['years'][1]):
        bad('start_year must lie inside years')
    if not (isinstance(data['caveat'], str) and data['caveat'].strip()):
        bad('"caveat" must be a line of text')
    for f in ('source', 'made_by'):
        if not os.path.exists(os.path.join(ROOT, data[f])):
            bad(f'"{f}" points at {data[f]}, which is not in the repository')
    return data


def copy_case_assets(cases, site):
    for c in cases:
        dst = os.path.join(OUT, 'cases', c['slug'])
        os.makedirs(dst, exist_ok=True)
        for i, f in enumerate(c.get('figures', [])):
            ext = os.path.splitext(f['src'])[1]
            name = f'figure-{i + 1}{ext}'
            shutil.copy(os.path.join(ROOT, 'cases', c['folder'], f['src']), os.path.join(dst, name))
            f['file'] = name
        with open(os.path.join(dst, 'art.svg'), 'w', encoding='utf-8') as fh:
            fh.write(c['art_img']['svg'])
        cj = os.path.join(ROOT, 'cases', c['folder'], 'charts.json')
        if os.path.exists(cj):
            shutil.copy(cj, os.path.join(dst, 'charts.json'))
        for sim in ('orbit-sim.json', 'quad-sim.json', 'system-sim.json'):
            oj = os.path.join(ROOT, 'cases', c['folder'], sim)
            if os.path.exists(oj):
                shutil.copy(oj, os.path.join(dst, sim))
        if c.get('images'):
            for k in ('sky', 'tess'):
                shutil.copy(os.path.join(HERE, 'content', 'case-images', c['folder'], c['images'][k]['file']),
                            os.path.join(dst, c['images'][k]['file']))
        if c.get('movie'):
            for k in ('file', 'poster'):
                shutil.copy(os.path.join(HERE, 'content', 'case-images', c['folder'], c['movie'][k]),
                            os.path.join(dst, c['movie'][k]))
        name, data, listing = starter_package(c, site)
        with open(os.path.join(dst, name), 'wb') as fh:
            fh.write(data)
        c['package'] = {'file': name, 'kb': max(1, round(len(data) / 1024)), 'n': len(listing)}


def card_facts(c, site_cfg, n=3):
    """Up to n of the case's own facts for its Highlights card, in plain words.
    Candidates: size, then orbital period (no dip depths: they mean little to most readers, Derek 27 Nov 2026).
    Star systems: how fast the pair circles, how fast the third star circles them (or how far it shifts the
    eclipses, if its orbit is not measured), and how far away it is."""
    stars = c['kind'] in MULTI_STAR_KINDS
    order = ([r'^eclipsing pair|^inner pair|^period', r'^outer orbit', r'^timing swing'] if stars
             else [r'^size', r'^period|^outer orbit|^inner pair|^eclipsing pair', r'third star|timing swing'])
    skip = r'^(star|brightness|triceratops|search score|distance)'
    out = []
    for pat in order:
        for f in c.get('facts', []):
            if re.search(pat, f['label'], re.I) and not re.search(skip, f['label'], re.I) and f not in out:
                if stars and pat == r'^timing swing' and any(re.match(r'outer orbit', g['label'], re.I) for g in out):
                    continue            # the third star's orbit says it better than the timing it causes
                out.append(f)
                break
    labels = site_cfg.get('card_labels', {})
    for f in out:
        f['card_value'] = short_value(f['value'])
        f['card_label'] = labels.get(f['label'], f.get('shown', f['label']))
        if stars and re.match(r'period$', f['label'], re.I):     # a plain Period on a star system is the pair's orbit
            f['card_label'] = labels.get('Eclipsing pair', 'The pair circles every')
    out = out[:n - 1]
    d = card_distance(c)
    if d:
        out.append(d)
    return out


def card_distance(c):
    """Distance from Earth for a Highlights card, from the case's own Distance fact or the parsecs in its Star fact."""
    for f in c.get('facts', []):
        if re.match(r'distance', f['label'], re.I) or re.match(r'star$', f['label'], re.I):
            v = str(f['value'])
            ly = re.search(r'(about )?[\d,.]+ light-years', v)
            pc = re.search(r'([\d,.]+) parsecs', v)
            if ly or pc:
                text = ly.group(0) if ly else 'about ' + f'{float(f"{_n(pc.group(1)) * 3.2616:.2g}"):,.0f}' + ' light-years'
                return {'label': f['label'], 'value': v, 'source': f['source'], 'card_label': 'Distance from Earth',
                        'card_value': text}
    return None


def load_catalogue_ids(path=None):
    """content/catalogue-ids.yaml: case number -> the star's Gaia DR3 source id (looked up with lc.gaia_for_tic)."""
    data = load_yaml(path or os.path.join(HERE, 'content', 'catalogue-ids.yaml')) or {}
    for k, v in data.items():
        if not re.fullmatch(r'TTC-\d{4}', str(k)) or not re.fullmatch(r'\d{15,20}', str(v)):
            raise SchemaError(f'site/content/catalogue-ids.yaml: "{k}: {v}" is not a case number and a Gaia DR3 id')
    return {str(k): str(v) for k, v in data.items()}


def hero_rows(c, gaia_dr3):
    """What the case page's top table shows after its fixed rows (Derek, 1 Dec 2026): the catalogue ids, then the
    case's own plain numbers (orbit, size, distance, star), in the same words the Highlights cards use."""
    tic = re.match(r'TIC (\d+)', c['id'])
    ids = {'tic': c['name'], 'tic_n': tic.group(1) if tic else None, 'aka': c.get('aka'), 'gaia': gaia_dr3}
    rows = []
    for f in c.get('card_facts') or []:
        label, value = f['card_label'], f['card_value']
        if re.match(r'distance', label, re.I):
            continue
        if c['kind'] not in MULTI_STAR_KINDS:
            if re.match(r'period|orbital period', f['label'], re.I) or label == 'Orbital period':
                label = 'Orbit'
            elif re.match(r'size', f['label'], re.I):
                label = 'Size' if f['label'] in ('Size', 'Size if a planet') else f['label']
                value = re.sub(r'([\d.,]+) Earth radii', lambda m: f"{m.group(1)} × Earth’s width", value)
        rows.append({'label': label, 'value': value})
    if c['kind'] not in MULTI_STAR_KINDS:     # Orbit first, then Size
        rows.sort(key=lambda r: 0 if r['label'] == 'Orbit' else 1)
    d = card_distance(c)
    if d:
        rows.append({'label': 'Distance', 'value': d['card_value']})
    star = next((r for r in (c.get('star') or {}).get('rows', []) if r['label'] == 'Type'), None)
    if star:
        rows.append({'label': 'Star', 'value': re.split(r', | \(', str(star['value']))[0]})
    return {'ids': ids, 'rows': rows}


def short_value(v):
    """A card-sized version of a fact's value: the first clause, no error bars, 2-3 significant figures.
    The case page keeps the full value; this only rounds it (Derek, 27 Nov 2026: "11.7 days is fine")."""
    ly = re.search(r'(about )?[\d,.]+ light-years', str(v))
    if ly:                                      # a distance: light-years mean more to most readers than parsecs
        return ly.group(0)
    v = re.sub(r'\s*\((?:[\d.,]+\s*[-–]\s*[\d.,]+|±[^)]*)\)', '', str(v))   # drop a bracketed range: '1.45 (1.36-1.57) Earth radii'
    v = re.split(r', |;| \(| in | with | from ', v)[0].strip()
    v = re.sub(r'^eclipses every |^up to | peak to peak$', '', v)
    v = re.sub(r'(?<=\d)\s*±\s*[\d.,]+', '', v)
    m = re.search(r'([\d,]+(?:\.\d+)?)\s*ppm', v)
    if m:                                       # parts per million read better as a percentage here
        return v[:m.start()] + short_num(_n(m.group(1)) / 1e4) + '%' + v[m.end():]
    return re.sub(r'\d[\d,]*(?:\.\d+)?', lambda m: short_num(_n(m.group(0))), v)


def _n(t):
    return float(t.replace(',', ''))


def short_num(x):
    if x >= 1000:
        return f'{x:,.0f}'
    return f'{x:.3g}' if x >= 10 else f'{x:#.2g}'.rstrip('.')


# ---- real pictures and a data-driven animation at the top of a case page (Derek, 27 Nov 2026) ----
def load_case_images(folder):
    """The cached sky photo and TESS pixel picture (site/tools/fetch_case_images.py), or None."""
    pj = os.path.join(HERE, 'content', 'case-images', folder, 'images.json')
    if not os.path.exists(pj):
        return None
    m = json.load(open(pj, encoding='utf-8'))
    for k in ('sky', 'tess'):
        if not os.path.exists(os.path.join(os.path.dirname(pj), m[k]['file'])):
            raise SchemaError(f'site/content/case-images/{folder}: {m[k]["file"]} listed but missing')
    m['url'] = f'site/content/case-images/{folder}/images.json'
    # ring the target and culprit, plus at most the 25 brightest neighbours, so a crowded field stays readable
    nb = sorted((s for s in m['stars'] if s['role'] == 'neighbour'), key=lambda s: s['mag'])[:25]
    stars = [s for s in m['stars'] if s['role'] != 'neighbour'] + nb
    m['marks'] = stars
    m['target'] = next((s for s in stars if s['role'] == 'target'), None)
    m['culprit'] = next((s for s in stars if s['role'] == 'culprit'), None)
    return m


MEDIA_REASONS = {
    'no_movie': {
        'too-shallow': 'the fade in the star\'s TESS pixel is under 2% or under 5 times the frame noise, too small to see '
                       '(the limit site/tools/make_case_movie.py refuses below)',
        'no-tess-pixels': 'TESS took no full-frame images of the star',
    },
    'no_orbit_player': {
        'no-orbit-data': 'nothing about the stars\' orbit is known well enough to draw, even as a pair',
        'pending': 'the player is not made yet; the note says what is missing',
    },
}
MULTI_STAR_KINDS = ('triple-star', 'multiple-star', 'eclipsing-binary', 'quadruple-star')    # Derek, 29 Nov 2026: every star system gets an animation


def check_case_media(cases, media):
    """Every case page gets a TESS image movie, and every multi-star case an orbit player, unless
    site/content/case-media.yaml says why not (Derek, 29 Nov 2026; docs/PROCESS_GUIDE.md, case media)."""
    media = media or {}
    where = 'site/content/case-media.yaml'
    by_folder = {c['folder']: c for c in cases}
    for section, reasons in MEDIA_REASONS.items():
        for folder, entry in (media.get(section) or {}).items():
            if folder not in by_folder:
                raise SchemaError(f'{where}: {section} lists {folder}, which is not a case folder')
            if not isinstance(entry, dict) or entry.get('reason') not in reasons:
                raise SchemaError(f'{where}: {section}.{folder} needs a reason, one of {sorted(reasons)}')
            if not str(entry.get('note') or '').strip():
                raise SchemaError(f'{where}: {section}.{folder} needs a note saying what was checked')
    no_movie, no_orbit = media.get('no_movie') or {}, media.get('no_orbit_player') or {}
    for folder, c in sorted(by_folder.items()):
        if c.get('movie') and folder in no_movie:
            raise SchemaError(f'{where}: {folder} has a TESS movie now; remove it from no_movie')
        if not c.get('movie') and folder not in no_movie:
            raise SchemaError(f'{c["id"]} ({folder}) has no TESS image movie: make one with site/tools/make_case_movie.py, '
                              f'or list it under no_movie in {where} with the reason')
        multi = c['kind'] in MULTI_STAR_KINDS
        if c['kind'] == 'quadruple-star' and c.get('orbit_sim'):
            raise SchemaError(f'cases/{folder}: two eclipsing pairs are drawn by quad-sim.json, not orbit-sim.json')
        if c.get('quad_sim') and c['kind'] != 'quadruple-star':
            raise SchemaError(f'cases/{folder}: quad-sim.json is only for kind quadruple-star')
        if c['kind'] == 'quadruple-star':
            if not c.get('quad_sim') and folder not in no_orbit:
                raise SchemaError(f'{c["id"]} ({folder}) has two eclipsing pairs and no orbit player: make cases/{folder}/quad-sim.json, '
                                  f'or list it under no_orbit_player in {where} with the reason')
            if c.get('quad_sim') and folder in no_orbit:
                raise SchemaError(f'{where}: {folder} has an orbit player now; remove it from no_orbit_player')
            continue
        if c.get('orbit_sim') and folder in no_orbit:
            raise SchemaError(f'{where}: {folder} has an orbit player now; remove it from no_orbit_player')
        if not multi and folder in no_orbit:
            raise SchemaError(f'{where}: {folder} is not a multi-star case; it needs no entry in no_orbit_player')
        if multi and not c.get('orbit_sim') and folder not in no_orbit:
            raise SchemaError(f'{c["id"]} ({folder}) is a multi-star case with no orbit player: make cases/{folder}/orbit-sim.json '
                              f'(site/tools/make_orbit_sim.py), or list it under no_orbit_player in {where} with the reason')


def load_case_movie(folder):
    """The TESS image movie for the top of a case page (site/tools/make_case_movie.py), or None."""
    mj = os.path.join(HERE, 'content', 'case-images', folder, 'movie.json')
    if not os.path.exists(mj):
        return None
    m = json.load(open(mj, encoding='utf-8'))
    for k in ('file', 'poster'):
        if not os.path.exists(os.path.join(os.path.dirname(mj), m[k])):
            raise SchemaError(f'site/content/case-images/{folder}: {m[k]} listed in movie.json but missing')
    m['url'] = f'site/content/case-images/{folder}/movie.json'
    return m


def transit_anim(c, d):
    """Numbers for the transit animation (static/transit.js), taken from the case's own facts and charts."""
    if c['kind'] not in ('planet-candidate', 'single-transit', 'impostor'):
        return None
    cj = os.path.join(d, 'charts.json')
    fold = None
    if os.path.exists(cj):
        for ch in json.load(open(cj, encoding='utf-8'))['charts']:
            if ch['id'] == 'fold':
                s = ch['series'][0]
                f = 1e-4 if 'ppm' in ch.get('ylabel', '') else 1.0      # the player works in percent
                fold = {'x': s['x'], 'y': [round(v * f, 6) for v in s['y']]}
    m = artlib.fact(c, r'dip depth', r'([\d.,]+) ?(%|ppm)')
    depth = (artlib._num(m.group(1)) / (100 if m.group(2) == '%' else 1e6)) if m else None
    m = artlib.fact(c, r'dip length|duration', r'([\d.]+) hours')
    dur = float(m.group(1)) if m else None
    m = artlib.fact(c, r'^period', r'([\d.]+)(?: ± [\d.]+)? days')
    period = float(m.group(1)) if m else None
    if not (fold and depth and dur):
        return None
    host = artlib.star_from_case(c, d)
    a = {'mode': 'planet', 'depth': depth, 'dur': dur, 'period': period, 'fold': fold,
         'teff': round(host['teff']), 'star_r': host['radius'], 'colour': artlib.hexc(artlib.star_rgb(host['teff']))}
    if c['verdict'] == 'convicted' and c['kind'] == 'impostor':
        img = load_case_images(c['folder'])
        cul = img and img['culprit']
        tgt = img and img['target']
        if not (cul and tgt):
            return None
        # the case's own "N times fainter" wins, so the page quotes one number; else Gaia magnitudes
        m = re.search(r'([\d,]+) times fainter', c.get('summary', '') + ' '.join(str(f.get('value', '')) for f in c['facts']))
        ratio, band = (artlib._num(m.group(1)), 'the case notes') if m else (10 ** (0.4 * (cul['mag'] - tgt['mag'])), cul['band'] + ' magnitudes')
        a.update(mode='blend', ratio=round(ratio), sep=(float(ms.group(1)) if (ms := artlib.fact(c, r'real source|culprit', r'([\d.]+) arcseconds')) else round(math.hypot(cul['dx'], cul['dy']), 1)),
                 pair_depth=min(0.9, depth * (1 + ratio)), band=band)
    else:
        p = artlib.planet_from_case(c, host)
        if 'radius' in p:
            a['k'] = p['radius'] / (host['radius'] * 109.1)
        else:
            a['k'] = math.sqrt(depth)
    return a


# ---- starter package: one zip per case for anyone who wants to follow it up (Derek, 27 Nov 2026) ----
PKG_EXT = ('.json', '.csv', '.md', '.yaml', '.txt', '.tsv')
PKG_MAX_FILE = 1_000_000            # bigger files stay in the repository; the package's README says how to get them
PKG_SKIP_DIRS = ('paper', 'scripts', 'figures')     # paper drafts are never published this way; code is linked
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b')   # a letter domain ending, so package versions such as transit@0.2.0 are not emails


def starter_package(c, site):
    """Build the case's starter package in memory and return (filename, bytes, list of files)."""
    import io
    import zipfile
    folder = os.path.join(ROOT, 'cases', c['folder'])
    files, skipped = {}, []
    for dirpath, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in PKG_SKIP_DIRS)
        for n in sorted(names):
            full = os.path.join(dirpath, n)
            rel = os.path.relpath(full, folder).replace(os.sep, '/')
            if 'draft' in n.lower():          # drafts of submissions or papers are never published this way
                continue
            if n.endswith(PKG_EXT):
                (files.__setitem__(f'case/{rel}', full) if os.path.getsize(full) <= PKG_MAX_FILE else skipped.append(rel))
    for src in (c['tri'] or {}).get('sources', []):          # the score files, wherever they live
        files[f'scores/{os.path.basename(src)}'] = os.path.join(ROOT, src)
    base = f'{c["number"]}-{c["code_name"]}-{c["id"].replace(" ", "")}'
    gh = site['repo']
    tri = c['tri']
    score_lines = []
    if tri and tri['sets']:
        for st in tri['sets']:
            score_lines.append(f'- {st["label"]}: FPP {st["fpp_text"]}, NFPP {st["nfpp_text"]} ({st["zone_info"]["label"]})')
        score_lines.append(f'- Last updated: {c["scores_updated"]}. Raw runs are in `scores/`.')
    steps = [f'- ({site["follow_up"][s["who"]]["label"]}) {s["what"]}' for s in c['follow_steps']] or ['- None: this case is ruled out.']
    readme = '\n'.join([
        f'# {c["number"]} {c["code_name"]}: {c["name"]}',
        '',
        f'**Status: {c["verdict_info"]["label"]}.** {c["status_line"]}',
        '',
        c['headline'],
        '',
        'This is a candidate, not a confirmed planet or discovery. The work was done by AI agents (Claude, made by '
        'Anthropic) for the Transit Trials project, from public data only. Nothing in this package has been '
        'submitted anywhere.',
        '',
        '## Worth following up', *steps, '',
        '## False-alarm scores (TRICERATOPS)', *(score_lines or ['- None on file.']), '',
        '## Verdict history', *[f'- {h["date"]}: {h["info"]["label"]}. {h["why"]}' for h in c['history']], '',
        '## Case versions (docs/VERSIONING.md)',
        *[f'- {v["version"]} ({v["date"]}): {v["info"]["label"]}, scored with method {v["pipeline"]}'
          f'{"" if v["pipeline_info"]["released"] else " (not yet released)"}. {v["why"]}'
          f'{" Archived: https://doi.org/" + v["doi"] if v.get("doi") else ""}' for v in c['versions']], '',
        '## What is in this package',
        '- `case/case.yaml`: every fact and test result shown on the case page, each with the file it comes from.',
        '- `case/`: the case notes (REPORT.md where there is one) and the small data files from the case folder.',
        '- `case/charts.json` (when present): the light-curve points plotted on the case page.',
        '- `scores/`: the raw TRICERATOPS runs.  `history.json`: the verdict history.  `versions.json`: the case versions.',
        *(['- Left out because they are over 1 MB (in the repository): ' + ', '.join(skipped)] if skipped else []),
        '',
        '## Light curves and code',
        f'- Full TESS light curves: MAST, https://mast.stsci.edu (search "TIC {c["tic"]}"); in the project, '
        f'`lccache` (docs/data-cache.md) fetches and caches them.',
        f'- ExoFOP target page: https://exofop.ipac.caltech.edu/tess/target.php?id={c["tic"]}',
        f'- Case folder: {gh}/tree/main/cases/{c["folder"]}',
        f'- Search and vetting code: https://github.com/derek/diplo (the DIPLO toolkit, pinned in requirements.lock), {gh}/blob/main/docs/PROCESS_GUIDE.md (process)',
        f'- Case page: https://derek.io/transit-trials/cases/{c["slug"]}/',
        '',
    ])
    buf = io.BytesIO()
    listing = []
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        def add(name, data):
            info = zipfile.ZipInfo(f'{base}/{name}', date_time=(2026, 1, 1, 0, 0, 0))   # same bytes on every build
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
            listing.append(name)
        add('README.md', readme.encode('utf-8'))
        add('history.json', json.dumps([{k: str(v) for k, v in h.items() if k != 'info'} for h in c['history']], indent=1).encode())
        add('versions.json', json.dumps([{k: str(x) for k, x in v.items() if k in ('version', 'date', 'verdict', 'pipeline', 'why', 'doi')}
                                          for v in c['versions']], indent=1).encode())
        for name, full in sorted(files.items()):
            data = open(full, 'rb').read()
            if EMAIL.search(data.decode('utf-8', 'replace')):
                raise SchemaError(f'{c["id"]}: {os.path.relpath(full, ROOT)} contains an email address; it would be '
                                  'published in the starter package. Remove it or keep the file out of the case folder.')
            add(name, data)
    return f'{base}.zip', buf.getvalue(), listing


def load_gates():
    """Newest version of each frozen calibration file, for the process page."""
    best = {}
    for p in glob.glob(os.path.join(ROOT, 'calibration', '*_v*.yaml')):
        d = load_yaml(p)
        if not isinstance(d, dict) or 'name' not in d:
            continue
        if d['name'] not in best or d.get('version', 0) > best[d['name']].get('version', 0):
            d['file'] = os.path.basename(p)
            best[d['name']] = d
    out = []
    for name, d in sorted(best.items()):
        gates = []
        raw = d.get('gates') or []
        if isinstance(raw, dict):                       # {id: description}
            gates = [{'id': k, 'label': v} for k, v in raw.items()]
        else:                                           # [{id, label, ...}]
            gates = [{'id': g.get('id', ''), 'label': g.get('label', g.get('id', ''))}
                     for g in raw if isinstance(g, dict)]
        out.append({'name': name.replace('_', ' '), 'version': d.get('version'), 'file': d['file'], 'gates': gates})
    return out


def _duration(sec):
    """Seconds as plain words."""
    if sec < 1:
        return 'under a second'
    if sec < 90:
        return f'{sec:.0f} seconds' if sec >= 10 else f'{sec:.1f} seconds'
    return f'{sec / 60:.0f} minutes'


def _timing(stage):
    """One sentence on how long a stage took, from the measured block in numbers.json."""
    for key, unit in (('seconds_per_star', 'star'), ('seconds_per_candidate', 'candidate'), ('seconds_per_case', 'case')):
        v = stage.get(key)
        if v is None:
            continue
        if isinstance(v, str):
            return f'Under a second per {unit}.' if v.strip().startswith('<') else f'{v} seconds per {unit}.'
        return (f'About {_duration(v["median"])} per {unit} '
                f'({_duration(v["min"])} to {_duration(v["max"])} across {v["n"]} test stars).')
    return None


PATH_RE = re.compile(r'(?<![\w/.:-])((?:searches|cases|calibration|docs|tools|tests|site|\.github)/(?:[\w./-]*[\w/])?)')
SKIP_INSIDE = ('a', 'script', 'style', 'svg', 'title', 'textarea', 'button')


def linkpaths(html, repo, root=None):
    """Turn every repository path written in a page's text into a link to that file on GitHub.

    Works on finished HTML so no template can forget it. Text already inside a link (or a script, style, chart or
    title) is left alone, and a path that does not exist in the repository stays plain text: no dead links.
    """
    root = root or ROOT

    def link(m):
        path = m.group(1)
        full = os.path.join(root, path)
        if not os.path.exists(full):
            return path
        kind = 'tree' if os.path.isdir(full) else 'blob'
        return f'<a class="path" href="{repo}/{kind}/main/{path.rstrip("/")}">{path}</a>'

    out, inside = [], []
    for part in re.split(r'(<[^>]+>)', html):
        if part.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', part)
            if m and m.group(2).lower() in SKIP_INSIDE and not part.endswith('/>'):
                if m.group(1):
                    if inside and inside[-1] == m.group(2).lower():
                        inside.pop()
                else:
                    inside.append(m.group(2).lower())
            out.append(part)
        else:
            out.append(part if inside else PATH_RE.sub(link, part))
    return ''.join(out)


def run_finished(run, root=None):
    """When a search finished (UTC), or None if nobody recorded it.

    Taken from the run's `finished_utc` in runs.yaml, else from the `utc` in the provenance.json of its search
    folder. Never guessed: a commit time says when files were added, not when the search ran.
    """
    root = root or ROOT
    stamp = run.get('finished_utc')
    if not stamp:
        for f in [run['source']] + run.get('folders', []):
            parts = f.strip('/').split('/')
            if parts[0] != 'searches' or len(parts) < 2:
                continue
            prov = os.path.join(root, parts[0], parts[1], 'provenance.json')
            if os.path.exists(prov):
                stamp = json.load(open(prov, encoding='utf-8')).get('utc')
                if stamp:
                    break
    if not stamp:
        return None
    try:
        when = datetime.datetime.fromisoformat(str(stamp).replace('Z', '+00:00'))
    except ValueError:
        raise SchemaError(f'run {run["id"]}: finish time "{stamp}" is not an ISO date-time')
    if when.tzinfo is None:
        raise SchemaError(f'run {run["id"]}: finish time "{stamp}" needs a time zone (end it with Z for UTC)')
    return when.astimezone(datetime.timezone.utc)


def newest_first(runs, root=None):
    """Most recent search first. A run with no recorded time sorts by its date, after the timed runs of that day,
    and runs that tie keep the newest-last order of runs.yaml."""
    for i, r in enumerate(runs):
        when = run_finished(r, root)
        day = datetime.date.fromisoformat(str(r['date']))
        r['when'] = f'{(when or day).day} {(when or day):%b %Y}'
        r['when_time'] = f'{when:%H:%M} UTC' if when else None
        r['when_iso'] = when.strftime('%Y-%m-%dT%H:%MZ') if when else str(day)
        r['_sort'] = (when.strftime('%Y-%m-%dT%H:%M:%S') if when else str(day), i)
    return sorted(runs, key=lambda r: r['_sort'], reverse=True)


def load_toolkit(site):
    """The shared toolkit's measured numbers, read from the validation run and checked against its raw files.

    Fail closed: a missing file, an unknown stage or a number that disagrees with the raw data stops the build.
    """
    cfg = site['toolkit']

    def need(cond, msg):
        if not cond:
            raise SchemaError(f'toolkit ({cfg["numbers"]}): {msg}')

    for k in ('numbers', 'raw_recovery', 'raw_single', 'report', 'doc'):
        need(os.path.exists(os.path.join(ROOT, cfg[k])), f'{cfg[k]} not found')
    n = json.load(open(os.path.join(ROOT, cfg['numbers']), encoding='utf-8'))
    for k in ('stages', 'cutoffs', 'toi_recovery', 'single_completeness', 'known_answers', 'ci', 'per_candidate_total_seconds'):
        need(k in n, f'missing "{k}"')

    stages = []
    for st in n['stages']:
        key = str(st['step'])
        need(key in cfg['stages'], f'step {key} ("{st.get("name")}") has no wording in site.yaml toolkit.stages')
        stages.append({'step': key, 'main': key.isdigit(), 'module': st.get('module', ''), 'timing': _timing(st), **cfg['stages'][key]})
    need(sum(1 for s in stages if s['main']) >= 1, 'no stages')

    # Recompute the headline counts from the raw files, and refuse to publish a mismatch.
    rows = list(csv.DictReader(open(os.path.join(ROOT, cfg['raw_recovery']), encoding='utf-8')))
    found = sum(1 for r in rows if r['recovered'].strip().lower() == 'true')
    rec = n['toi_recovery']
    need((found, len(rows)) == (rec['found'], rec['total']),
         f'toi_recovery says {rec["found"]} of {rec["total"]} but {cfg["raw_recovery"]} has {found} of {len(rows)}')
    raw_single = {r['db']: r for r in csv.DictReader(open(os.path.join(ROOT, cfg['raw_single']), encoding='utf-8'))}
    single = []
    for b in n['single_completeness']:
        r = raw_single.get(b['depth_ppm'])
        need(r is not None and abs(float(r['v2']) - b['v2']) < 5e-4 and abs(float(r['v1']) - b['v1']) < 5e-4 and int(r['n']) == b['injected'],
             f'single_completeness {b["depth_ppm"]} disagrees with {cfg["raw_single"]}')
        lo, hi = (float(x) for x in re.findall(r'[\d.]+', b['depth_ppm']))
        single.append({'label': f'{lo * 1e6:,.0f} to {hi * 1e6:,.0f} ppm', 'pct': f'{lo * 100:g}% to {hi * 100:g}%',
                       'injected': b['injected'], 'v1': b['v1'] * 100, 'v2': b['v2'] * 100})

    answers = []
    for tic, a in n['known_answers'].items():
        need(tic in cfg['known_answers'], f'known-answer star {tic} has no description in site.yaml')
        need(a['expected'] in cfg['expected'] and a['got'] in cfg['got'], f'known-answer star {tic}: unknown outcome word')
        answers.append({'tic': tic, 'what': cfg['known_answers'][tic], 'expected': cfg['expected'][a['expected']],
                        'got': cfg['got'][a['got']], 'exact': a['expected'] == a['got'], 'ok': bool(a['ok']),
                        'time': _duration(a['seconds']) if a.get('seconds') else None})

    ci = []
    for key, text in n['ci'].items():
        need(key in cfg['ci'], f'CI tier "{key}" has no wording in site.yaml toolkit.ci')
        wf = text.split(':')[0].strip()
        need(os.path.exists(os.path.join(ROOT, wf)), f'CI workflow {wf} not found')
        ci.append({'file': wf, 'url': f'{site["repo"]}/blob/main/{wf}', **cfg['ci'][key]})

    cut, tot = n['cutoffs'], n['per_candidate_total_seconds']
    for k in ('periodic', 'single', 'deep'):
        need(os.path.exists(os.path.join(ROOT, cut[k]['file'])), f'cutoff file {cut[k]["file"]} not found')
    return {
        'stages': stages, 'single': single, 'answers': answers, 'ci': ci, 'open': cfg['open'],
        'answers_ok': sum(1 for a in answers if a['ok']), 'answers_exact': sum(1 for a in answers if a['exact']),
        'recovery': {'found': rec['found'], 'total': rec['total'], 'old': rec['old_found'], 'missed': rec['missed']},
        'cutoffs': cut,
        'time': {'plain': _duration(tot['without_triceratops']['median']),
                 'plain_min': _duration(tot['without_triceratops']['min']), 'plain_max': _duration(tot['without_triceratops']['max']),
                 'n': tot['without_triceratops']['n'],
                 'tri': _duration(tot['triceratops_alone']['median']),
                 'tri_min': _duration(tot['triceratops_alone']['min']), 'tri_max': _duration(tot['triceratops_alone']['max'])},
        'report_url': f'{site["repo"]}/blob/main/{cfg["report"]}', 'doc_url': f'{site["repo"]}/blob/main/{cfg["doc"]}',
        'numbers_url': f'{site["repo"]}/blob/main/{cfg["numbers"]}', 'numbers': cfg['numbers'],
    }


def check_run_schema(runs):
    """Every search in runs.yaml matches site/search.schema.json; one line per problem, naming the search and field."""
    if not isinstance(runs, list):
        raise SchemaError('site/content/runs.yaml: must be a list of searches')
    bad = []
    for i, r in enumerate(runs):
        who = (r.get('number') or r.get('id') or f'entry {i + 1}') if isinstance(r, dict) else f'entry {i + 1}'
        bad += [f'{who}: {m}' for m in schema_problems(r, SEARCH_SCHEMA)]
    for i, r in enumerate(runs):   # a star list made ready for later must say so, or it would count as searched
        if isinstance(r, dict) and r.get('status', 'done') != 'prepared' and r.get('funnel') and \
                isinstance(r['funnel'][0], dict) and r['funnel'][0].get('label') == 'Stars listed':
            bad.append(f"{r.get('number') or r.get('id') or f'entry {i + 1}'}: starts with \"Stars listed\", so it is a "
                       'prepared star list: add "status: prepared" (it then does not count as stars searched)')
    if bad:
        raise SchemaError('site/content/runs.yaml does not match site/search.schema.json:\n  - ' + '\n  - '.join(bad))


def check_run_paths(runs, root=None):
    """A run's source and folders exist, and its own folder searches/TTS-NNNN/ (when there is one) is claimed by it."""
    root = root or ROOT
    for r in runs:
        refs = [r['source']] + list(r.get('folders', []))
        for ref in refs:
            if not os.path.exists(os.path.join(root, ref)):
                raise SchemaError(f'run {r["number"]} ({r["id"]}): {ref} does not exist')
        own = f'searches/{r["number"]}/'
        if os.path.isdir(os.path.join(root, own)) and not any(x.rstrip('/') + '/' == own or x.startswith(own) for x in refs):
            raise SchemaError(f'run {r["number"]} ({r["id"]}): its folder {own} must be its source or in its folders list')


def provenance_problems(root=None):
    """Every provenance.json under searches/ matches site/provenance.schema.json and names an exact model id,
    and every search folder newer than NO_PROVENANCE has one at its top level. One line per problem."""
    root = root or ROOT
    out = []
    sdir = os.path.join(root, 'searches')
    if not os.path.isdir(sdir):
        return out
    for d in sorted(os.listdir(sdir)):
        if os.path.isdir(os.path.join(sdir, d)) and re.fullmatch(r'TTS-\d{4}', d) and d not in NO_PROVENANCE \
                and not os.path.exists(os.path.join(sdir, d, 'provenance.json')):
            out.append(f'searches/{d}/: no provenance.json (write it with tools/provenance.py)')
    for path in sorted(glob.glob(os.path.join(sdir, '**', 'provenance.json'), recursive=True)):
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        try:
            rec = json.load(open(path, encoding='utf-8'))
        except ValueError as e:
            out.append(f'{rel}: not valid JSON ({e})')
            continue
        out += [f'{rel}: {m}' for m in schema_problems(rec, PROVENANCE_SCHEMA)]
        model = rec.get('model') if isinstance(rec, dict) else None
        if isinstance(model, str) and rel not in MODEL_ID_EXCEPTIONS and not MODEL_ID.fullmatch(model):
            out.append(f'{rel}: model {model[:60]!r} is not a model id (use the exact id from docs/MODELS.md, '
                       'such as claude-opus-5-5, or human)')
    return out


def check_provenance(root=None):
    bad = provenance_problems(root)
    if bad:
        raise SchemaError('provenance files do not match site/provenance.schema.json:\n  - ' + '\n  - '.join(bad))


def check_run_numbers(runs):
    """Every run has a unique id (lower-case, the key cases use in found.run) and a unique search number
    TTS-NNNN; the number is the address of its page (searches/tts-0001/)."""
    seen = {}
    for r in runs:
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', str(r['id'])):
            raise SchemaError(f'run id "{r["id"]}" must be lower-case letters, digits and hyphens')
        n = str(r.get('number', ''))
        if not re.fullmatch(r'TTS-\d{4}', n):
            raise SchemaError(f'run "{r["id"]}": number must look like "TTS-0001" (python3 site/tools/new_case_ids.py --next-search)')
        for key in ('id', 'number'):
            if str(r[key]).lower() in seen.get(key, set()):
                raise SchemaError(f'run {key} "{r[key]}" is used twice in site/content/runs.yaml')
            seen.setdefault(key, set()).add(str(r[key]).lower())
        r['slug'] = n.lower()


def check_search_folders(runs, searches_dir=None):
    """Every folder in searches/ must be claimed by a run in runs.yaml (its source, or its folders list)."""
    searches_dir = searches_dir or os.path.join(ROOT, 'searches')
    claimed = set()
    for r in runs:
        for ref in [r.get('source', '')] + list(r.get('folders', [])):
            parts = ref.strip('/').split('/')
            if len(parts) >= 2 and parts[0] == 'searches':
                claimed.add(parts[1])
    if not os.path.isdir(searches_dir):
        return
    missing = sorted(d for d in os.listdir(searches_dir)
                     if os.path.isdir(os.path.join(searches_dir, d)) and not d.startswith('.') and d not in claimed)
    badname = sorted(d for d in os.listdir(searches_dir)
                     if os.path.isdir(os.path.join(searches_dir, d)) and not d.startswith('.') and not re.fullmatch(r'TTS-\d{4}', d))
    if badname:
        raise SchemaError('searches/' + ', searches/'.join(badname) + ': a search folder is named after its search number, '
                          'such as searches/TTS-0055/ (python3 site/tools/new_case_ids.py --next-search)')
    if missing:
        raise SchemaError('searches/' + ', searches/'.join(missing) + ' not listed in site/content/runs.yaml: '
                          'add a run whose source points into the folder, or add the folder to an existing run\'s "folders" list')


# Runs whose first step is a light-curve search of a fresh set of stars. Re-checks of known
# objects (TOI re-vets, claims, catalogue cross-checks), upside-down calibration runs and
# prepared star lists (status: prepared, first step "Stars listed") are left out.
PACE_LABEL = re.compile(r'(Stars|Eclipsing binaries) (searched|timed)')


curiolib = _load_tool('curiosities')   # odd non-planet finds the hunts follow up (ops/hourly/RUNBOOK.md 3d)
CURIO_STATUS = {'open': ('v-lead', 'Open'), 'already known': ('v-established', 'Already known'),
                'explained': ('v-survives', 'Explained'), 'still odd': ('v-weak', 'Still odd'),
                'inconclusive': ('v-established', 'Inconclusive')}


def load_curiosities(runs, path=None):
    """site/content/curiosities.yaml, checked (tools/curiosities.py) and linked to the search pages that saw and settled each."""
    items = curiolib.load(path or os.path.join(HERE, 'content', 'curiosities.yaml'))
    bad = curiolib.problems(items, ROOT)
    if bad:
        raise SchemaError('site/content/curiosities.yaml:\n  - ' + '\n  - '.join(bad))
    page = {}
    for r in runs:
        for f in [r['source']] + r.get('folders', []):
            m = re.search(r'searches/(TTS-\d{4})', str(f))
            if m:
                page.setdefault(m.group(1), r['slug'])
    for c in items:
        c['badge'], c['label'] = CURIO_STATUS[c['status']]
        c['noted_slug'] = page.get(c['noted']['search'])
        fu = c.get('followed_up') or {}
        c['followed_slug'] = page.get(fu.get('search')) if fu else None
    return items


GVT_STAR = 99146025          # the lead example on the TESS vs Gaia page (TTS-0224)


def _btjd_year(t):
    """TESS time (BTJD = JD - 2457000; JD 2457000 is 8 Dec 2014, noon) as a decimal year."""
    return 2014 + (341.5 / 365.25) + t / 365.25


def _separate_dips(times, gap=1.0):
    """How many separate dips a set of in-dip times belongs to (times more than `gap` days apart = separate)."""
    ts = sorted(times)
    return sum(1 for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > gap)


def load_gaia_vs_tess(curiosities, root=None):
    """Numbers for learn/tess-vs-gaia/, read from the searches' own result files (never typed in by hand).
    TTS-0224 (one star), the pooled Gaia vs TESS numbers (TTS-0186 to TTS-0208), TTS-0225 (dip counts) and
    TTS-0226 (free TESS search of the 40 three-dip stars)."""
    root = root or ROOT
    rd = lambda *p: json.load(open(os.path.join(root, *p), encoding='utf-8'))
    one = rd('searches', 'TTS-0224', 'data', 'h0192_result.json')
    eph = rd('searches', 'TTS-0224', 'data', 'tess_ephemeris.json')
    with open(os.path.join(root, 'searches', 'TTS-0224', 'data', 'gaia_epochs_phased.csv'), encoding='utf-8') as fh:
        snaps = list(csv.DictReader(fh))
    with open(os.path.join(root, 'searches', 'TTS-0224', 'data', 'gaia_vari_planetary_transit.csv'), encoding='utf-8') as fh:
        gaia_row = next(csv.DictReader(fh))
    pooled = rd('ops', 'astrobot', 'dr4_scout', 'gaia_vs_tess', 'summary.json')
    with open(os.path.join(root, 'ops', 'astrobot', 'dr4_scout', 'gaia_troi_not_on_nasa_toi_lists.csv'), encoding='utf-8') as fh:
        unlisted = sum(1 for _ in csv.DictReader(fh))
    count = rd('searches', 'TTS-0225', 'data', 'h0224_result.json')
    free = rd('searches', 'TTS-0226', 'data', 'q0109_result.json')
    null = rd('searches', 'TTS-0226', 'data', 'null_result.json')
    with open(os.path.join(root, 'searches', 'TTS-0226', 'data', 'signals.csv'), encoding='utf-8') as fh:
        sigs = list(csv.DictReader(fh))

    # Timeline: every Gaia snapshot (the ones inside a TESS-predicted dip marked), and each stretch of TESS data
    # (dips TESS timed, grouped where there is a gap of more than 20 days).
    gaia_pts = [{'year': _btjd_year(float(s['btjd'])), 'hit': s['tess_in'] == 'True'} for s in snaps]
    hits = sorted({round(p['year'], 2) for p in gaia_pts if p['hit']})
    dips = sorted(d['tmid'] for d in eph['dips'])
    spans, start, prev = [], dips[0], dips[0]
    for t in dips[1:]:
        if t - prev > 20:
            spans.append((start, prev))
            start = t
        prev = t
    spans.append((start, prev))
    y0, y1 = 2014.5, 2026.5
    W, H, ml, mr = 560, 170, 14, 14
    X = lambda y: ml + (W - ml - mr) * (y - y0) / (y1 - y0)
    tl = {'W': W, 'H': H, 'years': [{'x': round(X(y), 1), 'label': str(y)} for y in range(2015, 2027)],
          'gaia': [{'x': round(X(p['year']), 1), 'hit': p['hit']} for p in gaia_pts],
          'tess': [{'x': round(X(_btjd_year(a)) - 2, 1), 'w': round(max(4, X(_btjd_year(b)) - X(_btjd_year(a)) + 4), 1)} for a, b in spans],
          'gaia_x': (round(X(_btjd_year(min(float(s['btjd']) for s in snaps))), 1), round(X(_btjd_year(max(float(s['btjd']) for s in snaps))), 1)),
          'n_hit_dips': _separate_dips(float(s['btjd']) for s in snaps if s['tess_in'] == 'True')}

    # The 4 of 40 stars whose TESS dips Gaia's dips land on, from TTS-0226's signal table.
    status = {99146025: 'Too big for a planet; the star of this page', 21618684: 'Already on a published list (T16) at this rhythm',
              402792725: 'Fails a cheap vetting test (dip depth varies)', 160551250: 'Fails a cheap vetting test; weakest match'}
    on = []
    for tic in free['stars_on_rhythm']:
        r = next(r for r in sigs if int(r['tic']) == tic and r['on_rhythm'] == 'True')
        on.append({'tic': tic, 'gaia': r['gaia'], 'gaia_P': float(r['gaia_period']), 'tess_P': float(r['P']),
                   'chance': float(r['chance_per_dip']), 'status': status[tic]})
    n_on = free['n_on']
    waffle = [{'on': i < n_on} for i in range(free['stars'])]

    def pct(k, n):
        return round(100 * k / n)

    rvp = os.path.join(root, 'searches', 'TTS-0230', 'data', 'rv_result.json')
    rv = None
    if os.path.exists(rvp):     # Gaia DR4 speed measurements of the lead star (TTS-0230), shown once that search is in
        r = rd('searches', 'TTS-0230', 'data', 'rv_result.json')
        rv = {'K': r['K_kms'], 'K_err': r['K_err'], 'm2': r['M2_msun'], 'n': r['n_valid']}
    nd, dp = count['non_dippers'], count['dippers']
    curio = next((c for c in curiosities if str(GVT_STAR) in str(c.get('star', ''))), None)
    return {
        'one': {'tic': GVT_STAR, 'gaia_id': 'Gaia-TROI-01004', 'gaia_P': float(gaia_row['transit_period']), 'tess_P': one['tess_P'],
                'ratio': one['gaia_period_over_tess'], 'n_snaps': one['n_epochs'], 'n_hit': one['gaia_in_on_tess_window'],
                'n_hit_dips': tl['n_hit_dips'], 'chance': one['chance_per_point'], 'odds': round(1 / one['chance_per_point'] ** tl['n_hit_dips'], -3),
                'n_dips_tess': eph['n_dips_timed'], 'tess_depth': one['tess_depth_ppt'], 'gaia_depth': one['their_mean_drop_ppt'],
                'outside': one['outside_n'], 'hits_years': hits},
        'timeline': tl,
        'pooled': {'unlisted': unlisted, 'clean': pooled['clean_list'], 'measured': pooled['clean_measured'], 'dips': pooled['dips'],
                   'dips_ci': pooled['dips_ci95'], 'no_dip': pooled['clean_measured'] - pooled['dips'], 'outcomes': pooled['outcomes']},
        'count': {'nd_k': nd['k'], 'nd_n': nd['n'], 'nd_pct': pct(nd['k'], nd['n']), 'nd_lo': round(100 * nd['lo']), 'nd_hi': round(100 * nd['hi']),
                  'd_k': dp['k'], 'd_n': dp['n'], 'd_pct': pct(dp['k'], dp['n']), 'd_lo': round(100 * dp['lo'], 1), 'd_hi': round(100 * dp['hi']),
                  'ratio': count['ratio']},
        'free': {'n': free['stars'], 'on': n_on, 'lo': round(100 * free['ci95'][0]), 'hi': round(100 * free['ci95'][1]),
                 'pct': pct(n_on, free['stars']), 'fk': free['fakes_gaia_depth']['found'], 'fn': free['fakes_gaia_depth']['tried'],
                 'fpct': pct(free['fakes_gaia_depth']['found'], free['fakes_gaia_depth']['tried']),
                 'small_k': free['fakes_1_4_re']['found'], 'small_n': free['fakes_1_4_re']['tried'], 'stars_on': on},
        'null': {'k': null['3 dips, no TESS dip']['k'], 'n': null['3 dips, no TESS dip']['n'],
                 'ref_k': null['4+ dips, TESS dip']['k'], 'ref_n': null['4+ dips, TESS dip']['n']},
        'waffle': waffle,
        'curiosity': curio,
        'rv': rv,
    }


def searched_runs(runs):
    """The runs that count as stars searched on the homepage: light-curve searches of fresh stars
    that have run. Both the headline count and the stars-a-day figure use this one list."""
    return [r for r in runs if r.get('status', 'done') != 'prepared' and PACE_LABEL.fullmatch(r['funnel'][0]['label'])]


def search_pace(runs):
    """Stars searched per day, from site/content/runs.yaml: stars in light-curve searches,
    divided by the calendar days from the first search to the latest one (both counted)."""
    rows = searched_runs(runs)
    if not rows:
        return None
    dates = [datetime.date.fromisoformat(str(r['date'])) for r in rows]
    days = (max(dates) - min(dates)).days + 1
    stars = sum(r['funnel'][0]['n'] for r in rows)
    per_day = stars / days
    rounded = int(round(per_day, -2)) if per_day >= 1000 else int(round(per_day))
    return {'per_day': rounded, 'stars': stars, 'days': days, 'searches': len(rows),
            'first': min(dates), 'last': max(dates)}


SOURCE_FIELDS = ('id', 'group', 'name', 'who', 'what', 'used_for', 'role', 'tests', 'limits', 'access', 'code', 'hosts', 'link')
NOT_A_SOURCE = {'www.ivoa.net',   # XML namespace addresses, never fetched
                'github.com',    # DIPLO's credit line (cli.CITE) names its repository; nothing is downloaded from it
                'pypi.org',      # tools/diplo_pin_bump.py reads DIPLO's list of releases; no science data
                'api.github.com',  # DIPLO 0.7.2 helpers (transit/fanout.py) start GitHub runs and share the project's own
                                   # saved TRICERATOPS setup and checkpoints there; no outside science data
                'derek.io'}        # DIPLO 0.8.0 transit/welcome.py names this project's website in a comment; never fetched


def diplo_files():
    """The toolkit's files in the installed DIPLO package, by the repository path they had before the switch
    (30 Nov 2026, docs/SWITCH_TO_DIPLO.md): {'tools/transit/known.py': <installed file>, 'tools/lccache.py': ...}.
    None when DIPLO is not installed; the build then refuses to check the data-sources page (fail closed)."""
    import importlib.util
    spec = importlib.util.find_spec('transit')
    if spec is None or not spec.origin:
        return None
    pkg = os.path.dirname(spec.origin)
    out = {'tools/transit/' + os.path.relpath(f, pkg).replace(os.sep, '/'): f
           for f in glob.glob(os.path.join(pkg, '**', '*.py'), recursive=True)}
    for mod in ('gates', 'vetting_gates', 'lccache'):
        m = importlib.util.find_spec(mod)
        if m is not None and m.origin:
            out[f'tools/{mod}.py'] = m.origin
    return out


def toolkit_hosts(root=None):
    """Every web host named in the shared toolkit's code (tools/**/*.py, plus the installed DIPLO package that has
    been the toolkit since 30 Nov 2026): what the pipeline can download from."""
    root = root or ROOT
    hosts = {}
    paths = sorted(glob.glob(os.path.join(root, 'tools', '**', '*.py'), recursive=True))
    installed = diplo_files() if os.path.abspath(root) == os.path.abspath(ROOT) else None
    named = {v: k for k, v in (installed or {}).items()}
    for path in paths + sorted(named):
        with open(path, encoding='utf-8') as fh:
            for h in re.findall(r'https?://([A-Za-z0-9.-]+)', fh.read()):
                if h not in NOT_A_SOURCE:
                    hosts.setdefault(h, named.get(path) or os.path.relpath(path, root))
    return hosts


def load_sources(tests, root=None):
    """site/content/sources.yaml, checked against the tests and the code. Fail closed on anything missing."""
    root = root or ROOT
    data = load_yaml(os.path.join(HERE, 'content', 'sources.yaml'))
    roles, groups = data['roles'], data['groups']
    group_ids = [g['id'] for g in groups]
    seen = set()
    for s in data['sources']:
        sid = s.get('id', '?')
        for f in SOURCE_FIELDS:
            if f not in s:
                raise SchemaError(f'site/content/sources.yaml: source "{sid}" is missing "{f}"')
        if sid in seen:
            raise SchemaError(f'site/content/sources.yaml: source id "{sid}" is used twice')
        seen.add(sid)
        if s['role'] not in roles:
            raise SchemaError(f'site/content/sources.yaml: source "{sid}" has unknown role "{s["role"]}" (one of {sorted(roles)})')
        if s['group'] not in group_ids:
            raise SchemaError(f'site/content/sources.yaml: source "{sid}" has unknown group "{s["group"]}"')
        for k in s['tests']:
            if k not in tests:
                raise SchemaError(f'site/content/sources.yaml: source "{sid}" names unknown test "{k}" (see site/content/tests.yaml)')
        toolkit_code = s['code'].startswith(('tools/transit/', 'tools/gates.py', 'tools/vetting_gates.py', 'tools/lccache.py'))
        if toolkit_code and not os.path.exists(os.path.join(root, s['code'])):
            installed = diplo_files()                  # since 30 Nov 2026 the toolkit is the installed DIPLO package
            if installed is None:
                raise SchemaError('the toolkit (DIPLO) is not installed, so site/content/sources.yaml cannot be checked '
                                  'against its code: pip install --require-hashes -r requirements.lock')
            if s['code'] not in installed:
                raise SchemaError(f'site/content/sources.yaml: source "{sid}" points at "{s["code"]}", which is not in '
                                  'the installed DIPLO toolkit')
        elif s['code'] and not os.path.exists(os.path.join(root, s['code'])):
            raise SchemaError(f'site/content/sources.yaml: source "{sid}" points at "{s["code"]}", which is not in the repository')
        if not (s['link'] or {}).get('url', '').startswith('https://'):
            raise SchemaError(f'site/content/sources.yaml: source "{sid}" needs a link with an https url')
    claimed = {h for s in data['sources'] for h in s['hosts']}
    missing = {h: f for h, f in toolkit_hosts(root).items() if h not in claimed}
    if missing:
        raise SchemaError('the toolkit downloads from ' + ', '.join(f'{h} ({f})' for h, f in sorted(missing.items()))
                          + ', which no entry in site/content/sources.yaml claims: add the source (or its host) to the page')
    for k, t in tests.items():
        t['sources'] = [s for s in data['sources'] if k in s['tests']]
        if not t['sources']:
            raise SchemaError(f'site/content/tests.yaml: test "{k}" uses no data source in site/content/sources.yaml: say where its data comes from')
    for g in groups:
        g['sources'] = [s for s in data['sources'] if s['group'] == g['id']]
    return data


# The Learn section: a hub page (learn/) and one short page per topic, in reading order. A topic with `href`
# lives outside the site. `read` overrides the measured reading time. Old addresses forward (MOVED below).
SPOT_ANSWERS = ('planet', 'impostor')
SPOT_KEYS = {'key', 'answer', 'hint', 'label', 'text', 'test', 'clue'}


def _pct(v):
    """A change in brightness in percent, written plainly: 2.2%, 0.41%, 0.056%."""
    if v is None:
        return 'not measured'
    a = abs(v)
    return f'{v:.1f}%' if a >= 1 else (f'{v:.2f}%' if a >= 0.1 else f'{v:.3f}%')


def load_spot_game(tests, root=None):
    """The "Spot the planet" game (Learn): light curves from site/content/spot-game.json (made by
    site/tools/make_spot_game.py), words from spot-game.yaml. Numbers in the words are {placeholders}
    filled from the JSON, so the text always quotes what was measured."""
    root = root or HERE
    with open(os.path.join(root, 'content', 'spot-game.json'), encoding='utf-8') as fh:
        doc = json.load(fh)
    words = load_yaml(os.path.join(root, 'content', 'spot-game.yaml'))
    where = 'site/content/spot-game.yaml'
    by_key = {r['key']: r for r in doc['rounds']}
    if [w.get('key') for w in words['rounds']] != [r['key'] for r in doc['rounds']]:
        raise SchemaError(f'{where}: rounds must match spot-game.json one for one, in the same order')
    rounds = []
    for i, w in enumerate(words['rounds']):
        r = by_key[w['key']]
        bad = set(w) - SPOT_KEYS
        if bad:
            raise SchemaError(f'{where}: round {w["key"]} has unknown keys {sorted(bad)}')
        if not str(w.get('hint') or '').strip():
            raise SchemaError(f'{where}: round {w["key"]} needs a hint')
        if w.get('answer') not in SPOT_ANSWERS:
            raise SchemaError(f'{where}: round {w["key"]} answer must be one of {SPOT_ANSWERS}')
        if w['test'] not in tests:
            raise SchemaError(f'{where}: round {w["key"]} test "{w["test"]}" is not a key in tests.yaml')
        if w.get('clue') not in (None, 'oddeven', 'orbit'):
            raise SchemaError(f'{where}: round {w["key"]} clue must be oddeven or orbit')
        # The answer must agree with the source: a planted fake or a NASA known/confirmed planet is a planet;
        # a NASA false positive or false alarm is an impostor.
        truth = 'planet' if r['kind'] == 'planted' or r.get('disposition') in ('KP', 'CP') else (
            'impostor' if r.get('disposition') in ('FP', 'FA') else None)
        if truth != w['answer']:
            raise SchemaError(f'{where}: round {w["key"]} says {w["answer"]} but its source says {truth or "undecided"}')
        st = r['stats']
        size = st.get('size_re')
        vals = {'depth': _pct(st['depth_pct']), 'odd': _pct(st['odd_pct']), 'even': _pct(st['even_pct']),
                'half': _pct(st['half_pct']), 'half_err': _pct(st['half_err']),
                'oe_sigma': f'{st["oe_sigma"]:.1f}' if st.get('oe_sigma') is not None else 'not measured',
                'size': (f'{size:.0f}' if size and size >= 10 else f'{size:.1f}') if size else 'not measured',
                'star': f'{r["star_radius_rsun"]:.2f}' if r.get('star_radius_rsun') else 'not measured',
                'orbits': str(r['n_orbits']), 'period': f'{r["P"]:.3g}', 'toi': r.get('toi', ''), 'tic': str(r['tic'])}
        if r['kind'] == 'planted':
            vals.update(planted_size=f'{r["planted"]["rp_re"]:.1f}', planted_period=f'{r["planted"]["P"]:.3g}')
        try:
            text = w['text'].format_map(vals)
            label = w['label'].format_map(vals)
        except (KeyError, ValueError) as e:
            raise SchemaError(f'{where}: round {w["key"]} uses an unknown number {e}')
        cid = f'spot-{i + 1}'
        z = r['zoom']
        charts = {'zoom': chartlib.render({
            'type': 'xy', 'title': 'The dip, all orbits stacked',
            'caption': f'{r["n_orbits"]} orbits of {r["P"]:.3g} days folded on top of each other and averaged in {z["bin_min"]}-minute bins.',
            'xlabel': 'Hours from the middle of the dip', 'ylabel': 'Change in brightness (%)', 'zero': True,
            'series': [{'name': 'Stacked orbits', 'x': z['x'], 'y': z['y'], 'e': z['e']}]}, cid + '-zoom')}
        oe = r['oddeven']
        charts['oddeven'] = chartlib.render({
            'type': 'xy', 'title': 'Odd orbits against even orbits',
            'caption': 'The same dip, with orbits 1, 3, 5 ... stacked separately from orbits 2, 4, 6 ...',
            'xlabel': 'Hours from the middle of the dip', 'ylabel': 'Change in brightness (%)', 'zero': True,
            'series': [{'name': 'Odd orbits', **oe['odd']}, {'name': 'Even orbits', **oe['even']}]}, cid + '-oe')
        o = r['orbit']
        charts['orbit'] = chartlib.render({
            'type': 'xy', 'title': 'The whole orbit', 'zero': True,
            'caption': 'One full orbit, folded. 0 is the dip; 0.5 is halfway round, where a second star would be hidden behind the first.',
            'xlabel': 'Fraction of the orbit', 'ylabel': 'Change in brightness (%)',
            'marks': [{'x': 0.5, 'label': 'halfway'}],
            'series': [{'name': 'Stacked orbits', 'x': o['x'], 'y': o['y'], 'e': o['e']}]}, cid + '-orbit')
        rounds.append({**w, 'n': i + 1, 'label': label, 'text': text, 'data': r, 'charts': charts,
                       'test_name': tests[w['test']].get('name') or w['test']})
    return {'rounds': rounds, 'intro': words['intro'], 'outro': words['outro'], 'doc': doc}


LEARN = [
    {'title': 'The basics', 'topics': [
        {'slug': 'transits', 'template': 'transits.html', 'title': 'How transits work',
         'blurb': 'Interactive demos: make a dip, stack many orbits, flip the data upside down, and fake a planet with two stars.'},
        {'slug': 'spot-the-planet', 'template': 'spot_game.html', 'title': 'Spot the planet',
         'blurb': 'A game with ten real TESS light curves. Planet or impostor? Guess, then see what the tests found.'},
        {'slug': 'tiers', 'template': 'tiers.html', 'title': 'The five tiers',
         'blurb': 'What Strong candidate, Vetted and Ruled out mean, and the 1.5% bar for the top step.'},
        {'slug': 'glossary', 'template': 'glossary.html', 'title': 'Glossary',
         'blurb': 'Plain meanings for the words used across the site.'}]},
    {'title': 'Stories from the data', 'topics': [
        {'slug': 'tess-vs-gaia', 'template': 'tess_vs_gaia.html', 'title': 'TESS vs Gaia',
         'blurb': 'Two space telescopes, one list of dimming stars. When Gaia caught only three dips, how often was it right?'}]},
    {'title': 'How a find is tested', 'topics': [
        {'slug': 'vetting-tests', 'template': 'vetting_tests.html', 'title': 'Vetting tests',
         'blurb': 'Each test, the question it asks, and what a failure looks like.'},
        {'slug': 'false-positives', 'template': 'false_positives.html', 'title': 'Common false positives',
         'blurb': 'The things that most often look like a planet but are not, and the upside-down run that sets the bar.'},
        {'slug': 'test-grid', 'template': 'test_grid.html', 'title': 'Every case against every test', 'read': 'Reference table',
         'blurb': 'The full grid of results, case by case.'}]},
    {'title': 'Behind the scenes', 'topics': [
        {'slug': 'pipeline', 'template': 'pipeline.html', 'title': 'The search pipeline',
         'blurb': 'Every step a search takes, how long a candidate takes, and how the code itself is checked.'},
        {'slug': 'data', 'template': 'sources.html', 'title': 'Where the data comes from',
         'blurb': 'Every archive and tool used, and what each one can do to a candidate.'},
        {'slug': 'safeguards', 'template': 'safeguards.html', 'title': 'Safeguards',
         'blurb': 'Frozen cutoffs, known-answer stars, and why "no answer" never counts as a pass.'},
        {'slug': 'limits', 'template': 'limits.html', 'title': 'Limits and known issues',
         'blurb': 'What the project cannot see, and what its searches miss.'},
        {'slug': 'ai-disclosure', 'template': 'ai_disclosure.html', 'title': 'AI disclosure',
         'blurb': 'Which AI tool did what, who is accountable, and how its work is checked.'},
        {'slug': 'sharing', 'template': 'sharing.html', 'title': 'How sharing works',
         'blurb': 'Who would be told about a Strong candidate, and the rules until then.'},
        {'slug': 'guide', 'href': 'https://github.com/derek/transit-trials/blob/main/docs/PROCESS_GUIDE.md', 'title': 'Full process guide',
         'blurb': 'The working manual the AI agents follow, on GitHub.', 'read': 'Long read'}]},
]
for _g in LEARN:
    for _t in _g['topics']:
        _t['group'] = _g['title']

# Old addresses -> new ones. Each becomes a small forwarding page; `anchors` sends a #section that moved to
# another page there (anything else keeps its #section on the new page).
MOVED = {
    'highlights': ('cases/#highlights', 'Highlights', None),
    'transits': ('learn/transits/', 'How transits work', None),
    'process': ('learn/pipeline/', 'The search pipeline', None),
    'falsification': ('learn/vetting-tests/', 'The vetting tests page', {'#matrix': 'learn/test-grid/', '#impostors': 'learn/false-positives/',
                                                                          '#null': 'learn/false-positives/#null', '#safeguards': 'learn/safeguards/'}),
    'tiers': ('learn/tiers/', 'The tiers page', None),
    'sources': ('learn/data/', 'The data sources page', None),
    'limits': ('learn/limits/', 'The limits page', None),
    'glossary': ('learn/glossary/', 'The glossary', None),
    'guide': ('https://github.com/derek/transit-trials/blob/main/docs/PROCESS_GUIDE.md', 'The process guide', None),
}



def ai_models_used():
    """Which Claude models the recorded runs name, read from every searches/*/provenance.json (count, first and last date)."""
    found = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'searches', '*', 'provenance.json'))):
        try:
            j = json.load(open(f))
        except (OSError, ValueError):
            continue
        m, d = j.get('model'), str(j.get('utc', ''))[:10]
        if isinstance(m, str) and re.fullmatch(r'claude-[a-z0-9-]+', m):
            e = found.setdefault(m, {'id': m, 'runs': 0, 'first': d, 'last': d})
            e['runs'] += 1
            e['first'], e['last'] = min(e['first'], d), max(e['last'], d)
    return sorted(found.values(), key=lambda e: -e['runs'])


def share_meta(site, out, ctx):
    """Where a page lives on the web and which share card it uses (cases and searches have their own)."""
    url = site['url'].rstrip('/') + '/' + re.sub(r'index\.html$', '', out)
    if 'case' in ctx:
        card = f'social/cases/{ctx["case"]["slug"]}.png'
    elif 'run' in ctx:
        card = f'social/searches/{ctx["run"]["slug"]}.png'
    else:
        card = 'social/default.png'
    return {'url': url, 'image': site['url'].rstrip('/') + '/' + card}


def build():
    site = load_yaml(os.path.join(HERE, 'content', 'site.yaml'))
    tests = load_yaml(os.path.join(HERE, 'content', 'tests.yaml'))
    for k, t in tests.items():
        t['key'] = k
        bad = [x for x in t.get('applies_to') or [] if x not in KINDS]
        if not isinstance(t.get('applies_to'), list) or bad:
            raise SchemaError(f'site/content/tests.yaml: test "{k}" needs applies_to, a list of case kinds from {KINDS}')
    runs = load_yaml(os.path.join(HERE, 'content', 'runs.yaml'))
    check_run_schema(runs)
    check_run_numbers(runs)
    check_run_paths(runs)
    check_search_folders(runs)
    check_provenance()
    toolkit = load_toolkit(site)
    glossary = sorted(load_yaml(os.path.join(HERE, 'content', 'glossary.yaml')), key=lambda g: g['term'].lower())
    check_tri_thresholds(site['triceratops'])
    cases = load_cases(site, tests)
    check_case_media(cases, load_yaml(os.path.join(HERE, 'content', 'case-media.yaml')))
    try:    # "Most interesting" order for the Cases page, worked out from each case's file (site/interest.py)
        interest_cfg = load_yaml(os.path.join(HERE, 'content', 'interest.yaml'))
        ranked = interestlib.rank(cases, interest_cfg)
    except interestlib.InterestError as e:
        raise SchemaError(str(e))
    for c in cases:     # "Recently updated": the newest dated change in the case's file
        c['updated'] = max([str(h['date']) for h in c['history']] + [str(c.get('scores_updated') or '')])
    sources = load_sources(tests)

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(HERE, 'static'), os.path.join(OUT, 'static'))
    copy_case_assets(cases, site)
    open(os.path.join(OUT, '.nojekyll'), 'w').close()

    by_run = {}
    for c in cases:
        by_run.setdefault(c['found']['run'], []).append(c)
    for r in runs:
        r['cases'] = by_run.get(r['id'], [])
        r['all_folders'] = [{'path': f.rstrip('/'), 'kind': 'tree' if os.path.isdir(os.path.join(ROOT, f)) else 'blob'}
                            for f in dict.fromkeys([r['source']] + r.get('folders', []))]
        r['funnel_svg'] = Markup(chartlib.funnel(r['funnel'], 'f-' + r['id']))
    run_ids = {r['id'] for r in runs}
    for c in cases:
        if c['found']['run'] not in run_ids:
            raise SchemaError(f'{c["id"]}: found.run "{c["found"]["run"]}" is not in site/content/runs.yaml')
        c['run'] = next(r for r in runs if r['id'] == c['found']['run'])
    link_case_searches(cases, runs)

    used = [k for k in tests if any(t['test'] == k for c in cases for t in c['tests'])]
    env_used = set(used)
    matrix = []
    for k in used:
        row = {'test': tests[k], 'cells': []}
        for c in cases:
            outs = [t['outcome'] for t in c['tests'] if t['test'] == k]
            worst = next((o for o in ('fail', 'unmeasured', 'caveat', 'pass', 'info') if o in outs), None)
            if worst is None:     # no result: say why the cell is empty
                if c['kind'] not in tests[k]['applies_to']:
                    worst = 'na'          # the test does not apply to this kind of case
                elif c['verdict'] == 'convicted':
                    worst = 'not_needed'  # already ruled out by another test
                else:
                    worst = 'not_run'     # applies, but has not been run yet
            row['cells'].append(worst)
        matrix.append(row)

    stats = {
        'stars': sum(r['funnel'][0]['n'] for r in searched_runs(runs)),
        'pace': search_pace(runs),
        'runs': len(runs),
        'cases': len(cases),
        'survive': sum(1 for c in cases if c['verdict'] in VETTED),
        'survive_ours': sum(1 for c in cases if c['verdict'] in VETTED and c['origin'] in ('own', 'known')),
        'strong': sum(1 for c in cases if c['verdict'] == 'strong'),
        'weak': sum(1 for c in cases if c['verdict'] == 'weak'),
        'lead': sum(1 for c in cases if c['verdict'] == 'lead'),
        'convicted': sum(1 for c in cases if c['verdict'] == 'convicted'),
        'tests_run': sum(len(c['tests']) for c in cases),
        'side_convicted': sum(1 for c in cases for r in c.get('related', []) if r['verdict'] == 'convicted'),
    }

    # The footer's "Site updated" date: the newest dated change in any case file (a stale hand-kept date misled readers).
    site['updated'] = max([str(site.get('updated') or '')] + [c['updated'] for c in cases])

    env = Environment(loader=FileSystemLoader(os.path.join(HERE, 'templates')), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.filters['md'] = mdinline
    env.filters['thousands'] = lambda n: f'{n:,}'
    env.filters['first_sentence'] = first_sentence
    icons = load_yaml(os.path.join(HERE, 'content', 'icons.yaml'))
    def asset(name):
        # The address changes whenever the file does, so a phone never shows a new page with an old stylesheet.
        with open(os.path.join(HERE, 'static', name), 'rb') as fh:
            return f'static/{name}?v={hashlib.sha256(fh.read()).hexdigest()[:10]}'
    env.globals['asset'] = asset
    env.globals['cos'] = lambda d: round(math.cos(math.radians(d)), 3)
    env.globals['sin'] = lambda d: round(math.sin(math.radians(d)), 3)
    env.globals.update(site=site, cases=cases, tests=tests, runs=runs, stats=stats, glossary=glossary,
                       icon=lambda n: Markup(icons[n]), outcomes=site['outcomes'])

    runs_new = newest_first(runs)
    curiosities = load_curiosities(runs)
    # The homepage shows the highlights in the same order as the Cases page, so nothing is ranked twice.
    highlights = [c for c in ranked if c.get('highlight')]
    pubstates = {k: sum(1 for c in cases if c['publication']['state'] == k) for k in PUB_STATES}
    pages = [
        ('index.html', 'index.html', {'highlights': highlights}),
        ('searches/index.html', 'searches.html', {'runs_new': runs_new}),
        ('curiosities/index.html', 'curiosities.html', {'curiosities': curiosities}),
        ('get-involved/index.html', 'get_involved.html', {}),
        ('cases/index.html', 'cases.html', {'ranked': ranked, 'interest': interest_cfg, 'pubstates': pubstates,
                                            'groups': case_groups(site, ranked),
                                            'case_map': case_map(case_groups(site, ranked))}),
        ('404.html', '404.html', {}),
    ]
    extra = {'pipeline': {'tk': toolkit}, 'safeguards': {'gates': load_gates(), 'tk': toolkit}, 'limits': {'tk': toolkit},
             'vetting-tests': {'used_tests': env_used}, 'test-grid': {'matrix': matrix}, 'data': {'src': sources},
             'ai-disclosure': {'models': ai_models_used()},
             'sharing': {'pubstates': pubstates}, 'spot-the-planet': {'game': load_spot_game(tests)},
             'tess-vs-gaia': {'gvt': load_gaia_vs_tess(curiosities)}}
    # The TTS-0224 picture leads the TESS vs Gaia page.
    os.makedirs(os.path.join(OUT, 'learn', 'tess-vs-gaia'), exist_ok=True)
    shutil.copy(os.path.join(ROOT, 'searches', 'TTS-0224', 'figure.png'), os.path.join(OUT, 'learn', 'tess-vs-gaia', 'tic99146025.png'))
    learn = copy.deepcopy(LEARN)
    topics = [t for g in learn for t in g['topics'] if not t.get('href')]
    for i, t in enumerate(topics):
        pages.append((f'learn/{t["slug"]}/index.html', t['template'],
                      {'topic': t, 'prev_topic': topics[i - 1] if i else None,
                       'next_topic': topics[i + 1] if i + 1 < len(topics) else None, **extra.get(t['slug'], {})}))
    # The hub comes after its topics: each card's reading time is measured from the page that was just written.
    pages.append(('learn/index.html', 'learn.html', {'learn': learn, 'shared': any(pubstates[k] for k in PUB_STATES if k != 'none')}))
    for old, (to, what, anchors) in MOVED.items():
        pages.append((f'{old}/index.html', 'moved.html', {'to': to, 'what': what, 'anchors': anchors, 'plural': old == 'highlights'}))
    for c in cases:
        i = cases.index(c)
        pages.append((f'cases/{c["slug"]}/index.html', 'case.html',
                      {'case': c, 'prev': cases[i - 1] if i else None,
                       'next': cases[i + 1] if i + 1 < len(cases) else None}))
    for c in cases:
        # A bare copy of the orbit player, for other pages to embed in a frame (the Astrobot feed does).
        if c.get('orbit_sim'):
            pages.append((f'cases/{c["slug"]}/embed/index.html', 'orbit_embed.html', {'case': c}))
    for i, r in enumerate(runs_new):
        pages.append((f'searches/{r["slug"]}/index.html', 'search.html',
                      {'run': r, 'newer': runs_new[i - 1] if i else None,
                       'older': runs_new[i + 1] if i + 1 < len(runs_new) else None}))
    social_n = social.make_all(OUT, site, cases, runs_new)
    for out, tpl, ctx in pages:
        depth = out.count('/')
        root = '../' * depth if out != '404.html' else site['base_path']
        path = os.path.join(OUT, out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        html = env.get_template(tpl).render(root=root, page=out, share=share_meta(site, out, ctx), **ctx)
        html = linkpaths(html, site['repo'])
        if out.startswith('learn/') and out != 'learn/index.html':
            words = len(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style|svg)\b.*?</\1>', ' ', html.split('<main', 1)[1].split('</main>', 1)[0], flags=re.S)).split())
            t = ctx['topic']
            t['read'] = t.get('read') or f'{max(1, round(words / 200))} min read'
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(html)
    index = [{'number': c['number'], 'code_name': c['code_name'], 'id': c['id'], 'name': c['name'], 'kind': c['kind'], 'verdict': c['verdict'],
              'headline': c['headline'], 'url': f'cases/{c["slug"]}/'} for c in cases]
    with open(os.path.join(OUT, 'cases.json'), 'w', encoding='utf-8') as fh:
        json.dump(index, fh, indent=1)
    return {'pages': len(pages), 'cases': len(cases), 'out': OUT, 'cards': social_n}


if __name__ == '__main__':
    try:
        r = build()
    except SchemaError as e:
        sys.exit(f'Build stopped: {e}')
    print(f'Built {r["pages"]} pages ({r["cases"]} cases) into {r["out"]}')
    if '--serve' in sys.argv:
        import functools
        import http.server
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=OUT)
        print('Serving http://localhost:8000')
        http.server.ThreadingHTTPServer(('', 8000), h).serve_forever()
