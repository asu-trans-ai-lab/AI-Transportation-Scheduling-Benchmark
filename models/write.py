"""Writes a test as a mathematical program (MPS file) for any solver, and turns a solution of it back into an answer. Python only.

    python models/write.py                      every test that has a model
    python models/write.py TEST                 1 test, also your own copy with other numbers

The programs here call it by themselves when they need a model. The file is models/TEST.mps.gz: free MPS format, minimize, every column between 0 and its bound. The names of the columns carry the plan:
`x_12_305` is 1 if the train in row 12 of `train.csv` passes in minute 305. `models/README.md` lists the names for every kind of test.
"""
import csv
import gzip
import io
import math
import os
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "judge"))
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402

HERE = Path(__file__).resolve().parent


def decimal(x):
    """an exact number as decimal text"""
    x, places = Fraction(x), 0
    while (x * 10 ** places).denominator > 1:
        places += 1
        assert places < 16, f"{x} has no short decimal text"
    digits = str(abs(int(x * 10 ** places))).rjust(places + 1, "0")
    return "-" * (x < 0) + (digits[:-places] + "." + digits[-places:] if places else digits)


class Program:
    """min cost x, rows, 0 <= x <= upper"""

    def __init__(self):
        self.columns, self.rows = {}, []                                # name -> (cost, upper, whole); (name, sense, right side, {column: factor})

    def column(self, name, cost=0, upper=1, whole=True):
        assert name not in self.columns, name
        self.columns[name] = (Fraction(cost), Fraction(upper), whole)
        return name

    def row(self, name, sense, right, terms):
        terms = {k: Fraction(v) for k, v in terms.items() if v}
        if terms:
            self.rows.append((name, sense, Fraction(right), terms))
        else:
            assert {"L": 0 <= right, "G": 0 >= right, "E": right == 0}[sense], f"row {name} cannot be met"

    def write(self, path, name):
        entries = defaultdict(list)
        for row, _, _, terms in self.rows:
            for k, v in terms.items():
                entries[k].append((row, v))
        out = io.StringIO()
        out.write(f"NAME {name}\nROWS\n N value\n" + "".join(f" {s} {r}\n" for r, s, _, _ in self.rows) + "COLUMNS\n")
        inside = False
        for k, (cost, _, whole) in self.columns.items():
            if whole != inside:
                out.write(f" MARK 'MARKER' '{'INTORG' if whole else 'INTEND'}'\n")
                inside = whole
            out.write(f" {k} value {decimal(cost)}\n" + "".join(f" {k} {r} {decimal(v)}\n" for r, v in entries[k]))
        if inside:
            out.write(" MARK 'MARKER' 'INTEND'\n")
        out.write("RHS\n" + "".join(f" RHS {r} {decimal(b)}\n" for r, _, b, _ in self.rows if b))
        out.write("BOUNDS\n" + "".join(f" UP BND {k} {decimal(u)}\n" for k, (_, u, _) in self.columns.items()) + "ENDATA\n")
        with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as f:            # the same file every time
            f.write(out.getvalue().encode())


# ---------- one pair of functions for each kind of test: test -> program, and chosen columns -> answer ----------

LATEST = 90                                                             # merge: minutes a train may wait in the model; `caution` looks whether that was enough


def merge(test):
    """x_i_t: train i passes in minute t; p_i_t: it has passed by minute t"""
    P, T, gap = Program(), test.table("train.csv"), test.numbers["minutes_between_trains"]
    X, passed, at = [], [], defaultdict(list)
    for i, r in enumerate(T, 1):
        minutes = range(r["ready_minute"], r["ready_minute"] + LATEST + 1)
        X.append({t: P.column(f"x_{i}_{t}", r["riders_on_board"] * (t - r["planned_minute"])) for t in minutes})
        passed.append({t: P.column(f"p_{i}_{t}") for t in minutes[:-1]})
        for t in minutes[:-1]:
            P.row(f"passed_{i}_{t}", "E", 0, {passed[-1][t]: 1, X[-1][t]: -1, passed[-1].get(t - 1): -1} if t > minutes[0] else {passed[-1][t]: 1, X[-1][t]: -1})
        P.row(f"once_{i}", "E", 1, dict.fromkeys(X[-1].values(), 1))
        for t, k in X[-1].items():
            at[t].append(k)
    for t in sorted(at):                                                # one train in every stretch of `gap` minutes
        P.row(f"track_{t}", "L", 1, {k: 1 for u in range(t, t + gap) for k in at.get(u, [])})
    for branch in sorted({r["branch"] for r in T}):
        line = [i for i, r in enumerate(T) if r["branch"] == branch]
        for a, b in zip(line, line[1:]):                                # b has passed by t only if a has passed by t - gap
            for t, k in passed[b].items():
                if t - gap < T[a]["ready_minute"]:
                    P.row(f"order_{a + 1}_{b + 1}_{t}", "L", 0, {k: 1})
                elif t - gap in passed[a]:
                    P.row(f"order_{a + 1}_{b + 1}_{t}", "L", 0, {k: 1, passed[a][t - gap]: -1})
            t = max(X[b])                                               # by then b has passed for sure
            if t - gap in passed[a]:
                P.row(f"order_{a + 1}_{b + 1}_{t}", "G", 1, {passed[a][t - gap]: 1})
    return P


