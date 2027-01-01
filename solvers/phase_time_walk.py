"""A traffic light solved by a walk through its phase-time network, with the queues carried along. Python only.

    python grade.py solver solvers/phase_time_walk.py road-17-control-rural-us60 --seconds 60

A node is a phase and a step: this phase is green and has served its shortest green. From a node the light stays one step longer or changes.
Many plans reach the same node. One of them is dropped only if another has no more waiting so far and no longer queue anywhere. If no other plan
is dropped, the best plan at the end is the best of all, and the file proof.json.gz asks the judge to walk the same way and see for itself.
If the time does not allow this, only the best WIDTH plans of each node stay: a good plan, but no proof.

A larger light needs the faster program: `solvers/phase_time_walk.cpp`.
"""
import csv
import gzip
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
begin = time.time()
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
c = {k: v["value"] for k, v in test["numbers"].items()}
STEP, T = c["step_seconds"], c["last_second"] // c["step_seconds"]


def table(file):
    return list(csv.DictReader(open(folder / file, newline="", encoding="utf-8")))


clear, short = {}, {}
for r in table("change.csv"):
    k = int(r["from_phase"]), int(r["to_phase"])
    clear[k], short[k] = (math.ceil(int(r[x]) / STEP) for x in ("clearance_seconds", "shortest_green_seconds"))
phases, groups = sorted({b for _, b in clear}), []
for r in table("lane_group.csv"):
    n, come = int(int(r["cars_an_hour"]) * c["minutes_of_arrivals"] / 60 + .5), [0] * T
    for j in range(n):
        come[(2 * j + 1) * c["minutes_of_arrivals"] * 30 // (n * STEP)] += 1
    groups.append((int(r["lanes"]), come, {int(x) for x in r["phases"].split()}))
come = [[g[1][t] for g in groups] for t in range(T)]
lanes = [g[0] for g in groups]
green = {(p, r): [p in g[2] and r in g[2] for g in groups] for p in phases for r in phases}


def move(queues, waited, a, b, on):
    """cars come and go from step a to step b; `on` says which lane groups have green"""
    for t in range(a, min(b, T)):
        queues = tuple(q + n - min(q + n, k) if g else q + n for q, n, k, g in zip(queues, come[t], lanes, on))
        waited += sum(queues)
    return queues, waited


def walk(width, until):
    """-> (waiting in steps, plan, is every plan covered?) or None if the time is over"""
    at, best, whole = defaultdict(dict), None, True                     # (step, phase) -> {queues: (waiting so far, the changes so far)}

    def put(t, p, state, changes):
        nonlocal best
        queues, waited = state
        if t >= T:
            if not any(queues) and (best is None or waited < best[0]):
                best = waited, p, changes
        elif queues not in at[t, p] or waited < at[t, p][queues][0]:
            at[t, p][queues] = waited, changes

    for p in phases:
        put(short[0, p], p, move((0,) * len(groups), 0, 0, short[0, p], green[p, p]), (p, None))
    for t in range(T):
        if time.time() > until:
            return None
        for p in phases:
            here, kept = sorted((w, q, x) for q, (w, x) in at.pop((t, p), {}).items()), []
            for waited, queues, changes in here:
                if not any(all(a <= b for a, b in zip(q, queues)) for _, q, _ in kept):
                    kept.append((waited, queues, changes))
            if len(kept) > width:
                whole = False
                kept = sorted(kept, key=lambda x: x[0] + 8 * sum(x[1]))[:width]
            for waited, queues, changes in kept:
                put(t + 1, p, move(queues, waited, t, t + 1, green[p, p]), changes)
                for r in phases:
                    if r != p:
                        a, b = t + clear[p, r], t + clear[p, r] + short[p, r]
                        put(b, r, move(*move(queues, waited, t, a, green[p, r]), a, b, green[r, r]), (r, (t, changes)))
    return best and (*best, whole)


def plan(changes):
    """the chain of changes -> rows of the answer"""
    way = []
    while changes:
        p, before = changes
        way.append((p, before and before[0]))
        changes = before and before[1]
    way.reverse()                                                       # (phase, the step in which the one before it ended)
    out, since = [], 0
    for (p, _), (r, end) in zip(way, way[1:]):
        if end + clear[p, r] >= T:                                      # the change reaches past the end: stay instead
            return out + [(p, since, T)]
        out.append((p, since, end))
        since = end + clear[p, r]
    return out + [(way[-1][0], since, T)]


for width in (3, 30, 300, 10 ** 9):
    spent = time.time() - begin
    found = walk(width, begin + .9 * seconds)
    if found is None:
        break
    waited, _, changes, whole = found
    with open(answer, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["phase", "green_from", "green_until"])
        w.writerows((p, a * STEP, b * STEP) for p, a, b in plan(changes))
    print(f"width {width}: {waited * STEP} seconds of waiting, {time.time() - begin:.1f} s{', all plans covered' if whole else ''}", flush=True)
    if whole:
        with gzip.open(answer.parent / "proof.json.gz", "wt", encoding="utf-8") as f:
            json.dump({"walk": "phase-time network"}, f)
        break
