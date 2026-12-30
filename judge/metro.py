"""Judge of the metro tests. Standard library only.

Every answer is legal or not. If it breaks a rule, the first broken rule is named. If it is legal, its value is counted again from the data.
The function `feeder` comes from City Transit AI Bench, see LICENSE-MIT.txt in this folder.
"""
import csv
import json
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

TESTS = {int(p.name.split("-")[1]): p for p in sorted((Path(__file__).resolve().parents[1] / "tests").glob("metro-*"))}


class Broken(Exception):
    pass


def need(ok, text):
    if not ok:
        raise Broken(text)


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def table(k, name):
    return rows(TESTS[k] / name)


def rule(k):
    return json.loads((TESTS[k] / "rules.json").read_text(encoding="utf-8"))


def once(items, what):
    items = list(items); seen = set()
    for x in items:
        need(x not in seen, f"{what} {x} is listed twice"); seen.add(x)
    return seen


def feeder(c, plan):
    total, seen = 0, []
    for k, tours in enumerate(plan["tours"]):
        D = c["trains"][k]["minutes"]
        met = []
        for tour in tours:
            assert len(tour) <= c["places"], "too many riders in a vehicle"
            ride = [c["stop_min"] + D[a][b] for a, b in zip(tour, tour[1:] + [0])]
            assert sum(ride) <= c["longest_ride_min"], "the first rider sits too long"
            total += D[0][tour[0]] + sum(ride) + c["tour_min"]
            met += tour
        assert sorted(met) == list(range(1, len(D))), "a rider is missed or picked up twice"
        seen += met
    return total, len(seen)