def merge_answer(test, on):
    T = test.table("train.csv")
    return [(T[int(i) - 1]["trip_id"], t) for _, i, t in on("x")]


def yard(test):
    """x_i_j: arrival i leaves as departure j; y_i_k: arrival i stands on track k; o_i: it has no track; u_k: track k is used; b_i_j: i leaves before j"""
    P, c = Program(), test.numbers
    A, D, K = test.table("arrival.csv"), test.table("departure.csv"), test.table("track.csv")
    for k, t in enumerate(K, 1):
        P.column(f"u_{k}", 1)
    for i, a in enumerate(A, 1):
        P.column(f"o_{i}", c["value_of_a_train_without_a_track"])
        go = {j: P.column(f"x_{i}_{j}") for j, d in enumerate(D, 1) if d["yard"] == a["yard"] and d["cars"] == a["cars"]}
        on = {k: P.column(f"y_{i}_{k}") for k, t in enumerate(K, 1) if t["yard"] == a["yard"] and t["cars"] >= a["cars"]}
        P.row(f"leaves_{i}", "E", 1, dict.fromkeys(go.values(), 1))
        P.row(f"stands_{i}", "E", 1, {**dict.fromkeys(on.values(), 1), f"o_{i}": 1})
        early = {x: 1 for j, x in go.items() if D[j - 1]["minute"] + 1440 - a["minute"] < c["shortest_stay_minutes"]}
        P.row(f"stay_{i}", "L", 0, {**early, f"o_{i}": -1} if early else {})
        for k, y in on.items():
            P.row(f"used_{i}_{k}", "L", 0, {y: 1, f"u_{k}": -1})
    for j in range(1, len(D) + 1):
        P.row(f"taken_{j}", "E", 1, {x: 1 for x in P.columns if x.startswith("x_") and x.endswith(f"_{j}")})
    for k, t in enumerate(K, 1):
        P.row(f"length_{k}", "L", 0, {**{f"y_{i}_{k}": a["cars"] for i, a in enumerate(A, 1) if f"y_{i}_{k}" in P.columns}, f"u_{k}": -t["cars"]})
    for i, a in enumerate(A, 1):
        for j, b in enumerate(A, 1):
            if a["yard"] == b["yard"] and a["minute"] < b["minute"]:    # i came first: on one track it must not leave first
                P.column(f"b_{i}_{j}")
                leave = lambda n, m: {f"x_{n}_{q}": 1 for q, d in enumerate(D, 1) if f"x_{n}_{q}" in P.columns and d["minute"] <= m}
                for m in sorted({d["minute"] for d in D if d["yard"] == a["yard"]})[:-1]:
                    P.row(f"first_{i}_{j}_{m}", "L", 0, {**leave(i, m), **{x: -1 for x in leave(j, m)}, f"b_{i}_{j}": -1})
                for k in range(1, len(K) + 1):
                    if f"y_{i}_{k}" in P.columns and f"y_{j}_{k}" in P.columns:
                        P.row(f"way_{i}_{j}_{k}", "L", 2, {f"y_{i}_{k}": 1, f"y_{j}_{k}": 1, f"b_{i}_{j}": 1})
    return P


def yard_answer(test, on):
    A, D, K = test.table("arrival.csv"), test.table("departure.csv"), test.table("track.csv")
    track = {int(i): K[int(k) - 1]["track"] for _, i, k in on("y")}
    return [(A[int(i) - 1]["arrival_id"], track.get(int(i), ""), D[int(j) - 1]["departure_id"]) for _, i, j in on("x")]


