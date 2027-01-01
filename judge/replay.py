"""What happens when a plan is carried out: one line for every event, in the order of time. The rules are the judge's; a plan that breaks one is not replayed.

    python grade.py replay TEST answer.csv        writes answer.replay.csv with the columns time, who, where, what
"""
from collections import defaultdict

import kinds
from core import plain


def merge(test, answer):
    T = {r["trip_id"]: r for r in test.table("train.csv")}
    for r in answer:
        t = T[r["trip_id"]]
        yield r["minute"], f"train {r['trip_id']}", "tunnel", f"passes with {float(t['riders_on_board']):g} riders, {r['minute'] - t['planned_minute']} minutes after the timetable"


def yard(test, answer):
    A, D = ({r[k]: r for r in test.table(f)} for f, k in (("arrival.csv", "arrival_id"), ("departure.csv", "departure_id")))
    for r in answer:
        a, d, where = A[r["arrival_id"]], D[r["departure_id"]], f"track {r['track']}" if r["track"] else "outside"
        yield a["minute"], f"train {r['arrival_id']}", f"{a['yard']}, {where}", f"comes in with {a['cars']} cars"
        yield d["minute"] + 1440, f"train {r['arrival_id']}", f"{a['yard']}, {where}", f"leaves as {r['departure_id']}"


def small_vehicles(test, answer):
    c, way, tours = test.numbers, {(r["train"], r["from_rider"], r["to_rider"]): r["minutes"] for r in test.table("minutes.csv")}, defaultdict(list)
    for r in answer:
        tours[r["train"], r["tour"]].append((r["position"], r["rider"]))
    for (train, tour), stops in tours.items():
        h, m = map(int, train.split(":"))
        riders = [i for _, i in sorted(stops)]
        t = h * 60 + m - sum(c["stop_min"] + way[train, a, b] for a, b in zip(riders, riders[1:] + [0]))
        for i, (a, b) in enumerate(zip(riders, riders[1:] + [0]), 1):
            yield t, f"van {tour} for the {train}", f"rider {a}", f"picks up, {i} on board"
            t += c["stop_min"] + way[train, a, b]
        yield t, f"van {tour} for the {train}", "station", f"brings {len(riders)} riders"


def hold(test, answer):
    held, last = {r["trip_id"]: r["hold_minutes"] for r in answer}, None
    for r in test.table("train.csv"):
        t = r["ready_minute"] + held[r["trip_id"]]
        yield t, f"train {r['trip_id']}", "station", f"leaves after a hold of {held[r['trip_id']]}, {t - last if last is not None else test.numbers['first_gap'] + held[r['trip_id']]} minutes behind the one before"
        last = t


def driver_match(test, answer):
    runs, takes, driver, n = {r["trip_id"]: r for r in test.table("run.csv")}, {r["departure_trip"]: r["arrival_trip"] for r in answer}, {}, 0
    for r in sorted(runs.values(), key=lambda r: (r["departure_min"], r["arrival_min"])):
        k = r["trip_id"]
        if k not in takes:
            n += 1
        driver[k] = driver[takes[k]] if k in takes else n
        yield r["departure_min"], f"driver {driver[k]}", r["origin"], f"starts trip {k}" + ("" if k in takes else ", fresh")
        yield r["arrival_min"], f"driver {driver[k]}", r["destination"], f"ends trip {k}"


def gates(test, answer):
    c, S = test.numbers, {r["stay"]: r for r in test.table("stay.csv")}
    for r in answer:
        a, d, p, q = S[r["stay"]]["arrival_minute"], S[r["stay"]]["departure_minute"], r["arrival_shift"], r["departure_shift"]
        s = a + p if a is not None else d + q - c["minutes_at_gate_before_departure"]
        e = d + q if d is not None else a + p + c["minutes_at_gate_after_landing"]
        yield s, f"stay {r['stay']}", f"gate {r['gate']}", "comes to the gate" + (f", landing moved by {p}" if p else "")
        yield e, f"stay {r['stay']}", f"gate {r['gate']}", "leaves the gate" + (f", departure moved by {q}" if q else "")


def signal(test, answer):
    step, (T, _, groups, clear, _) = test.numbers["step_seconds"], kinds.signal_rules(test)
    lit, before = [[False] * T for _ in groups], None
    for r in answer:
        p, a, b, was = r["phase"], r["green_from"] // step, r["green_until"] // step, before[0] if before else 0
        yield a * step, "light", f"phase {p}", f"green for {(b - a) * step} seconds"
        for g, on in zip(groups, lit):
            if p in g["green_in"]:
                on[before[1] if was in g["green_in"] else a:b] = [True] * (b - (before[1] if was in g["green_in"] else a))
        before = p, b
    for g, on in zip(groups, lit):
        queue = 0
        for t in range(T):
            queue += g["come"][t]
            go = min(queue, g["lanes"]) if on[t] else 0
            queue -= go
            yield (t + 1) * step, f"cars of {g['name']}", "stop line", f"{queue} wait, {go} leave"


