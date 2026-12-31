#!/usr/bin/env python3
"""Check lanes.tsv: every package of build-order.txt is in exactly one lane, the lanes form a DAG, and every build-time
dependency in lanes.deps that points into another lane is covered by that lane's (transitive) needs.
Usage: scripts/lint-lanes.py     Exits 1 with the problems listed."""
import os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda f: [l.rstrip("\n") for l in open(os.path.join(root, f)) if l.strip() and not l.startswith("#")]
order = rd("build-order.txt"); pos = {p: i for i, p in enumerate(order)}
lanes, needs, lane_of, errors = {}, {}, {}, []
for l in rd("lanes.tsv"):
    f = l.split("\t")
    name, nd, pk = f[0], [x for x in f[1].split(",") if x], f[2].split()
    lanes[name], needs[name] = pk, nd
    for p in pk:
        if p in lane_of: errors.append(f"{p} is in lanes {lane_of[p]} and {name}")
        lane_of[p] = name
    if pk != sorted(pk, key=lambda p: pos.get(p, 1 << 30)): errors.append(f"lane {name}: packages are not in build-order.txt order")
for p in order:
    if p not in lane_of: errors.append(f"{p} is in no lane")
for p in lane_of:
    if p not in pos: errors.append(f"{p} (lane {lane_of[p]}) is not in build-order.txt")
for n, nd in needs.items():
    for d in nd:
        if d not in lanes: errors.append(f"lane {n} needs unknown lane {d}")
closure = {}
def clo(n, stack=()):
    if n in stack: errors.append("lane cycle: " + " -> ".join(stack + (n,))); return set()
    if n not in closure:
        s = set()
        for d in needs.get(n, []):
            if d in lanes: s |= {d} | clo(d, stack + (n,))
        closure[n] = s
    return closure[n]
for n in lanes: clo(n)
# local-build.sh only rebuilds a package for dependencies built before it, so one listed before its dependency silently
# keeps its old build when that changes. These predate the check (glib2 is a deliberate loop).
LATE_OK = {("glib2", "desktop-file-utils"), ("default-settings", "accountsservice"), ("mutter", "gnome-settings-daemon"),
           ("malcontent", "flatpak")}
for l in rd("lanes.deps"):
    p, _, ds = l.partition(":")
    for d in ds.split():
        if p in pos and d in pos and pos[d] > pos[p] and (p, d) not in LATE_OK:
            errors.append(f"{p} is listed before {d} in build-order.txt, but builds against it")
for l in rd("lanes.deps"):
    p, _, ds = l.partition(":")
    for d in ds.split():
        if p not in lane_of or d not in lane_of or pos.get(d, 1e9) >= pos.get(p, -1): continue
        a, b = lane_of[p], lane_of[d]
        if a != b and b not in closure.get(a, set()):
            errors.append(f"{p} (lane {a}) builds against {d} (lane {b}), which lane {a} does not need")
if errors:
    print("\n".join("lanes: " + e for e in errors)); sys.exit(1)
print(f"lanes ok: {len(lanes)} lanes, {len(order)} packages")
