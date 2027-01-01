"""The best timetable of a crowded line, proven by minimum cuts.

    python grade.py solver solvers/crowded_line.py metro-06-time-line --seconds 300          needs: pip install ortools

N(t) is the number of trains that have left an end by minute t. Every rule of the test limits the difference of two such numbers: trains apart, trains often enough,
a train can leave only where one stands. And the waiting of riders who queue for trains with limited places is an L-natural-convex function of N. For such a
function a timetable is the best one if no set of (direction, minute) makes it better when N goes up by 1 there, nor when it goes down by 1 there
(Murota 2003, Discrete Convex Analysis, doi 10.1137/1.9780898718508). There are 2 to the power of 2,900 such sets, but the best one is a minimum cut.
So the program starts from simple.csv, takes the best set, and again; when both cuts say no, it stops, and no timetable is better.

Where this ends: riders who get off early and make room, trains of two sizes, trains that couple. Then a gap between plan and lower bound can open.
"""
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from ortools.graph.python import max_flow

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
end = time.time() + .95 * seconds
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
if test["judge"] != "crowded_line":
    raise SystemExit("this program is for a crowded line")
c = {k: v["value"] for k, v in test["numbers"].items()}
rows = lambda f: list(csv.DictReader(open(folder / f, newline="", encoding="utf-8")))
ends, T, Q, F, LEFT = rows("end.csv"), c["last_minute"] + 1, c["places"], c["cost_of_a_run"], 100_000                # LEFT: a rider who is still there at the end
number = {r["direction"]: d for d, r in enumerate(ends)}
riders = np.zeros((2, T), np.int64)
for r in rows("riders.csv"):
    riders[number[r["direction"]], int(r["minute"])] += int(r["riders"])
came = np.concatenate([np.zeros((2, 1), np.int64), riders.cumsum(1)], 1)
way, stand = [int(r["minutes_to_other_end"]) for r in ends], [int(r["trains_standing_here_in_the_morning"]) for r in ends]


def value(N):
    """N: for each direction T + 1 numbers, trains gone before minute t"""
    total = 0
    for d in (0, 1):
        g = came[d] - Q * N[d]
        q = (g - np.minimum.accumulate(g))[1:]
        total += int(q.sum()) + LEFT * int(q[-1]) + F * int(N[d, -1])
    return total


def rules():
    """(i, j, most): N[j] - N[i] <= most; place d x (T + 1) + t"""
    for d in (0, 1):
        at, on = d * (T + 1), np.flatnonzero(riders[d])
        for t in range(1, T + 1):
            yield at + t, at + t - 1, 0
            yield at + max(0, t - c["min_gap"]), at + t, 1
            yield (1 - d) * (T + 1) + max(0, t - way[1 - d]), at + t, stand[d]
        for t in range(on[0] + c["max_gap"], on[-1] + 2):
            yield at + t, at + t - c["max_gap"], -1


LIMITS = np.array(sorted(set(rules()))).T


def best_set(M, fixed):
    """which numbers of M go up by 1? One minimum cut. fixed: the first number of each direction has to go up (M is one lower there)"""
    n, key = 2 * (T + 1), [int(x) for x in np.random.default_rng(0).integers(1, 2 ** 62, 2 * (T + 1))]
    cost, member, tail, head, room = {}, {}, [], [], []

    def arc(i, j, much):
        tail.append(i)
        head.append(j)
        room.append(int(much))
    for d in (0, 1):
        level, top, act = (Q * M[d] - came[d]).tolist(), -10 ** 18, []         # the queue is the highest level so far, less the level now
        for t in range(T + 1):
            top = max(top, level[t])
            act = [x for x in act if x[0] > top]
            if level[t] + Q > top:
                k = len(act)
                while k and act[k - 1][0] < level[t] + Q:
                    k -= 1
                act.insert(k, (level[t] + Q, d * (T + 1) + t))
            if t:
                h = 0
                for i, (high, s) in enumerate(act):
                    before, h = h, h ^ key[s]
                    if h not in cost:
                        cost[h], member[h] = 0, (before, s)
                    cost[h] += (high - (act[i + 1][0] if i + 1 < len(act) else top)) * (1 + LEFT * (t == T))
    source, sink, big, flat = n + len(cost), n + len(cost) + 1, 10 ** 15, M.ravel()
    left = LIMITS[2] - (flat[LIMITS[1]] - flat[LIMITS[0]])
    for k in np.flatnonzero(left <= 0):
        i, j = LIMITS[0, k], LIMITS[1, k]
        if left[k] == 0:
            arc(j, i, big)
        else:
            arc(j, sink, big)
            arc(source, i, big)
    for d in (0, 1):
        at = d * (T + 1)
        for t in range(1, T + 1):
            arc(source, at + t, Q * (1 + LEFT * (t == T)))
        arc(at + T, sink, F)
        arc(*((source, at) if fixed else (at, sink)), big)
    node = {h: n + k for k, h in enumerate(cost)}
    for h, y in node.items():
        before, s = member[h]
        arc(y, sink, cost[h])
        arc(s, y, big)
        if before:
            arc(node[before], y, big)
    G = max_flow.SimpleMaxFlow()
    G.add_arcs_with_capacity(np.array(tail, np.int32), np.array(head, np.int32), np.array(room, np.int64))
    assert G.solve(source, sink) == G.OPTIMAL
    up = np.zeros(n + len(cost) + 2, np.int64)
    up[G.get_source_side_min_cut()] = 1
    return up[:n].reshape(2, T + 1)


N = np.zeros((2, T + 1), np.int64)
for r in rows("simple.csv"):
    N[number[r["direction"]], int(r["minute"]) + 1:] += 1
now, cuts, done = value(N), 0, False
while not done and time.time() < end:
    done = True
    for M, fixed in ((N, 0), (N - 1, 1)):
        new, cuts = M + best_set(M, fixed), cuts + 1
        if value(new) < now:
            N, now, done = new, value(new), False
            break
with open(answer, "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([("direction", "minute"), *((ends[d]["direction"], int(t)) for d in (0, 1) for t in np.flatnonzero(np.diff(N[d])))])
print(f"{cuts} cuts; " + (f"no plan is below {now}; both cuts say so" if done else "stopped before the proof"))
