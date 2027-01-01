"""The tunnel without knowing the future: a rule that decides train by train and hears of a delay only a few minutes before.

    python grade.py solver solvers/look_ahead.py metro-05-time-station
    LOOK=0 python grade.py solver solvers/look_ahead.py metro-05-time-station --days 12 --seed 900001

A dispatcher does not know at six in the morning which train will be late at five in the afternoon. This rule knows the minute of a train only when it is at
most LOOK minutes away (5 if nothing is said). Of all others it knows the timetable, and that they are not there yet. Before each train it plans the next 8
trains of both branches in the best order, sends the first one, and plans again.

The best plan of the test knows all delays beforehand, so it is a floor for every rule that does not. How far this rule stays above it is what the news is worth.
"""
import csv
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

folder, answer, look, NEXT = Path(sys.argv[1]), Path(sys.argv[2]), int(os.environ.get("LOOK", 5)), 8
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
if test["judge"] != "merge":
    raise SystemExit("this rule is for two branches that meet")
gap = test["numbers"]["minutes_between_trains"]["value"]
line = {}
for r in csv.DictReader(open(folder / "train.csv", newline="", encoding="utf-8")):
    line.setdefault(r["branch"], []).append((int(r["ready_minute"]), float(r["riders_on_board"]), int(r["planned_minute"]), r["trip_id"]))
L = [line[b] for b in sorted(line)]
at, last, plan = [0] * len(L), -99, []

while any(k < len(q) for k, q in zip(at, L)):
    left = [b for b, q in enumerate(L) if at[b] < len(q)]
    now = max(last + gap, min(L[b][at[b]][0] for b in left))
    stop = [min(len(q), k + NEXT) for k, q in zip(at, L)]
    ready = [{k: q[k][0] if q[k][0] <= now + look else max(q[k][2], now + look + 1) for k in range(a, z)} for q, a, z in zip(L, at, stop)]

    @lru_cache(None)
    def best(where, before):
        """-> least rider minutes of the trains that are left in the window, and the branch that goes next"""
        ways = []
        for b, k in enumerate(where):
            if k < stop[b]:
                t = max(ready[b][k], before + gap)
                ways.append((L[b][k][1] * (t - L[b][k][2]) + best(tuple(x + (y == b) for y, x in enumerate(where)), t)[0], b))
        return min(ways) if ways else (0, None)

    known = [b for b in left if L[b][at[b]][0] <= now + look]
    b = best(tuple(at), last)[1]
    if b not in known:                                                   # it would wait for a train of which it does not know the minute: send one that is there
        b = min(known, key=lambda b: L[b][at[b]][0])
    r = L[b][at[b]]
    last = max(r[0], last + gap)
    plan.append((r[3], last))
    at[b] += 1

with open(answer, "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([[c["name"] for c in test["answer"]["columns"]], *plan])
