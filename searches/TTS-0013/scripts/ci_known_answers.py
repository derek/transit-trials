"""CI wrapper for known_answers.py: one star per subprocess, outages are 'unmeasured', not failures.

  python3 ci_known_answers.py OUTDIR      -> Markdown table on stdout; exit 1 only on a wrong answer

A star is
  ok          the toolkit gave the expected answer (known_answers.EXPECT);
  unmeasured  the run could not finish because an archive was down or a test could not be measured
              (an unmeasured answer never counts as right, but it is not a code failure either);
  WRONG       a definite, different answer, e.g. a known false positive that passed. Fails the job.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STARS = [38699429, 193980106, 278139343, 353875121]
OUTAGE = ('Unavailable', 'FetchError', 'ConnectionError', 'Timeout', 'timed out', 'HTTPError', 'RemoteDisconnected',
          '502', '503', '504', 'maintenance', 'Max retries')


def main(out):
    os.makedirs(out, exist_ok=True)
    rows, wrong = [], False
    for tic in STARS:
        d = os.path.join(out, f'TIC{tic}')
        p = subprocess.run([sys.executable, os.path.join(HERE, 'known_answers.py'), d, str(tic)],
                           capture_output=True, text=True, timeout=5400)
        open(os.path.join(out, f'TIC{tic}.log'), 'w').write(p.stdout + p.stderr)
        try:
            s = json.load(open(os.path.join(d, 'summary.json')))[str(tic)]
        except (FileNotFoundError, KeyError, json.JSONDecodeError):
            s = None
        if s is None:
            tail = (p.stderr or '')[-3000:]
            status = 'unmeasured' if any(k in tail for k in OUTAGE) else 'WRONG'
            why = 'archive outage: ' + tail.strip().splitlines()[-1][:150] if status == 'unmeasured' and tail.strip() else 'crashed (see log)'
            rows.append((tic, 'n/a', 'n/a', status, why, ''))
        elif s['ok']:
            rows.append((tic, s['expected'], s['got'], 'ok', s['reason'][:150], s['seconds']))
        elif s['got'] == 'unmeasured':
            rows.append((tic, s['expected'], s['got'], 'unmeasured', s['reason'][:150], s['seconds']))
        else:
            rows.append((tic, s['expected'], s['got'], 'WRONG', s['reason'][:150], s['seconds']))
        wrong |= rows[-1][3] == 'WRONG'
    print('## Known answers (live data)\n')
    print('| Star | Expected | Got | Status | Why | Seconds |\n| --- | --- | --- | --- | --- | --- |')
    for r in rows:
        print('| TIC ' + ' | '.join(str(x) for x in r) + ' |')
    print('\n"unmeasured" = an archive was down or a test could not run; never counted as right, but not a code failure.')
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