def small_vehicles(test):
    """t_n_i_j_k: a van for train n picks up riders i, j, k in this order; every useful tour is a column"""
    P, c, minutes = Program(), test.numbers, defaultdict(dict)
    for r in test.table("minutes.csv"):
        minutes[r["train"]][r["from_rider"], r["to_rider"]] = r["minutes"]
    for n, (train, way) in enumerate(minutes.items(), 1):
        riders, meets = sorted({i for i, _ in way if i}), defaultdict(dict)
        layer = {(frozenset([i]), i): (c["stop_min"] + way[i, 0], (i,)) for i in riders if c["stop_min"] + way[i, 0] <= c["longest_ride_min"]}
        while layer:                                                    # built backward from the station: (riders, first rider) -> shortest ride
            best = {}
            for (group, first), (ride, order) in layer.items():
                total = way[0, first] + ride + c["tour_min"]
                if group not in best or (total, order) < best[group]:
                    best[group] = (total, order)
            for total, order in sorted(best.values(), key=lambda b: b[1]):
                name = P.column("t_" + "_".join(map(str, (n, *order))), total)
                for i in order:
                    meets[i][name] = 1
            longer = {}
            for (group, first), (ride, order) in layer.items():
                if len(group) < c["places"]:
                    for i in riders:
                        r = c["stop_min"] + way.get((i, first), 10 ** 6) + ride
                        if i not in group and r <= c["longest_ride_min"]:
                            key = (group | {i}, i)
                            if key not in longer or (r, (i, *order)) < longer[key]:
                                longer[key] = (r, (i, *order))
            layer = longer
        for i in riders:
            assert meets[i], f"rider {i} of train {train} lives too far"
            P.row(f"rider_{n}_{i}", "E", 1, meets[i])
    return P


def small_vehicles_answer(test, on):
    names, out, count = list(dict.fromkeys(r["train"] for r in test.table("minutes.csv"))), [], defaultdict(int)
    for _, n, *order in on("t"):
        count[n] += 1
        out += [(names[int(n) - 1], count[n], p, i) for p, i in enumerate(order, 1)]
    return out


def hold(test):
    """z_k_g_h: train k - 1 is held g minutes and train k is held h minutes; a shortest path from the first train to the last"""
    P, c, T = Program(), test.numbers, test.table("train.csv")
    H = range(c["longest_hold"] + 1)
    lost = lambda r, h, gap: r["riders_on_board"] * h + r["riders_a_minute_further_on"] * Fraction(gap ** 2, 2)
    into, out = defaultdict(dict), defaultdict(dict)
    for h in H:
        if c["first_gap"] + h >= c["minutes_between_trains"]:
            into[1, h][P.column(f"z_1_0_{h}", lost(T[0], h, c["first_gap"] + h), whole=False)] = 1
    for k in range(2, len(T) + 1):
        for g in H:
            for h in H:
                gap = T[k - 1]["ready_minute"] + h - T[k - 2]["ready_minute"] - g
                if gap >= c["minutes_between_trains"]:
                    z = P.column(f"z_{k}_{g}_{h}", lost(T[k - 1], h, gap), whole=False)
                    into[k, h][z], out[k - 1, g][z] = 1, -1
    P.row("start", "E", 1, {z: 1 for h in H for z in into[1, h]})
    for k in range(1, len(T)):
        for h in H:
            P.row(f"node_{k}_{h}", "E", 0, {**into[k, h], **out[k, h]})
    return P


def hold_answer(test, on):
    T = test.table("train.csv")
    return [(T[int(k) - 1]["trip_id"], h) for _, k, _, h in on("z")]


def queue_of_drivers(test):
    """at every place the arrivals (when rested) and departures in time order: (minute, 0 arrival or 1 departure, trip)"""
    line, rest = defaultdict(list), test.numbers["shortest_break"]
    for i, r in enumerate(test.table("run.csv"), 1):
        line[r["destination"]].append((r["arrival_min"] + rest, 0, i))
        line[r["origin"]].append((r["departure_min"], 1, i))
    return {place: sorted(v) for place, v in sorted(line.items())}


def driver_match(test):
    """n_i: run i needs a new driver; w_i: rested drivers who wait after run i has left"""
    P = Program()
    for place, events in queue_of_drivers(test).items():
        waiting, come = {}, 0
        for _, leaves, i in events:
            if leaves:
                w = P.column(f"w_{i}", 0, len(events), whole=False)
                P.row(f"run_{i}", "E", 1 - come, {**waiting, P.column(f"n_{i}", 1, whole=False): 1, w: -1})
                waiting, come = {w: 1}, 0
            else:
                come += 1
    return P


def driver_match_answer(test, on):
    R, new, out = test.table("run.csv"), {int(i) for _, i in on("n")}, []
    for events in queue_of_drivers(test).values():
        rested = []
        for _, leaves, i in events:
            if not leaves:
                rested.append(i)
            elif i not in new:
                out.append((R[rested.pop(0) - 1]["trip_id"], R[i - 1]["trip_id"]))
    return out


def driver_links(test):
    """pairs of runs that one driver can take one after the other within one day"""
    c, R, by = test.numbers, test.table("run.csv"), defaultdict(list)
    for j, r in enumerate(R, 1):
        by[r["origin"]].append((j, r))
    return [(i, j) for i, a in enumerate(R, 1) for j, b in by[a["destination"]] if b["departure_min"] >= a["arrival_min"] + c["shortest_break"] and b["arrival_min"] - a["departure_min"] <= c["longest_day"]]


