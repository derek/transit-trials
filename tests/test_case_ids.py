"""Case and search numbers (TTC-NNNN, TTS-NNNN) and the 28 Nov 2026 folder rename."""
import csv
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import case_ids  # noqa: E402
import verdicts as vd  # noqa: E402


def test_every_case_folder_is_named_after_its_number():
    for tic, folder in case_ids.cases().items():
        c = yaml.safe_load(open(os.path.join(ROOT, 'cases', folder, 'case.yaml'), encoding='utf-8'))
        assert c['number'] == folder and case_ids.CASE_RE.fullmatch(folder), folder
    assert case_ids.case_dir(38699429).endswith(os.path.join('cases', 'TTC-0007'))     # TIC 38699429
    assert case_ids.case_dir(1) is None


def test_next_numbers_follow_the_highest(tmp_path):
    (tmp_path / 'cases' / 'TTC-0003').mkdir(parents=True)
    (tmp_path / 'cases' / 'TTC-0003' / 'case.yaml').write_text('id: TIC 5\nnumber: TTC-0003\n')
    (tmp_path / 'searches' / 'TTS-0009').mkdir(parents=True)
    (tmp_path / 'site' / 'content').mkdir(parents=True)
    (tmp_path / 'site' / 'content' / 'runs.yaml').write_text('- {id: a, number: TTS-0011}\n')
    assert case_ids.next_case(str(tmp_path)) == 'TTC-0004'
    assert case_ids.next_search(str(tmp_path)) == 'TTS-0012'     # a run's number counts even before its folder exists


def test_every_renamed_folder_exists_and_no_old_one_is_left():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'docs', 'renamed_folders.csv'), encoding='utf-8')))
    assert len(rows) > 70
    for r in rows:
        assert os.path.isdir(os.path.join(ROOT, r['new'])) and not os.path.exists(os.path.join(ROOT, r['old'])), r
    # the verdicts helper reads the same list
    assert open(vd.RENAMED_CSV, encoding='utf-8').read() == open(os.path.join(ROOT, 'docs', 'renamed_folders.csv'), encoding='utf-8').read()


def test_old_paths_map_to_new_ones():
    assert case_ids.renamed('cases/TIC38699429/REPORT.md') == 'cases/TTC-0007/REPORT.md'
    assert case_ids.renamed('searches/stellar-retest-2026-11-26/data') == 'searches/TTS-0002/stellar-retest-2026-11-26/data'
    assert case_ids.renamed('searches/never-existed/') == 'searches/never-existed/'
    assert vd.source_now('searches/eb-search-2026-11-24 (VSX)') == 'searches/TTS-0001 (VSX)'
    assert vd.source_now('searches/exocomets-2026-11-26') == 'searches/exocomets-2026-11-26'    # never a folder here
    assert vd.source_now('cases/TIC3869942') == 'cases/TIC3869942'                              # no partial matches
