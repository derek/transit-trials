"""Make the installed pytransit (needed by TRICERATOPS) import under numpy 2 / scipy 1.14.

Run after `pip install triceratops` on a fresh machine (run_tonight.sh does). Edits only the installed package:
`int` dropped from `from numpy import ...` lines (numpy 2 removed np.int), and `trapz` taken from its new name
(`trapezoid`) in numpy and scipy imports.
`pkg_resources` comes from setuptools < 81, which run_tonight.sh installs. Same fix as the hourly-run notes.
"""
import importlib.util, os, re, sys

root = os.path.dirname(importlib.util.find_spec('pytransit').origin)
n = 0
for d, _, files in os.walk(root):
    for fn in files:
        if not fn.endswith('.py'):
            continue
        p = os.path.join(d, fn)
        s = o = open(p).read()
        def drop_int(m):                 # one `from numpy import ...` statement, with or without parentheses
            names = [x.strip() for x in m.group(2).replace('\\', ' ').split(',')]
            keep = [x for x in names if x and x != 'int']
            return m.group(1) + ('(' + ', '.join(keep) + ')' if m.group(0).count('(') else ', '.join(keep))
        s = re.sub(r'^(from numpy import\s*)\(([^)]*)\)', drop_int, s, flags=re.M)
        s = re.sub(r'^(from numpy import\s*)((?:[^\n\\]|\\\n)*)$', lambda m: drop_int(m) if re.search(r'\bint\b', m.group(2)) else m.group(0), s, flags=re.M)
        s = s.replace('from scipy.integrate import trapz', 'from scipy.integrate import trapezoid as trapz')
        s = re.sub(r'^(from numpy import[^\n]*?)\btrapz\b(?! as)', r'\1trapezoid as trapz', s, flags=re.M)   # numpy 2 renamed it
        if s != o:
            open(p, 'w').write(s); n += 1
print(f'patched {n} files in {root}')
sys.exit(0)