def driver_days(test):
    """n_i: a day begins with run i; x_i_j: run j comes after run i; t_i_j: minutes on duty when run j begins; z_i: the same for a day that ends with run i"""
    P, R, most = Program(), test.table("run.csv"), test.numbers["longest_day"]
    leave, last = [0, *(r["departure_min"] for r in R)], [0, *(most - r["arrival_min"] + r["departure_min"] for r in R)]              # latest minute on duty for a run to begin
    come, go, on, off = ([{} for _ in leave] for _ in range(4))
    for i in range(1, len(leave)):
        come[i][P.column(f"n_{i}", 1)] = 1
        on[i][P.column(f"z_{i}", 0, last[i], whole=False)] = 1
    for i, j in driver_links(test):
        x, t = P.column(f"x_{i}_{j}"), P.column(f"t_{i}_{j}", 0, last[j], whole=False)
        come[j][x], go[i][x] = 1, leave[j] - leave[i]
        on[i][t], off[j][t] = 1, -1
        P.row(f"most_{i}_{j}", "L", 0, {t: 1, x: -last[j]})
        P.row(f"least_{i}_{j}", "G", 0, {t: 1, x: leave[i] - leave[j]})
    for i in range(1, len(leave)):
        P.row(f"run_{i}", "E", 1, come[i])
        P.row(f"next_{i}", "L", 1, dict.fromkeys(go[i], 1))
        P.row(f"clock_{i}", "E", 0, {**on[i], **off[i], **{x: -v for x, v in go[i].items()}})
        P.row(f"end_{i}", "L", last[i], {f"z_{i}": 1, **dict.fromkeys(go[i], last[i])})
    return P


def driver_days_answer(test, on):
    R, after = test.table("run.csv"), {int(i): int(j) for _, i, j in on("x")}
    out = []
    for d, i in enumerate(sorted(int(i) for _, i in on("n")), 1):
        while i:
            out.append((R[i - 1]["trip_id"], d))
            i = after.get(i)
    return out


def crowded_line(test):
    """y_d_t: a train leaves in direction d in minute t; q_d_t: riders who still wait after minute t; s_d_t: trains that stand there after minute t"""
    P, c, ends = Program(), test.numbers, {r["direction"]: r for r in test.table("end.csv")}
    come, T = defaultdict(dict), c["last_minute"]
    for r in test.table("riders.csv"):
        come[r["direction"]][r["minute"]] = r["riders"]
    other, all_trains = dict(zip(ends, reversed(list(ends)))), sum(r["trains_standing_here_in_the_morning"] for r in ends.values())
    for d in ends:
        so_far = 0
        for t in range(T + 1):
            so_far += come[d].get(t, 0)
            P.column(f"y_{d}_{t}", c["cost_of_a_run"])
            P.column(f"q_{d}_{t}", 1, so_far if t < T else 0, whole=False)
            P.column(f"s_{d}_{t}", 0, all_trains, whole=False)
    for d, r in ends.items():
        first, last, way = min(come[d]), max(come[d]), ends[other[d]]["minutes_to_other_end"]
        for t in range(T + 1):
            P.row(f"queue_{d}_{t}", "G", come[d].get(t, 0), {f"q_{d}_{t}": 1, f"y_{d}_{t}": c["places"], **({f"q_{d}_{t - 1}": -1} if t else {})})
            P.row(f"stand_{d}_{t}", "E", 0 if t else r["trains_standing_here_in_the_morning"], {f"s_{d}_{t}": 1, f"y_{d}_{t}": 1, **({f"s_{d}_{t - 1}": -1} if t else {}), **({f"y_{other[d]}_{t - way}": -1} if t >= way else {})})
            if t >= c["min_gap"] - 1:
                P.row(f"apart_{d}_{t}", "L", 1, {f"y_{d}_{x}": 1 for x in range(t - c["min_gap"] + 1, t + 1)})
            if first + c["max_gap"] <= t <= last + 1:
                P.row(f"often_{d}_{t}", "G", 1, {f"y_{d}_{x}": 1 for x in range(t - c["max_gap"], t)})
    return P


def crowded_line_answer(test, on):
    return sorted((int(d), int(t)) for _, d, t in on("y"))


def line_ways(test):
    """for every train: its sections from one passing place to the next, and for each block when the train is there if it never waits -> [(section, block, first minute, minutes that it takes)]"""
    waits = {r["place"]: r["trains_can_wait"] for r in test.table("place.csv")}
    run, B, out = {(r["block"], r["speed"]): r["minutes"] for r in test.table("minutes.csv")}, test.table("block.csv"), []
    for t in test.table("train.csv"):
        now, s, way = t["ready_minute"], 1, []
        for n, b in enumerate(B if t["direction"] == "out" else B[::-1]):
            s += n > 0 and waits[b["from_place"] if t["direction"] == "out" else b["to_place"]] == 1
            way.append((s, b["block"], now, run[b["block"], t["speed"]] + test.numbers["minutes_behind"]))
            now += run[b["block"], t["speed"]]
        out.append(way)
    return out


