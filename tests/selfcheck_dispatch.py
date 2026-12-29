#!/usr/bin/env python3
"""vb_tool structural self-check (read-only).

1. every function the main dispatch calls must be defined          -> FAIL if not
2. every "see vb_tool <cmd> -h" hint must name a real command      -> FAIL if not
3. informational: run_* functions that still leave with a bare "exit N".
   A bare exit bypasses the dispatch's "print help on rc=2" logic. Most of
   them are legitimate (data errors, pass-through of an embedded tool's
   status, awk's own exit inside run_se) -- this list is a inventory, not a
   verdict; it is printed so that any NEW bare exit is noticed in review.

Exit status is non-zero only for 1 and 2.
"""
import re
import sys

L = open('vb_tool', encoding='utf-8').read().split('\n')
rc = 0

s = next(i for i, l in enumerate(L) if l == 'case "$1" in' and i > 50000)
e = next(i for i in range(s, len(L)) if L[i] == 'esac')
defined = {m.group(1) for l in L[:s]
           for m in [re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*\(\)\s*\{', l)] if m}
cmds = {m.group(1) for l in L[s:e] for m in [re.match(r'^    ([A-Za-z_0-9]+)\)', l)] if m}

# 1 -----------------------------------------------------------------------
bad = []
for i in range(s, e):
    for c in re.findall(r'^\s+([a-z_][a-z0-9_]*) "\$\{@:2\}"|^\s+([a-z_][a-z0-9_]*) "\$@"', L[i]):
        fn = c[0] or c[1]
        if fn not in defined:
            bad.append((i + 1, fn))
print('dispatch -> undefined functions :', bad or 'none')
rc |= bool(bad)

# 2 -----------------------------------------------------------------------
missing = sorted(set(re.findall(r'see vb_tool ([a-z_]+) -h', '\n'.join(L))) - cmds)
print('help hints naming no command :', missing or 'none')
rc |= bool(missing)

# 3 -----------------------------------------------------------------------
fns = []
for i, l in enumerate(L):
    m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*\(\)\s*\{', l)
    if m:
        for j in range(i + 1, len(L)):
            if L[j] == '}':
                fns.append((m.group(1), i + 1, j + 1))
                break
inv = {}
for name, a, b in fns:
    if not name.startswith('run_'):
        continue
    for k in range(a, b):
        m = re.search(r'(^|[; ])exit ([1-9])', L[k])
        if m and 'trap' not in L[k]:
            inv.setdefault(name, []).append((k + 1, m.group(2)))
total = sum(len(v) for v in inv.values())
print('run_* functions with a bare "exit N": %d functions, %d sites' % (len(inv), total))
for name in sorted(inv):
    print('   %-24s %s' % (name, ' '.join('L%d:%s' % x for x in inv[name])))
sys.exit(rc)
