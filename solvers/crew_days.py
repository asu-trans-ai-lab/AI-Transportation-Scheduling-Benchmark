"""Whole days of train crews as columns: the fewest crews, out and home again, with a lower bound that anybody can check.

    python grade.py solver solvers/crew_days.py rail-23-crew-boston --seconds 60          needs: pip install highspy

The same idea as `driver_days.py`. Three things are new, and passenger railways have all of them:
- a crew ends its day where it began, so the walk along the clock is made for every first train and remembers where that was;
- a crew may ride along on a train of another crew, so every train is covered at least once, not exactly once;
- after a long rest at home a day may last longer, so every train is looked at twice: before such a rest and after it.

Railways plan like this since the 1990s: Caprara, Fischetti, Toth, Vigo and Guida (1997), Algorithms for railway crew management, doi 10.1007/bf02614314.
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
if test["judge"] != "crew_days":
    raise SystemExit("this program is for whole days of train crews")
c = {k: v["value"] for k, v in test["numbers"].items()}
runs = sorted(csv.DictReader(open(folder / "run.csv", newline="", encoding="utf-8")), key=lambda r: (int(r["departure_min"]), int(r["arrival_min"])))
n, leave, arrive = len(runs), np.array([int(r["departure_min"]) for r in runs]), np.array([int(r["arrival_min"]) for r in runs])
place = {s: k for k, s in enumerate(sorted({r["origin"] for r in runs} | {r["destination"] for r in runs}))}
origin, goal = np.array([place[r["origin"]] for r in runs]), np.array([place[r["destination"]] for r in runs])
clock = sorted([(arrive[k] + c["shortest_break"], 0, k) for k in range(n)] + [(arrive[k] + c["long_rest"], 1, k) for k in range(n)] + [(leave[k], 2, k) for k in range(n)])
last = np.array([leave + c["longest_day"], leave + c["longest_day_with_rest"]]) - c["sign_on_and_off"]     # latest arrival of a day that begins with run s
NONE = -1e18


def dearest_days(price):
    """worth[z, k, s]: the highest prices of a day from run s to run k, z = 1 after a long rest at home; before[z, k, s] = 2 x (the run before k) + its z"""
    worth, before = np.full((2, n, n), NONE), np.full((2, n, n), -1, dtype=np.int32)
    ready, who = np.full((2, len(place), n), NONE), np.full((2, len(place), n), -1, dtype=np.int32)
    for _, what, k in clock:
        p, q = origin[k], goal[k]
        if what == 2:
            for z in (0, 1):
                can = (ready[z, p] > NONE / 2) & (arrive[k] <= last[z])
                worth[z, k, can], before[z, k, can] = ready[z, p, can] + price[k], who[z, p, can]
            if arrive[k] <= last[0, k]:
                worth[0, k, k], before[0, k, k] = price[k], -1
        elif what == 0:
            for z in (0, 1):
                better = worth[z, k] > ready[z, q]
                ready[z, q, better], who[z, q, better] = worth[z, k, better], 2 * k + z
        else:
            for z in (0, 1):
                better = (origin == q) & (worth[z, k] > ready[1, q])
                ready[1, q, better], who[1, q, better] = worth[z, k, better], 2 * k + z
    return worth, before


at_home = goal[:, None] == origin[None, :]


def linear_program(open_runs, days, known, rounds):
    """-> days in it, how much of each it takes, its prices, done?, trains without a crew; `days` grows"""
    row = {k: i for i, k in enumerate(open_runs)}
    h, mine = highspy.Highs(), []
    h.setOptionValue("output_flag", False)
    for k in open_runs:
        h.addRow(1, highspy.kHighsInf, 0, [], [])
    for k in open_runs:                                                  # a train without a crew, far too dear: the program is never without a solution
        h.addCol(1000, 0, highspy.kHighsInf, 1, np.array([row[k]], dtype=np.int32), np.ones(1))

    def add(d):
        rows = sorted(row[k] for k in d if k in row)
        if rows:
            mine.append(d)
            h.addCol(1, 0, highspy.kHighsInf, len(rows), np.array(rows, dtype=np.int32), np.ones(len(rows)))
    for d in days:
        add(d)
    for _ in range(rounds):
        h.run()
        price = np.zeros(n)
        price[open_runs] = np.maximum(0, h.getSolution().row_dual)
        worth, before = dearest_days(price)
        ends = np.where(at_home, worth.max(axis=0), NONE)
        new, used, few = 0, Counter(), min(3000, ends.size)
        top = np.argpartition(-ends, few - 1, axis=None)[:few]
        for at in top[np.argsort(-ends.ravel()[top])]:
            k, s = divmod(int(at), n)
            if ends[k, s] <= 1 + 1e-7 or new >= 300:
                break
            if used[s] < 2:
                day, x = [], 2 * k + int(worth[1, k, s] > worth[0, k, s])
                while x >= 0:
                    day.append(x // 2)
                    x = int(before[x % 2, x // 2, s])
                day = tuple(reversed(day))
                if day not in known:
                    known.add(day)
                    days.append(day)
                    add(day)
                    new += 1
                    used[s] += 1
        if not new or time.time() > end:
            break
    h.run()
    x = np.array(h.getSolution().col_value)
    return mine, x[len(open_runs):], price, not new, x[:len(open_runs)]


days, known, open_runs, plan, first = [], set(), list(range(n)), [], True
while open_runs:
    mine, part, price, done, bare = linear_program(open_runs, days, known, 1000 if first else 6)
    if first:
        with open(answer.with_name("prices.csv"), "w", newline="", encoding="utf-8") as f:            # weak prices prove less, but never something false
            csv.writer(f, lineterminator="\n").writerows([("run", "price"), *((r["trip_id"], f"{p:.9f}") for r, p in zip(runs, price))])
        first, first_price, done_first = False, price.copy(), done
        lonely = [r["trip_id"] for r, x in zip(runs, bare) if x > 1e-6]
        if lonely and done:
            raise SystemExit(f"no legal day holds the trains {', '.join(lonely[:9])}: there is no plan")
    left, fixed = set(open_runs), 0
    for at in np.argsort(-part):
        if part[at] < .999 and fixed and (fixed >= max(1, len(open_runs) // 60) or part[at] < .35):
            break
        if part[at] > 1e-6 and left.intersection(mine[at]):
            plan.append(mine[at])
            left -= set(mine[at])
            fixed += 1
    if not fixed:
        raise SystemExit("not enough time for a plan")
    open_runs = sorted(left)


def choose(days, plan, floor):
    """a last look: a general solver picks whole days from all that were ever a column, beginning with the plan at hand"""
    h, hint = highspy.Highs(), highspy.HighsSolution()
    for option, value in (("output_flag", False), ("threads", 1), ("time_limit", max(1., end - time.time())), ("mip_abs_gap", .99)):
        h.setOptionValue(option, value)
    for _ in range(n):
        h.addRow(1, highspy.kHighsInf, 0, [], [])
    for d in days:
        h.addCol(1, 0, 1, len(d), np.array(sorted(d), dtype=np.int32), np.ones(len(d)))
    h.changeColsIntegrality(len(days), np.arange(len(days), dtype=np.int32), np.full(len(days), highspy.HighsVarType.kInteger))
    chosen = set(plan)
    hint.col_value = [float(d in chosen) for d in days]
    h.setSolution(hint)
    h.run()
    better = [d for d, x in zip(days, h.getSolution().col_value) if x > .5]
    return better if floor <= len(better) < len(plan) and len({k for d in better for k in d}) == n else plan


floor = -int(-(sum(first_price) - 1e-6) // 1)
if done_first and len(plan) > floor and time.time() < end - 5:
    found = len(plan)
    plan = choose(days, plan, floor)
    print(f"days fixed one after the other: {found}; chosen from {len(days):,} days: {len(plan)}; no plan is below {floor}")
with open(answer, "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([("trip_id", "crew"), *((runs[k]["trip_id"], d) for d, day in enumerate(plan, 1) for k in day)])
with open(answer.with_name("days.csv"), "w", newline="", encoding="utf-8") as f:                       # every day that was ever a column
    csv.writer(f, lineterminator="\n").writerows([("day", "trip_id"), *((d, runs[k]["trip_id"]) for d, day in enumerate(days, 1) for k in day)])