def line_trains(test):
    """z_i_s_k: the train in row i has waited more than k minutes when it leaves into its section s. Each train is a staircase, so a limit on a block has only 2 columns for each train"""
    P, W, ways, there = Program(), test.numbers["most_wait"], line_ways(test), defaultdict(list)
    for i, way in enumerate(ways, 1):
        last = way[-1][0]
        for s in range(1, last + 1):
            for k in range(W):
                P.column(f"z_{i}_{s}_{k}", int(s == last))
        for s in range(1, last + 1):
            for k in range(W):
                if k:
                    P.row(f"less_{i}_{s}_{k}", "L", 0, {f"z_{i}_{s}_{k}": 1, f"z_{i}_{s}_{k - 1}": -1})
                if s > 1:
                    P.row(f"later_{i}_{s}_{k}", "L", 0, {f"z_{i}_{s - 1}_{k}": 1, f"z_{i}_{s}_{k}": -1})
        for s, b, first, long in way:
            for t in range(first, first + long + W):
                there[b, t].append((i, s, t - first - long, t - first))  # the train is there if its wait is above the one number and not above the other
    tracks = {b["block"]: b["tracks"] for b in test.table("block.csv")}
    for (b, t), trains in sorted(there.items()):
        if len(trains) > tracks[b]:
            terms = {f"z_{i}_{s}_{k}": 1 for i, s, k, _ in trains if k >= 0}
            terms.update({f"z_{i}_{s}_{k}": -1 for i, s, _, k in trains if k < W})
            P.row(f"room_{b}_{t}", "L", tracks[b] - sum(k < 0 for _, _, k, _ in trains), terms)
    return P


def line_trains_answer(test, on):
    wait = defaultdict(int)
    for _, i, s, k in on("z"):
        wait[int(i), int(s)] = max(wait[int(i), int(s)], int(k) + 1)
    return [(t["train"], b, first + wait[i, s]) for i, (t, way) in enumerate(zip(test.table("train.csv"), line_ways(test)), 1) for s, b, first, _ in way]


