"""A rule of practice for a traffic light, the first thing to beat: after the shortest green, look every step, and change to the phase with the most
waiting cars. It knows only the cars that stand there now, so it could run on the street.

    python grade.py solver solvers/longest_queue.py road-17-control-rural-us60 road-17-control-mill-us60 road-17-control-rural-southern
"""
import csv
import json
import math
import sys
from pathlib import Path

folder, answer = Path(sys.argv[1]), Path(sys.argv[2])
table = lambda file: list(csv.DictReader(open(folder / file, newline="", encoding="utf-8")))
c = {k: v["value"] for k, v in json.loads((folder / "test.json").read_text(encoding="utf-8"))["numbers"].items()}
step, clear, short, groups = c["step_seconds"], {}, {}, []
T = c["last_second"] // step
for r in table("change.csv"):
    k = int(r["from_phase"]), int(r["to_phase"])
    clear[k], short[k] = (math.ceil(int(r[x]) / step) for x in ("clearance_seconds", "shortest_green_seconds"))
for r in table("lane_group.csv"):
    n, come = int(int(r["cars_an_hour"]) * c["minutes_of_arrivals"] / 60 + .5), [0] * T
    for j in range(n):
        come[(2 * j + 1) * c["minutes_of_arrivals"] * 30 // (n * step)] += 1
    groups.append((int(r["lanes"]), come, {int(x) for x in r["phases"].split()}))
phases, queue, rows = sorted({b for _, b in clear}), [0] * len(groups), []


def run(a, b, *lit):
    """cars from step a to step b, with green for the lane groups that all phases in `lit` serve"""
    for t in range(a, min(b, T)):
        for i, (lanes, come, green) in enumerate(groups):
            queue[i] += come[t]
            if green.issuperset(lit):
                queue[i] -= min(queue[i], lanes)


now = max(phases, key=lambda p: sum(sum(come[:60]) for _, come, green in groups if p in green))              # the busiest phase of the first 2 minutes
since, t = 0, short[0, now]
run(0, t, now)
while t < T:
    waiting = {p: sum(q for q, g in zip(queue, groups) if p in g[2]) for p in phases}
    p = max(phases, key=waiting.get)
    if waiting[p] > waiting[now] and t + clear[now, p] + short[now, p] <= T:
        rows.append((now, since, t))
        run(t, t + clear[now, p], now, p)
        since = t + clear[now, p]
        t = since + short[now, p]
        run(since, t, p)
        now = p
    else:
        run(t, t + 1, now)
        t += 1
with open(answer, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["phase", "green_from", "green_until"])
    w.writerows((p, a * step, b * step) for p, a, b in rows + [(now, since, T)])
