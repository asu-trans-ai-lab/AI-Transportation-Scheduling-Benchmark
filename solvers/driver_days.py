"""Whole days as columns: the fewest drivers for all runs of a day, with a lower bound that anybody can check.

    python grade.py solver solvers/driver_days.py metro-23-driver-network --seconds 60          needs: pip install highspy

A column is one whole legal day of one driver. There are far too many of them, so the program starts with days of a single run and lets prices ask for more:
1. The linear program picks days so that every run is covered once. Its prices say what it is worth to have a run covered.
2. A walk along the clock finds, for every run a day can begin with, the day that collects the highest prices. If it collects more than 1, it is a new column.
3. When no day collects more than 1, the linear program is solved over all days there are. Its prices go into prices.csv: the judge finds the dearest day again
   and turns them into a lower bound, so nobody has to trust this program.
4. For the plan: fix the days that the linear program likes best, price again for the runs that are left, and so on until every run has a driver.

The idea is old: Desrochers and Soumis (1989), A column generation approach to the urban transit crew scheduling problem, doi 10.1287/trsc.23.1.1.
"""
import csv
import json
import sys
import time
from collections import Counter
from pathlib import Path

import highspy
import numpy as np

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
end = time.time() + .9 * seconds
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
if test["judge"] != "driver_days":
    raise SystemExit("this program is for whole days of drivers")
c = {k: v["value"] for k, v in test["numbers"].items()}
runs = sorted(csv.DictReader(open(folder / "run.csv", newline="", encoding="utf-8")), key=lambda r: (int(r["departure_min"]), int(r["arrival_min"])))
n, leave, arrive = len(runs), np.array([int(r["departure_min"]) for r in runs]), np.array([int(r["arrival_min"]) for r in runs])
place = {s: k for k, s in enumerate(sorted({r["origin"] for r in runs} | {r["destination"] for r in runs}))}
clock = sorted([(arrive[k] + c["shortest_break"], 0, k) for k in range(n)] + [(leave[k], 1, k) for k in range(n)])          # rested drivers come before the train leaves
in_time = arrive[:, None] - leave[None, :] <= c["longest_day"]                                       # [k, s]: a day that begins with run s may end with run k
NONE = -1e18


def dearest_days(price):
    """worth[k, s]: the highest prices of a day from run s to run k; before[k, s]: the run before k in it"""
    worth, before = np.full((n, n), NONE), np.full((n, n), -1, dtype=np.int32)
    rested, who = np.full((len(place), n), NONE), np.full((len(place), n), -1, dtype=np.int32)
    for _, leaves, k in clock:
        if leaves:
            at = place[runs[k]["origin"]]
            worth[k], before[k] = rested[at] + price[k], who[at]
            worth[k, k], before[k, k] = price[k], -1
            worth[k, ~in_time[k]] = NONE
        else:
            at = place[runs[k]["destination"]]
            better = worth[k] > rested[at]
            rested[at][better], who[at][better] = worth[k][better], k
    return worth, before


def linear_program(open_runs, days, known, rounds):
    """-> days in it, how much of each it takes, its prices; `days` grows"""
    row, inside = {k: i for i, k in enumerate(open_runs)}, set(open_runs)
    mine = [d for d in days if inside.issuperset(d)]
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    add = lambda d: h.addCol(1, 0, highspy.kHighsInf, len(d), np.array([row[k] for k in d], dtype=np.int32), np.ones(len(d)))
    for _ in open_runs:
        h.addRow(1, 1, 0, [], [])
    for d in mine:
        add(d)
    for _ in range(rounds):
        h.run()
        price = np.full(n, -1e9)
        price[open_runs] = h.getSolution().row_dual
        worth, before = dearest_days(price)
        new, used = 0, Counter()
        few = min(3000, worth.size)
        top = np.argpartition(-worth, few - 1, axis=None)[:few]
        for at in top[np.argsort(-worth.ravel()[top])]:
            k, s = divmod(int(at), n)
            if worth[k, s] <= 1 + 1e-7 or new >= 400:
                break
            if used[s] < 2:
                day, x = [], k
                while x >= 0:
                    day.append(x)
                    x = int(before[x, s])
                day = tuple(reversed(day))
                if day not in known:
                    known.add(day)
                    days.append(day)
                    mine.append(day)
                    add(day)
                    new += 1
                    used[s] += 1
        if not new or time.time() > end:
            break
    h.run()
    return mine, np.array(h.getSolution().col_value), price, not new


days, open_runs, plan, first = [(k,) for k in range(n)], list(range(n)), [], True
known = set(days)
while open_runs:
    mine, part, price, done = linear_program(open_runs, days, known, 1000 if first else 6)
    if first:
        with open(answer.with_name("prices.csv"), "w", newline="", encoding="utf-8") as f:            # weak prices prove less, but never something false
            csv.writer(f, lineterminator="\n").writerows([("run", "price"), *((r["trip_id"], f"{p:.9f}") for r, p in zip(runs, price))])
        first = False
    left, fixed = set(open_runs), 0
    for at in np.argsort(-part):
        if part[at] < .999 and fixed and (fixed >= max(1, len(open_runs) // 60) or part[at] < .35):
            break
        if part[at] > 1e-6 and left.issuperset(mine[at]):
            plan.append(mine[at])
            left -= set(mine[at])
            fixed += 1
    open_runs = sorted(left)
with open(answer, "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([("trip_id", "driver"), *((runs[k]["trip_id"], d) for d, day in enumerate(plan, 1) for k in day)])