def crew_pool(test):
    """the legal days that a program has used so far, models/TEST.days.csv.gz -> day -> its trains. There are millions of legal days, so the model holds only these"""
    days = defaultdict(list)
    with gzip.open(HERE / f"{test.name}.days.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            days[int(r["day"])].append(r["trip_id"])
    return days


def crew_days(test):
    """d_k: a crew works day k of the pool. Every train is on at least one day"""
    P, on = Program(), defaultdict(dict)
    for k, day in crew_pool(test).items():
        P.column(f"d_{k}", 1)
        for t in day:
            on[t][f"d_{k}"] = 1
    for i, r in enumerate(test.table("run.csv"), 1):
        P.row(f"run_{i}", "G", 1, on[r["trip_id"]])
    return P


def crew_days_answer(test, on):
    days = crew_pool(test)
    return [(t, c) for c, k in enumerate(sorted(int(k) for _, k in on("d")), 1) for t in days[k]]


def gate_times(test, r, p, q):
    """the minutes in which a stay holds its gate, if the landing moves by p and the departure by q"""
    c, a, d = test.numbers, r["arrival_minute"], r["departure_minute"]
    return (a + p if a is not None else d + q - c["minutes_at_gate_before_departure"]), (d + q if d is not None else a + p + c["minutes_at_gate_after_landing"])


def gates(test):
    """gates: how many; a_i_s, d_i_s: the landing, the departure of stay i moves by s - most_shift minutes"""
    P, c, S = Program(), test.numbers, test.table("stay.csv")
    most = c["most_shift"]
    move, starts, ends = range(-most, most + 1), defaultdict(list), defaultdict(list)
    P.column("gates", c["cost_of_a_gate"], len(S))
    for i, r in enumerate(S, 1):
        a, d = r["arrival_minute"], r["departure_minute"]
        A = {p: P.column(f"a_{i}_{p + most}", abs(p)) for p in move} if a is not None else {}
        B = {p: P.column(f"d_{i}_{p + most}", abs(p)) for p in move} if d is not None else {}
        for side, X in (("landing", A), ("departure", B)):
            if X:
                P.row(f"{side}_{i}", "E", 1, dict.fromkeys(X.values(), 1))
        if A and B:
            P.row(f"turn_{i}", "G", min(d - a, c["shortest_turn"]) - (d - a), {**{x: -p for p, x in A.items()}, **{x: p for p, x in B.items()}})
        for p in move:
            start, end = gate_times(test, r, p, p)
            starts[start].append((i, (A or B)[p]))
            ends[end + c["minutes_between_planes"]].append((i, (B or A)[p]))
    here, gone, at_gate = defaultdict(list), defaultdict(list), 0       # stay -> its columns so far; when all are there, the stay is a plain 1
    for t in sorted({*starts, *ends}):                                  # planes at a gate in minute t, with the minutes between two planes
        for side, now, sign in ((ends, gone, -1), (starts, here, 1)):
            for i, x in side[t]:
                now[i].append(x)
                if len(now[i]) == len(move):
                    del now[i]
                    at_gate += sign
        if starts[t]:
            terms = defaultdict(int, {"gates": -1})
            for now, sign in ((here, 1), (gone, -1)):
                for columns in now.values():
                    for x in columns:
                        terms[x] += sign
            P.row(f"minute_{t}", "L", -at_gate, terms)
    return P


def gates_answer(test, on):
    S, most = test.table("stay.csv"), test.numbers["most_shift"]
    p, q = ({int(i): int(s) - most for _, i, s in on(x)} for x in "ad")
    free, out, count = [], [], 0
    for start, end, i in sorted((*gate_times(test, r, p.get(i, 0), q.get(i, 0)), i) for i, r in enumerate(S, 1)):
        free.sort()
        if free and free[0][0] <= start:
            gate = free.pop(0)[1]
        else:
            count += 1
            gate = count
        free.append((end + test.numbers["minutes_between_planes"], gate))
        out.append((S[i - 1]["stay"], gate, p.get(i, 0), q.get(i, 0)))
    return out


def block_paths(test):
    """every way of every group of cars that is not too long -> group -> list of (yards, miles); the detour rule makes the list short"""
    c, Y = test.numbers, [r["yard_id"] for r in test.table("yard.csv")]
    miles, out = {(r["from_yard"], r["to_yard"]): r["miles"] for r in test.table("miles.csv")}, []
    left = dict(miles) | {(y, y): Fraction(0) for y in Y}                # fewest miles that are still to go, also if a direct entry of the table is a detour
    for m in Y:
        for a in Y:
            for b in Y:
                if (a, m) in left and (m, b) in left and left[a, m] + left[m, b] < left.get((a, b), math.inf):
                    left[a, b] = left[a, m] + left[m, b]
    most_blocks = c.get("most_blocks", len(Y))
    for g in test.table("group.csv"):
        most, found, open_ways = c["longest_detour"] * miles[g["origin"], g["destination"]], [], [((g["origin"],), Fraction(0))]
        while open_ways:
            way, far = open_ways.pop()
            for y in Y:
                if y not in way and (way[-1], y) in miles:
                    more = far + miles[way[-1], y]
                    if y == g["destination"]:
                        if more <= most:
                            found.append(((*way, y), more))
                    elif len(way) < most_blocks and more + left.get((y, g["destination"]), math.inf) <= most:
                        open_ways.append(((*way, y), more))
        out.append((g, sorted(found, key=lambda x: (len(x[0]), x[0]))))
    return out


def blocks(test):
    """p_k_i_j_...: group k travels from yard i to yard j and so on (rows of yard.csv); left_k: it stays behind; b_i_j: a block runs from i to j"""
    P, c = Program(), test.numbers
    yards = test.table("yard.csv")
    at = {r["yard_id"]: i for i, r in enumerate(yards, 1)}
    miles = {(r["from_yard"], r["to_yard"]): r["miles"] for r in test.table("miles.csv")}
    inside, first, sort, uses = defaultdict(dict), defaultdict(list), defaultdict(dict), defaultdict(dict)
    for k, (g, ways) in enumerate(block_paths(test), 1):
        direct = miles[g["origin"], g["destination"]]
        once = {P.column(f"left_{k}", g["cars"] * direct * c["dollars_a_car_mile_left_behind"]): 1}
        for way, far in ways:
            x = P.column(f"p_{k}_" + "_".join(str(at[y]) for y in way), g["cars"] * ((far - direct) * c["dollars_a_car_mile"] + sum(yards[at[y] - 1]["dollars_a_car"] for y in way[1:-1])))
            once[x] = 1
            for a, b in zip(way, way[1:]):
                inside[a, b][x] = g["cars"]
                uses[k, a, b][x] = 1
            for y in way[1:-1]:
                sort[y][x] = g["cars"]
        P.row(f"once_{k}", "E", 1, once)
    for a, b in sorted(inside, key=lambda e: (at[e[0]], at[e[1]])):
        first[a].append(P.column(f"b_{at[a]}_{at[b]}", c["dollars_a_block"]))
    for (k, a, b), xs in uses.items():
        P.row(f"runs_{k}_{at[a]}_{at[b]}", "L", 0, {**xs, f"b_{at[a]}_{at[b]}": -1})
    for (a, b), xs in inside.items():
        P.row(f"least_{at[a]}_{at[b]}", "G", 0, {**xs, f"b_{at[a]}_{at[b]}": -kinds.least_cars(test, miles[a, b])})
    for y, bs in first.items():
        P.row(f"tracks_{at[y]}", "L", yards[at[y] - 1]["tracks"], dict.fromkeys(bs, 1))
    for y, xs in sort.items():
        P.row(f"cars_{at[y]}", "L", yards[at[y] - 1]["cars"], xs)
    return P


def blocks_answer(test, on):
    yards, groups = test.table("yard.csv"), test.table("group.csv")
    return [(groups[int(k) - 1]["group_id"], n, yards[int(a) - 1]["yard_id"], yards[int(b) - 1]["yard_id"]) for _, k, *way in on("p") for n, (a, b) in enumerate(zip(way, way[1:]), 1)]


def lines_of_places(test):
    """place -> its departures in the order of time: (minute, row of trip.csv)"""
    out = defaultdict(list)
    for i, r in enumerate(test.table("trip.csv"), 1):
        out[r["from_place"]].append((r["start_minute"], i))
    return {p: sorted(v) for p, v in out.items()}


def fleet(test):
    """n_i: trip i starts with a new vehicle; e_i_p: after trip i its vehicle goes to place p, empty if that is another place, and joins the vehicles that
    wait there before departure k (row of trip.csv in the name: e_i_k); w_i: vehicles that wait at the place after trip i has left"""
    P, c, trips = Program(), test.numbers, test.table("trip.csv")
    line, empty = lines_of_places(test), defaultdict(dict)
    for r in test.table("empty.csv"):
        empty[r["from_place"]][r["to_place"]] = r["minutes"]
    come, out = defaultdict(dict), {}
    for i, r in enumerate(trips, 1):
        come[i][P.column(f"n_{i}", c["cost_of_a_vehicle"])] = 1
        ways = {}
        for p, way in [(r["to_place"], 0), *sorted(empty[r["to_place"]].items())]:
            free = r["end_minute"] + c["shortest_rest"] + way
            k = next((k for minute, k in line.get(p, ()) if minute >= free and k != i), None)
            if k is not None:
                x = P.column(f"e_{i}_{k}", way)
                come[k][x] = ways[x] = 1
        if ways:
            out[i] = ways
    for p, events in sorted(line.items()):
        for (_, a), (_, b) in zip(events, events[1:]):
            w = P.column(f"w_{a}", 0, upper=len(trips), whole=False)
            come[a][w], come[b][w] = -1, 1
    for i in come:
        P.row(f"trip_{i}", "E", 1, come[i])
    for i, ways in out.items():
        P.row(f"after_{i}", "L", 1, ways)
    return P


def fleet_answer(test, on):
    trips, new, goes = test.table("trip.csv"), {int(i) for _, i in on("n")}, {int(i): int(k) for _, i, k in on("e")}
    waiting, name, out, joins = defaultdict(list), 0, {}, defaultdict(list)
    for i, k in goes.items():
        joins[k].append(i)
    for i in sorted(range(1, len(trips) + 1), key=lambda i: (trips[i - 1]["start_minute"], i)):
        r = trips[i - 1]
        waiting[r["from_place"]] += [out[j] for j in joins[i] if j in out]
        if i in new or not waiting[r["from_place"]]:
            name += 1
            out[i] = name
        else:
            out[i] = waiting[r["from_place"]].pop(0)
    return [(trips[i - 1]["trip_id"], v) for i, v in sorted(out.items())]


def signal(test):
    """One traffic light as a phase-time network. Node (p, t): phase p is green at step t and has served its shortest green.
    go_p: the plan starts with phase p. y_p_t: phase p stays green in step t. x_p_r_t: it ends at step t, then come the clearance and the shortest green
    of phase r. Together they are one path from the start to the end. w_g_t: the queue of lane group g after step t, Newell's fluid queue."""
    P, step = Program(), test.numbers["step_seconds"]
    T, phases, groups, clear, short = kinds.signal_rules(test)
    into, out, lit = defaultdict(dict), defaultdict(dict), defaultdict(dict)

    def arc(name, a, b, steps):
        P.column(name)
        out[a][name], into[b][name] = -1, 1
        for g, t in steps:
            if t < T:
                lit[g, t][name] = groups[g]["lanes"]

    G = range(len(groups))
    green = lambda g, *p: groups[g]["green_in"].issuperset(p)
    for p in phases:
        arc(f"go_{p}", "start", (p, short[0, p]), [(g, t) for g in G if green(g, p) for t in range(short[0, p])])
    for t in range(T):
        for p in phases:
            if (p, t) in into:
                arc(f"y_{p}_{t}", (p, t), (p, t + 1), [(g, t) for g in G if green(g, p)])
                for r in phases:
                    if r != p:
                        a, b = t + clear[p, r], t + clear[p, r] + short[p, r]
                        arc(f"x_{p}_{r}_{t}", (p, t), (r, b), [(g, u) for g in G if green(g, p, r) for u in range(t, a)] + [(g, u) for g in G if green(g, r) for u in range(a, b)])
    P.row("start", "E", 1, dict.fromkeys(out["start"], 1))
    for p, t in sorted(k for k in into if k[1] < T):
        P.row(f"node_{p}_{t}", "E", 0, {**into[p, t], **out[p, t]})
    for g in G:
        cars = 0
        for t in range(T):
            cars += groups[g]["come"][t]
            P.column(f"w_{g + 1}_{t}", step, cars if t < T - 1 else 0, whole=False)
            before = {f"w_{g + 1}_{t - 1}": -1} if t else {}
            P.row(f"queue_{g + 1}_{t}", "G", groups[g]["come"][t], {f"w_{g + 1}_{t}": 1, **before, **lit[g, t]})
    return P


def signal_answer(test, on):
    step, (T, _, _, clear, _) = test.numbers["step_seconds"], kinds.signal_rules(test)
    (_, p), out, since = on("go")[0], [], 0
    for t, q, r in sorted((int(t), int(q), int(r)) for _, q, r, t in on("x")):
        if t + clear[q, r] >= T:                                        # a change that reaches past the end: stay instead
            break
        out.append((q, since * step, t * step))
        since, p = t + clear[q, r], r
    return out + [(int(p), since * step, T * step)]


MODELS = {f.__name__: (f, g) for f, g in ((merge, merge_answer), (yard, yard_answer), (small_vehicles, small_vehicles_answer), (hold, hold_answer), (driver_match, driver_match_answer), (gates, gates_answer), (signal, signal_answer), (blocks, blocks_answer), (fleet, fleet_answer), (driver_days, driver_days_answer), (crew_days, crew_days_answer), (crowded_line, crowded_line_answer), (line_trains, line_trains_answer))}


def has_model(test):
    return test.about["judge"] in MODELS and (test.about["judge"] != "crew_days" or (HERE / f"{test.name}.days.csv.gz").exists())


def answer(test, values):
    """values of the columns -> rows of the answer; a column counts as chosen from 0.5 on"""
    chosen = defaultdict(list)
    for name, v in values.items():
        if v > .5 and "_" in name:
            parts = name.split("_")
            chosen[parts[0]].append(parts)
    return MODELS[test.about["judge"]][1](test, lambda k: chosen[k])


def twin(test, low):
    """the model with one more row: the value stays below what is possible. A solver has to find out that no plan exists"""
    P = MODELS[test.about["judge"]][0](test)
    cost = {k: c for k, (c, _, _) in P.columns.items() if c}
    whole = all(c.denominator == 1 for c in cost.values())
    P.row("too_good", "L", math.ceil(low - 1e-6) - 1 if whole else Fraction(str(low)) * Fraction(999, 1000), cost)
    out = Path(__file__).resolve().parent / f"{test.name}-no-plan.mps.gz"
    P.write(out, test.name + "-no-plan")
    return out


def caution(test, values):
    """the merge model stops the clock LATEST minutes after a train is ready: did a plan come near this limit? (An empty train may wait for free.)"""
    if test.about["judge"] != "merge":
        return ""
    T, on = test.table("train.csv"), [k.split("_") for k, v in values.items() if v > .5 and k.startswith("x_")]
    longest = max((int(t) - T[int(i) - 1]["ready_minute"] for _, i, t in on if T[int(i) - 1]["riders_on_board"] > 0), default=0)
    return f"a train with riders waits {longest} minutes, close to the {LATEST} that the model allows: raise LATEST in models/write.py" if longest > LATEST - 10 else ""


def file(name):
    """the model file of a test. It is written the first time somebody asks for it, and again when a table has changed"""
    out, folder = HERE / f"{name}.mps.gz", HERE.parent / "tests" / name
    if (folder / "test.json").exists():
        test = core.Test(folder)
        source = [folder / "test.json", *(folder / s["file"] for s in test.about["tables"])]
        if has_model(test) and not (out.exists() and all(p.stat().st_mtime <= out.stat().st_mtime for p in source)):
            part = HERE / f"{name}.{os.getpid()}.part"
            MODELS[test.about["judge"]][0](test).write(part, name)
            os.replace(part, out)
    return out


def main(names):
    for name, test in core.tests().items():
        if (not names or name in names) and has_model(test):
            P = MODELS[test.about["judge"]][0](test)
            P.write(HERE / f"{name}.mps.gz", name)
            print(f"{name}: {len(P.rows):,} rows, {len(P.columns):,} columns ({sum(w for *_, w in P.columns.values()):,} whole), {sum(len(t) for *_, t in P.rows):,} entries")


if __name__ == "__main__":
    main(sys.argv[1:])