def blocks(test, answer):
    yards, groups, inside = {r["yard_id"]: r["name"] for r in test.table("yard.csv")}, {r["group_id"]: r["cars"] for r in test.table("group.csv")}, defaultdict(list)
    for r in answer:
        inside[r["from_yard"], r["to_yard"]].append((r["group_id"], r["step"]))
    for (a, b), riders in sorted(inside.items()):
        for k, step in sorted(riders):
            yield step, f"group {k}", f"block {yards[a]} to {yards[b]}", f"{groups[k]} of {sum(groups[g] for g, _ in riders)} cars"


def fleet(test, answer):
    trips, empty, work = {r["trip_id"]: r for r in test.table("trip.csv")}, {(r["from_place"], r["to_place"]): r["minutes"] for r in test.table("empty.csv")}, defaultdict(list)
    for r in answer:
        work[r["vehicle"]].append(trips[r["trip_id"]])
    for v, day in work.items():
        day.sort(key=lambda t: (t["start_minute"], t["end_minute"]))
        for a, b in zip([None, *day], day):
            if a and a["to_place"] != b["from_place"]:
                yield a["end_minute"], f"vehicle {v}", f"place {a['to_place']}", f"drives empty to place {b['from_place']}, {empty[a['to_place'], b['from_place']]} minutes"
            yield b["start_minute"], f"vehicle {v}", f"place {b['from_place']}", f"starts trip {b['trip_id']}, line {b['line']}"
            yield b["end_minute"], f"vehicle {v}", f"place {b['to_place']}", f"ends trip {b['trip_id']}"


def driver_days(test, answer):
    runs, work = {r["trip_id"]: r for r in test.table("run.csv")}, defaultdict(list)
    for r in answer:
        work[r["driver"]].append(runs[r["trip_id"]])
    for v, day in work.items():
        day.sort(key=lambda t: (t["departure_min"], t["arrival_min"]))
        for n, r in enumerate(day):
            yield r["departure_min"], f"driver {v}", r["origin"], f"starts trip {r['trip_id']}" + (f" after a break of {r['departure_min'] - day[n - 1]['arrival_min']} minutes" if n else ", the day begins")
            yield r["arrival_min"], f"driver {v}", r["destination"], f"ends trip {r['trip_id']}" + (f"; the day ends after {r['arrival_min'] - day[0]['departure_min']} minutes" if r is day[-1] else "")


def crew_days(test, answer):
    runs, work, seen = {r["trip_id"]: r for r in test.table("run.csv")}, defaultdict(list), set()
    for r in answer:
        work[r["crew"]].append((runs[r["trip_id"]], "rides along on" if r["trip_id"] in seen else "runs"))
        seen.add(r["trip_id"])
    for v, day in work.items():
        day.sort(key=lambda t: (t[0]["departure_min"], t[0]["arrival_min"]))
        for n, (r, does) in enumerate(day):
            yield r["departure_min"], f"crew {v}", r["origin"], f"{does} train {r['trip_id']}" + (f" after {r['departure_min'] - day[n - 1][0]['arrival_min']} minutes" if n else ", the day begins")
            yield r["arrival_min"], f"crew {v}", r["destination"], f"arrives with train {r['trip_id']}" + ("; home again" if r is day[-1][0] else "")


def crowded_line(test, answer):
    come, places = defaultdict(dict), test.numbers["places"]
    names = {r["direction"]: r["name"] for r in test.table("end.csv")}
    for r in test.table("riders.csv"):
        come[r["direction"]][r["minute"]] = r["riders"]
    for d, name in names.items():
        queue, leaves = 0, {r["minute"] for r in answer if r["direction"] == d}
        for t in range(test.numbers["last_minute"] + 1):
            queue += come[d].get(t, 0)
            if t in leaves:
                board = min(queue, places)
                queue -= board
                yield t, "train", name, f"leaves with {board} new riders" + (f", {queue} stay behind" if queue else ", nobody stays behind")


def line_trains(test, answer):
    blocks, enter = test.table("block.csv"), {(r["train"], r["block"]): r["minute"] for r in answer}
    run = {(r["block"], r["speed"]): r["minutes"] for r in test.table("minutes.csv")}
    for t in test.table("train.csv"):
        now, out = t["ready_minute"], t["direction"] == "out"
        for n, b in enumerate(blocks if out else blocks[::-1]):
            at, go = b["from_place"] if out else b["to_place"], enter[t["train"], b["block"]]
            if go > now or n == 0:
                yield go, f"train {t['train']}", f"place {at}", ("starts" if n == 0 else "goes on") + (f" after {go - now} minutes of waiting" if go > now else " on time")
            now = go + run[b["block"], t["speed"]]
        yield now, f"train {t['train']}", f"place {b['to_place'] if out else b['from_place']}", "arrives"


EVENTS = {f.__name__: f for f in (merge, yard, small_vehicles, hold, driver_match, gates, signal, blocks, fleet, driver_days, crew_days, crowded_line, line_trains)}


def events(test, path):
    return sorted(((plain(t), who, where, what) for t, who, where, what in EVENTS[test.about["judge"]](test, test.answer(path))), key=lambda e: (e[0], str(e[1])))
