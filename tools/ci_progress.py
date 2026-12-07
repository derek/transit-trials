"""Progress lines for long DIPLO runs in GitHub Actions (7 Dec 2026).

DIPLO reports progress inside a long step (TRICERATOPS repeats, pixel tests) through transit.progress.note, which
draws a bar on a terminal and prints nothing in a CI log. A run that went silent for hours (blind set B FB2-107,
TT run 47770024269) could not be told apart from a hang. install() prints every note with the time, and, every
`every` seconds, the stack of each thread of this process, so a stuck network call shows where it is stuck.
"""
import faulthandler
import sys
import time


def install(every=1200):
    try:
        from transit import progress
    except ImportError:          # no DIPLO installed: nothing to report on
        return False
    last = {}

    def note(text, done=None, step=None):
        line = f'{step or "step"}: {text}' + (f' ({100 * float(done):.0f}%)' if done is not None else '')
        if last.get('line') != line:
            last['line'] = line
            print(time.strftime('%H:%M:%S', time.gmtime()) + 'Z progress ' + line, flush=True)

    progress.note = note
    if every:
        faulthandler.dump_traceback_later(every, repeat=True, file=sys.stderr)
    return True
