"""The judges. One function for each kind of question, not for each test: a test of the same kind from another city needs no new code.

Each function gets the test and the rows of the answer. It stops at the first broken rule (`need`) or returns the value and its parts.
"""
import math
from collections import defaultdict
from fractions import Fraction

from core import Broken, all_of, need, once, plain


def platform_queue(test, answer):
    """riders wait on one platform; are the reported numbers right?"""
    c, days = test.numbers, defaultdict(dict)
    for r in test.table("riders_by_hour.csv"):
        days[r["date"]][r["hour"]] = r["riders"]
    got = {r["date"]: r for r in answer}
    once((r["date"] for r in answer), "date")
    need(set(got) <= set(days), f"there is no date {next((d for d in got if d not in days), '')}")
    wrong = 0
    for day, riders in days.items():
        queue = most = area = Fraction(0)
        last, minute = 0, 300
        while minute < 1440 or queue > 0:
            come = Fraction(riders.get(minute // 60, 0), 60)
            area += queue + come / 2                                    # riders come evenly during the minute
            queue += come
            minute += 1
            if minute >= c["first_train_minute"] and (minute - c["first_train_minute"]) % c["every_minutes"] == 0:
                queue = max(Fraction(0), queue - c["places"])
                if queue > 0:
                    last = minute
                most = max(most, queue)
        a = got.get(day)
        if a is None:
            wrong += 3
        else:
            wrong += abs(a["most_left_behind"] - most) > c["tolerance_riders"]
            wrong += a["last_minute_with_riders_left"] != last
            wrong += abs(a["waiting_rider_minutes"] - area) > c["tolerance_waiting_percent"] / 100 * area
    return Fraction(100 * wrong, 3 * len(days)), {"wrong numbers": wrong, "of": 3 * len(days)}


def merge(test, answer):
    """trains of two branches take turns on one track"""
    trains = {r["trip_id"]: r for r in test.table("train.csv")}
    all_of((r["trip_id"] for r in answer), set(trains), "trip")
    at, gap, cost, late = {r["trip_id"]: r["minute"] for r in answer}, test.numbers["minutes_between_trains"], Fraction(0), 0
    for k, r in trains.items():
        need(at[k] >= r["ready_minute"], f"trip {k} passes before it is there")
        cost += r["riders_on_board"] * (at[k] - r["planned_minute"])
        late += at[k] > r["planned_minute"]
    order = sorted(trains, key=at.get)
    for a, b in zip(order, order[1:]):
        need(at[b] - at[a] >= gap, f"trips {a} and {b} are less than {gap} minutes apart")
    for branch in sorted({r["branch"] for r in trains.values()}):
        plan = [k for k, r in trains.items() if r["branch"] == branch]
        need([k for k in order if trains[k]["branch"] == branch] == plan, f"a train passes another one on the {branch} branch")
    return cost, {"trains behind the timetable": late}


def crowded_line(test, answer):
    """both directions of a crowded line, minute by minute: riders wait, trains fill up, and a train can only leave where one stands"""
    c, ends = test.numbers, {r["direction"]: r for r in test.table("end.csv")}
    once(((r["direction"], r["minute"]) for r in answer), "the departure")
    come, go, waited = defaultdict(dict), {d: [] for d in ends}, 0
    for r in test.table("riders.csv"):
        come[r["direction"]][r["minute"]] = r["riders"]
    for r in answer:
        need(r["direction"] in ends, f"there is no direction {r['direction']}")
        need(0 <= r["minute"] <= c["last_minute"], f"minute {r['minute']} is not between 0 and {c['last_minute']}")
        go[r["direction"]].append(r["minute"])
    longest, most = 0, 0
    for d, trains in go.items():
        trains.sort()
        for a, b in zip(trains, trains[1:]):
            need(b - a >= c["min_gap"], f"direction {d}: trains at {a} and {b} are less than {c['min_gap']} minutes apart")
        first, last, leaves, queue = min(come[d]), max(come[d]), set(trains), 0
        for t in range(first + c["max_gap"], last + 2):
            need(any(t - k in leaves for k in range(1, c["max_gap"] + 1)), f"direction {d}: no train in the {c['max_gap']} minutes before minute {t}")
        for t in range(c["last_minute"] + 1):                           # riders of a minute may take the train of that minute
            queue += come[d].get(t, 0)
            most = max(most, queue)
            if t in leaves:
                queue = max(0, queue - c["places"])
            longest = max(longest, queue)
            waited += queue
        need(queue == 0, f"direction {d}: {queue} riders are still there at the end of the day")
    other = {a: b for a, b in zip(ends, reversed(list(ends)))}
    for d, r in ends.items():                                           # trains that stand at each end; at the same minute arrivals come first
        moves = sorted([(t, 1) for t in go[d]] + [(t + ends[other[d]]["minutes_to_other_end"], 0) for t in go[other[d]]])
        stand = r["trains_standing_here_in_the_morning"]
        for t, leaves in moves:
            stand += -1 if leaves else 1
            need(stand >= 0, f"direction {d}: no train stands there in minute {t}")
    runs, riders = len(answer), sum(sum(x.values()) for x in come.values())
    return waited + c["cost_of_a_run"] * runs, {"minutes that all riders wait": waited, "minutes per rider": round(waited / riders, 2), "runs": runs, "most riders left behind by a train": longest}


def line_trains(test, answer):
    """trains of both directions share the blocks of a line; a train waits only before it starts or at a passing place, clear of the line"""
    c, places, blocks = test.numbers, {r["place"]: r for r in test.table("place.csv")}, test.table("block.csv")
    run = {(r["block"], r["speed"]): r["minutes"] for r in test.table("minutes.csv")}
    all_of(((r["train"], r["block"]) for r in answer), {(t["train"], b["block"]) for t in test.table("train.csv") for b in blocks}, "train and block")
    enter, there, waits = {(r["train"], r["block"]): r["minute"] for r in answer}, defaultdict(list), []
    for t in test.table("train.csv"):
        now, lost = t["ready_minute"], 0
        for n, b in enumerate(blocks if t["direction"] == "out" else blocks[::-1]):
            at, wait = b["from_place"] if t["direction"] == "out" else b["to_place"], enter[t["train"], b["block"]] - now
            need(wait >= 0, f"train {t['train']} enters block {b['block']} at minute {now + wait}, but it can be there only at {now}")
            need(wait == 0 or n == 0 or places[at]["trains_can_wait"], f"train {t['train']} waits {wait} minutes at place {at}, where no train can wait")
            lost, end = lost + wait, now + wait + run[b["block"], t["speed"]]
            there[b["block"]].append((now + wait, end + c["minutes_behind"], t["train"]))
            now = end
        need(lost <= c["most_wait"], f"train {t['train']} waits {lost} minutes in all, more than {c['most_wait']}")
        waits.append(lost)
    for b in blocks:
        for start, _, who in there[b["block"]]:                         # the most trains are there when one of them enters
            now = [x for a, z, x in there[b["block"]] if a <= start < z]
            need(len(now) <= b["tracks"], f"block {b['block']} has {b['tracks']} track{'s' * (b['tracks'] > 1)}, but in minute {start} the trains {', '.join(map(str, sorted(now)))} are on it")
    return sum(waits), {"minutes that all trains wait": sum(waits), "trains": len(waits), "trains that wait": sum(w > 0 for w in waits), "longest wait of a train": max(waits)}


def yard(test, answer):
    """trains sleep on dead-end tracks and leave in the morning"""
    c = test.numbers
    arrive = {r["arrival_id"]: r for r in test.table("arrival.csv")}
    leave = {r["departure_id"]: r for r in test.table("departure.csv")}
    length = {(r["yard"], r["track"]): r["cars"] for r in test.table("track.csv")}
    all_of((r["arrival_id"] for r in answer), set(arrive), "arrival")
    all_of((r["departure_id"] for r in answer), set(leave), "departure")
    on, outside = defaultdict(list), 0
    for r in answer:
        a, z = arrive[r["arrival_id"]], leave[r["departure_id"]]
        need(a["yard"] == z["yard"] and a["cars"] == z["cars"], f"{r['arrival_id']} cannot leave as {r['departure_id']}: other yard or other length")
        if r["track"] is None:                                          # stands somewhere else
            outside += 1
            continue
        need((a["yard"], r["track"]) in length, f"there is no track {r['track']} in {a['yard']}")
        need(z["minute"] + 1440 - a["minute"] >= c["shortest_stay_minutes"], f"{r['arrival_id']} leaves too early as {r['departure_id']}")
        on[a["yard"], r["track"]].append((a["minute"], z["minute"], a["cars"], r["arrival_id"]))
    for (place, track), trains in on.items():
        need(sum(x[2] for x in trains) <= length[place, track], f"track {track} in {place} is too short")
        for x in trains:
            for y in trains:
                need(not (x[0] < y[0] and x[1] < y[1]), f"track {track} in {place}: {y[3]} stands in the way of {x[3]}")
    return c["value_of_a_train_without_a_track"] * outside + len(on), {"tracks": len(on), "trains without a track": outside}


def small_vehicles(test, answer):
    """vans bring riders to a train"""
    c, minutes = test.numbers, defaultdict(dict)
    for r in test.table("minutes.csv"):
        minutes[r["train"]][r["from_rider"], r["to_rider"]] = r["minutes"]
    all_of(((r["train"], r["rider"]) for r in answer), {(t, i) for t, m in minutes.items() for i, _ in m if i}, "train and rider")
    once(((r["train"], r["tour"], r["position"]) for r in answer), "train, tour and position")
    tours, total = defaultdict(list), 0
    for r in answer:
        tours[r["train"], r["tour"]].append((r["position"], r["rider"]))
    for (train, name), stops in tours.items():
        way = [i for _, i in sorted(stops)]
        need(len(way) <= c["places"], f"tour {name} to train {train} has too many riders")
        ride = sum(c["stop_min"] + minutes[train][a, b] for a, b in zip(way, way[1:] + [0]))
        need(ride <= c["longest_ride_min"], f"tour {name} to train {train}: the first rider sits {ride} minutes")
        total += minutes[train][0, way[0]] + ride + c["tour_min"]
    return total, {"tours": len(tours)}


def hold(test, answer):
    """trains wait a little to even out the gaps"""
    c, trains, held = test.numbers, test.table("train.csv"), {r["trip_id"]: r["hold_minutes"] for r in answer}
    all_of((r["trip_id"] for r in answer), {r["trip_id"] for r in trains}, "trip")
    cost, last = Fraction(0), None
    for r in trains:
        h = held[r["trip_id"]]
        need(0 <= h <= c["longest_hold"], f"trip {r['trip_id']} is held {h} minutes, allowed are 0 to {c['longest_hold']}")
        leaves = r["ready_minute"] + h
        gap = c["first_gap"] + h if last is None else leaves - last
        need(gap >= c["minutes_between_trains"], f"trip {r['trip_id']} is too close to the one before")
        last = leaves
        cost += r["riders_on_board"] * h + r["riders_a_minute_further_on"] * Fraction(gap ** 2, 2)
    return cost, {"trains held": sum(h > 0 for h in held.values())}


def driver_match(test, answer):
    """a driver gets off a run, rests, and takes a later one from the same place"""
    runs, rest = {r["trip_id"]: r for r in test.table("run.csv")}, test.numbers["shortest_break"]
    once((r["arrival_trip"] for r in answer), "arrival trip")
    once((r["departure_trip"] for r in answer), "departure trip")
    for r in answer:
        for k in ("arrival_trip", "departure_trip"):
            need(r[k] in runs, f"there is no trip {r[k]}")
        a, d = runs[r["arrival_trip"]], runs[r["departure_trip"]]
        need(a["destination"] == d["origin"], f"trip {r['departure_trip']} does not start where trip {r['arrival_trip']} ends")
        need(d["departure_min"] - a["arrival_min"] >= rest, f"the break before trip {r['departure_trip']} is too short")
    return len(runs) - len(answer), {"runs": len(runs), "runs with a rested driver": len(answer)}


def gates(test, answer):
    """planes at gates; flights may move a few minutes"""
    c, stays = test.numbers, {r["stay"]: r for r in test.table("stay.csv")}
    all_of((r["stay"] for r in answer), set(stays), "stay")
    at, moved = defaultdict(list), 0
    for r in answer:
        s, p, q = stays[r["stay"]], r["arrival_shift"], r["departure_shift"]
        a, d = s["arrival_minute"], s["departure_minute"]
        need(max(abs(p), abs(q)) <= c["most_shift"], f"stay {r['stay']} is moved too far")
        need(not (a is None and p) and not (d is None and q), f"stay {r['stay']} moves a flight that it does not have")
        start = a + p if a is not None else d + q - c["minutes_at_gate_before_departure"]
        end = d + q if d is not None else a + p + c["minutes_at_gate_after_landing"]
        if a is not None and d is not None:
            need(end - start >= min(d - a, c["shortest_turn"]), f"the turn of stay {r['stay']} is too short")
        moved += abs(p) + abs(q)
        at[r["gate"]].append((start, end, r["stay"]))
    for gate, planes in at.items():
        planes.sort()
        for x, y in zip(planes, planes[1:]):
            need(y[0] >= x[1] + c["minutes_between_planes"], f"stays {x[2]} and {y[2]} are too close at gate {gate}")
    return c["cost_of_a_gate"] * len(at) + moved, {"gates": len(at), "minutes moved": moved}


def least_cars(test, miles):
    """a block runs as a group of cars through a yard without being taken apart; a longer one needs more cars"""
    c = test.numbers
    return c["least_cars_short"] if miles < c["short_miles"] else c["least_cars_long"] if miles > c["long_miles"] else c["least_cars_medium"]


def blocks(test, answer):
    """freight cars travel in blocks from yard to yard; a yard on the way takes the block apart and sorts the cars"""
    c, yards = test.numbers, {r["yard_id"]: r for r in test.table("yard.csv")}
    groups, miles = {r["group_id"]: r for r in test.table("group.csv")}, {(r["from_yard"], r["to_yard"]): r["miles"] for r in test.table("miles.csv")}
    once(((r["group_id"], r["step"]) for r in answer), "group and step")
    way, inside, sorted_cars, cost, left = defaultdict(list), defaultdict(int), defaultdict(int), Fraction(0), 0
    for r in answer:
        need(r["group_id"] in groups, f"there is no group {r['group_id']}")
        need((r["from_yard"], r["to_yard"]) in miles, f"group {r['group_id']}: there is no way from {r['from_yard']} to {r['to_yard']}")
        way[r["group_id"]].append((r["step"], r["from_yard"], r["to_yard"]))
    for k, g in groups.items():
        direct = miles[g["origin"], g["destination"]]
        if k not in way:                                                # stays behind and travels some other way
            left += 1
            cost += g["cars"] * direct * c["dollars_a_car_mile_left_behind"]
            continue
        path = sorted(way[k])
        stops = [path[0][1]] + [b for _, _, b in path]
        need(stops[0] == g["origin"] and stops[-1] == g["destination"], f"group {k} must travel from {g['origin']} to {g['destination']}")
        need(all(x[2] == y[1] for x, y in zip(path, path[1:])), f"group {k}: a block must start where the one before ends")
        need(len(set(stops)) == len(stops), f"group {k} comes twice to the same yard")
        need(len(path) <= c.get("most_blocks", len(path)), f"group {k} rides in {len(path)} blocks, allowed are {c.get('most_blocks')}")
        far = sum(miles[a, b] for a, b in zip(stops, stops[1:]))
        need(far <= c["longest_detour"] * direct, f"group {k} travels {float(far):g} miles, allowed are {float(c['longest_detour'] * direct):g}")
        cost += g["cars"] * (far - direct) * c["dollars_a_car_mile"]
        for a, b in zip(stops, stops[1:]):
            inside[a, b] += g["cars"]
        for y in stops[1:-1]:
            sorted_cars[y] += g["cars"]
            cost += g["cars"] * yards[y]["dollars_a_car"]
    out = defaultdict(int)
    for (a, b), cars in inside.items():
        need(cars >= least_cars(test, miles[a, b]), f"the block from {a} to {b} has {cars} cars and needs {least_cars(test, miles[a, b])}")
        out[a] += 1
    for y, n in out.items():
        need(n <= yards[y]["tracks"], f"yard {y} builds {n} blocks and has {yards[y]['tracks']} tracks for them")
    for y, n in sorted_cars.items():
        need(n <= yards[y]["cars"], f"yard {y} sorts {n} cars, allowed are {yards[y]['cars']}")
    return cost + c["dollars_a_block"] * len(inside), {"blocks": len(inside), "groups left behind": left, "cars sorted on the way": sum(sorted_cars.values())}


def fleet(test, answer):
    """which vehicle runs which trip; between two trips it waits or drives empty to another place"""
    c, trips = test.numbers, {r["trip_id"]: r for r in test.table("trip.csv")}
    empty = {(r["from_place"], r["to_place"]): r["minutes"] for r in test.table("empty.csv")}
    all_of((r["trip_id"] for r in answer), set(trips), "trip")
    work, driven = defaultdict(list), 0
    for r in answer:
        work[r["vehicle"]].append(trips[r["trip_id"]])
    for name, day in work.items():
        day.sort(key=lambda t: (t["start_minute"], t["end_minute"]))
        for a, b in zip(day, day[1:]):
            here, there = a["to_place"], b["from_place"]
            need(here == there or (here, there) in empty, f"vehicle {name} cannot drive empty from place {here} to {there}: too far")
            way = 0 if here == there else empty[here, there]
            need(b["start_minute"] >= a["end_minute"] + c["shortest_rest"] + way, f"vehicle {name} is too late for trip {b['trip_id']}: trip {a['trip_id']} ends at {a['end_minute']}, rest {c['shortest_rest']}, empty run {way}")
            driven += way
    return c["cost_of_a_vehicle"] * len(work) + driven, {"vehicles": len(work), "empty minutes": driven}


def driver_days(test, answer):
    """whole working days: a driver starts every run where the last one ended, has a break in between, and goes home in time"""
    c, runs = test.numbers, {r["trip_id"]: r for r in test.table("run.csv")}
    all_of((r["trip_id"] for r in answer), set(runs), "trip")
    work, longest = defaultdict(list), 0
    for r in answer:
        work[r["driver"]].append(runs[r["trip_id"]])
    for name, day in work.items():
        day.sort(key=lambda t: (t["departure_min"], t["arrival_min"]))
        for a, b in zip(day, day[1:]):
            need(a["destination"] == b["origin"], f"driver {name}: trip {b['trip_id']} starts in {b['origin']}, but trip {a['trip_id']} ends in {a['destination']}")
            need(b["departure_min"] - a["arrival_min"] >= c["shortest_break"], f"driver {name}: the break before trip {b['trip_id']} is {b['departure_min'] - a['arrival_min']} minutes, it needs {c['shortest_break']}")
        on_duty = day[-1]["arrival_min"] - day[0]["departure_min"]
        need(on_duty <= c["longest_day"], f"the day of driver {name} lasts {on_duty} minutes, allowed are {c['longest_day']}")
        longest = max(longest, on_duty)
    return len(work), {"drivers": len(work), "runs": len(runs), "longest day in minutes": longest}


def crew_days(test, answer):
    """whole days of train crews: out and home again, several crews may be on one train, and a long rest at home does not count as work"""
    c, runs, work = test.numbers, {r["trip_id"]: r for r in test.table("run.csv")}, defaultdict(list)
    once(((r["trip_id"], r["crew"]) for r in answer), "the pair of train and crew")
    for r in answer:
        need(r["trip_id"] in runs, f"there is no train {r['trip_id']}")
        work[r["crew"]].append(runs[r["trip_id"]])
    missing = set(runs) - {r["trip_id"] for r in answer}
    need(not missing, f"train {next(iter(sorted(missing)), '')} has no crew")
    longest = split = 0
    for name, day in work.items():
        day.sort(key=lambda t: (t["departure_min"], t["arrival_min"]))
        home, rested = day[0]["origin"], False
        for a, b in zip(day, day[1:]):
            need(a["destination"] == b["origin"], f"crew {name}: train {b['trip_id']} starts in {b['origin']}, but train {a['trip_id']} ends in {a['destination']}")
            free = b["departure_min"] - a["arrival_min"]
            need(free >= c["shortest_break"], f"crew {name}: there are {free} minutes before train {b['trip_id']}, it needs {c['shortest_break']}")
            rested = rested or (a["destination"] == home and free >= c["long_rest"])
        need(day[-1]["destination"] == home, f"crew {name} began in {home} and ends the day in {day[-1]['destination']}")
        on_duty, most = day[-1]["arrival_min"] - day[0]["departure_min"] + c["sign_on_and_off"], c["longest_day_with_rest" if rested else "longest_day"]
        need(on_duty <= most, f"the day of crew {name} lasts {on_duty} minutes, allowed are {most}" + ("" if rested else " without a long rest at home"))
        longest, split = max(longest, on_duty), split + rested
    return len(work), {"crews": len(work), "trains": len(runs), "rides without work": len(answer) - len(runs), "days with a long rest": split, "longest day in minutes": longest}


def signal_rules(test):
    """one traffic light -> steps, phases, lane groups with their cars for each step, clearances and shortest greens in steps (from phase 0: the start)"""
    c, step = test.numbers, test.numbers["step_seconds"]
    T = c["last_second"] // step
    whole = lambda s: -(-s // step)                                     # seconds -> steps, rounded up
    clear, short = {}, {}
    for r in test.table("change.csv"):
        clear[r["from_phase"], r["to_phase"]], short[r["from_phase"], r["to_phase"]] = whole(r["clearance_seconds"]), whole(r["shortest_green_seconds"])
    groups = []
    for r in test.table("lane_group.csv"):
        cars = math.floor(Fraction(r["cars_an_hour"] * c["minutes_of_arrivals"], 60) + Fraction(1, 2))
        come = [0] * T
        for j in range(cars):                                           # evenly spaced over the minutes of arrivals
            come[math.floor(Fraction(2 * j + 1, 2) * c["minutes_of_arrivals"] * 60 / cars / step)] += 1
        groups.append(dict(name=r["group_id"], lanes=r["lanes"], cars=cars, come=come, green_in={int(x) for x in r["phases"].split()}))
    return T, sorted({b for _, b in clear}), groups, clear, short


def signal(test, answer):
    """a traffic light walks through phases and time; cars wait at the stop line"""
    step, last = test.numbers["step_seconds"], test.numbers["last_second"]
    T, phases, groups, clear, short = signal_rules(test)
    lit, before = [[False] * T for _ in groups], None
    need(answer, "the plan is empty")
    for r in answer:
        p, a, b = r["phase"], r["green_from"], r["green_until"]
        need(p in phases, f"there is no phase {p}")
        need(a % step == 0 and b % step == 0 and 0 <= a < b <= last, f"green from {a} to {b}: use multiples of {step} between 0 and {last}")
        a, b, was = a // step, b // step, before[0] if before else 0
        if before is None:
            need(a == 0, "the first green starts at second 0")
        else:
            need(p != was, f"phase {p} follows itself at second {a * step}")
            need(a - before[1] == clear[was, p], f"from phase {was} to phase {p} it takes {clear[was, p] * step} seconds, the plan has {(a - before[1]) * step} before second {a * step}")
        need(b == T or b - a >= short[was, p], f"phase {p} at second {a * step} needs {short[was, p] * step} seconds of green")
        for g, on in zip(groups, lit):
            if p in g["green_in"]:
                for t in range(before[1] if was in g["green_in"] else a, b):        # green in both phases: it stays green in between
                    on[t] = True
        before = p, b
    need(before[1] == T, f"the last green lasts until second {last}")
    waited, longest = 0, 0
    for g, on in zip(groups, lit):
        queue = 0
        for t in range(T):
            queue += g["come"][t]
            if on[t]:
                queue -= min(queue, g["lanes"])
            waited += queue
            longest = max(longest, queue)
        need(queue == 0, f"{queue} cars of lane group {g['name']} are still there at second {last}")
    cars = sum(g["cars"] for g in groups)
    return waited * step, {"cars": cars, "seconds per car": round(waited * step / cars, 1), "greens": len(answer), "longest queue": longest}


KINDS = {f.__name__: f for f in (platform_queue, merge, yard, small_vehicles, hold, driver_match, gates, signal, blocks, fleet, driver_days, crew_days, crowded_line, line_trains)}


def grade(test, path):
    """an answer file -> dict(legal, value, parts) or dict(legal=False, reason)"""
    try:
        value, parts = KINDS[test.about["judge"]](test, test.answer(path))
        return dict(test=test.name, legal=True, value=plain(value), parts=parts, exact=str(Fraction(value)))
    except Broken as e:
        return dict(test=test.name, legal=False, value=None, reason=str(e))