def j01(ans):
    c, day, wrong = rule(1), defaultdict(dict), 0
    for r in table(1, "riders_by_hour.csv"):
        day[r["date"]][int(r["hour"])] = int(r["riders"])
    got = {r["date"]: r for r in ans}
    for d, h in day.items():
        q, most, last, area, m, end = Fraction(0), Fraction(0), 0, Fraction(0), 300, 1440
        while m < end or q > 0:
            n = Fraction(h.get(m // 60, 0), 60); area += q + n / 2; q += n; m += 1                                          # riders come evenly during the minute
            if m >= c["first_train_minute"] and (m - c["first_train_minute"]) % c["every_minutes"] == 0:
                q = max(Fraction(0), q - c["places"])
                if q > 0:
                    last = m
                most = max(most, q)
        a = got.get(d)
        wrong += 3 if a is None else (abs(float(a["most_left_behind"]) - most) > 1) + (int(float(a["last_minute_with_riders_left"])) != last) + (abs(float(a["waiting_rider_minutes"]) - float(area)) > .001 * float(area))
    return 100 * wrong / (3 * len(day))


def j05(ans):
    c, T = rule(5), {r["trip_id"]: r for r in table(5, "train.csv")}; t = {r["trip_id"]: float(r["minute"]) for r in ans}; once((r["trip_id"] for r in ans), "trip"); need(set(t) == set(T), "a trip is missing or unknown"); cost = 0.0
    for k, r in T.items():
        need(t[k] >= float(r["ready_minute"]) - 1e-9, f"trip {k} passes before it is there"); cost += float(r["riders_on_board"]) * (t[k] - float(r["planned_minute"]))
    o = sorted(T, key=t.get)
    for a, b in zip(o, o[1:]):
        need(t[b] - t[a] >= c["minutes_between_trains"] - 1e-9, f"trips {a} and {b} are too close")
    for branch in ("north", "south"):
        plan = [k for k, r in T.items() if r["branch"] == branch]; need([k for k in o if T[k]["branch"] == branch] == plan, f"a train passes another one on the {branch} branch")
    return cost


def j09(ans):
    A = {r["arrival_id"]: r for r in table(9, "arrival.csv")}; Z = {r["departure_id"]: r for r in table(9, "departure.csv")}; T = {(r["yard"], r["track"]): int(r["cars"]) for r in table(9, "track.csv")}; on = defaultdict(list)
    need(once((r["arrival_id"] for r in ans), "train") == set(A), "a train of the evening is missing or unknown"); need(once((r["departure_id"] for r in ans), "departure") == set(Z), "a departure of the morning is missing or unknown")
    c, outside = rule(9), 0
    for r in ans:
        a, z = A[r["arrival_id"]], Z[r["departure_id"]]; need(a["yard"] == z["yard"] and a["cars"] == z["cars"], f"{r['arrival_id']} cannot leave as {r['departure_id']}: other yard or other length")
        if not r["track"]:                                                           # sleeps somewhere else
            outside += 1; continue
        need((a["yard"], r["track"]) in T, f"no track {r['track']} in {a['yard']}"); need(int(z["minute"]) + 1440 - int(a["minute"]) >= c["shortest_stay_minutes"], f"{r['arrival_id']} leaves too early as {r['departure_id']}"); on[a["yard"], r["track"]].append((int(a["minute"]), int(z["minute"]), int(a["cars"]), r["arrival_id"]))
    for q, v in on.items():
        need(sum(x[2] for x in v) <= T[q], f"track {q[1]} in {q[0]} is too short")
        for x in v:
            for y in v:
                need(not (x[0] < y[0] and x[1] < y[1]), f"track {q[1]} in {q[0]}: {y[3]} stands in the way of {x[3]}")
    return c["value_of_a_train_without_a_track"] * outside + len(on)


def j13(ans):
    c = rule(13); M = defaultdict(dict)
    for r in table(13, "minutes.csv"):
        M[r["train"]][int(r["from_rider"]), int(r["to_rider"])] = float(r["minutes"])
    names = list(M); D = [[[0 if i == j else M[t][i, j] for j in range(int(math.sqrt(len(M[t]))) + 1)] for i in range(int(math.sqrt(len(M[t]))) + 1)] for t in names]; tours = defaultdict(list)
    for r in ans:
        need(r["train"] in M, f"no train {r['train']}"); tours[r["train"], r["tour"]].append((int(r["position"]), int(r["rider"])))
    return feeder({**c, "trains": [dict(minutes=d) for d in D]}, {"tours": [[[x for _, x in sorted(v)] for (t, _), v in tours.items() if t == n] for n in names]})[0]


def j17(ans):
    c, Y = rule(17), table(17, "train.csv"); h = {r["trip_id"]: int(r["hold_minutes"]) for r in ans}; need(once((r["trip_id"] for r in ans), "trip") == {r["trip_id"] for r in Y}, "a train is missing or unknown"); need(all(0 <= v <= c["longest_hold"] for v in h.values()), "a hold is too long"); last, cost = None, 0.0
    for r in Y:
        t = int(r["ready_minute"]) + h[r["trip_id"]]; gap = c["first_gap"] + h[r["trip_id"]] if last is None else t - last; need(gap >= c["minutes_between_trains"], f"train {r['trip_id']} is too close to the one before"); last = t; cost += float(r["riders_on_board"]) * h[r["trip_id"]] + float(r["riders_a_minute_further_on"]) * gap ** 2 / 2
    return cost


def j21(ans):
    c, T = rule(21), {r["trip_id"]: r for r in table(21, "run.csv")}; once((r["arrival_trip"] for r in ans), "arrival"); once((r["departure_trip"] for r in ans), "departure")
    for r in ans:
        need(r["arrival_trip"] in T and r["departure_trip"] in T, f"unknown trip in {r}"); a, d = T[r["arrival_trip"]], T[r["departure_trip"]]; need(a["destination"] == d["origin"], f"trip {r['departure_trip']} starts somewhere else"); need(int(d["departure_min"]) - int(a["arrival_min"]) >= c["shortest_break"], f"no break before trip {r['departure_trip']}")
    return len(T) - len(ans)


def grade(k, path):
    """-> (value or None, note)"""
    try:
        return round(float(globals()["j%02d" % k](rows(path))), 6), "legal"
    except (Broken, AssertionError) as e:
        return None, ": ".join(str(a) for a in e.args)
