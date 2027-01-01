"""Simple search for every kind of plan, as an example of a new heuristic. Python only, about 20 lines for each kind.

    python grade.py solver solvers/heuristic.py --seconds 20                      all tests
    python grade.py solver solvers/heuristic.py metro-13-vehicle-station

It is called as   python heuristic.py TEST_FOLDER ANSWER.csv SECONDS   like every program. To try your own idea, copy this file and change 1 function.
"""
import csv
import json
import math
import random
import sys
import time
from collections import defaultdict
from itertools import permutations
from pathlib import Path

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
c = {k: v["value"] for k, v in test["numbers"].items()}
end = time.time() + .9 * seconds
dice = random.Random(1)


def table(file):
    return list(csv.DictReader(open(folder / file, newline="", encoding="utf-8")))


def search(state, value, change, warm):
    """simulated annealing: change(state) -> another state; a worse one is taken now and then, less and less often"""
    now = best = value(state)
    keep, start = state, time.time()
    while time.time() < end:
        heat = warm * (1 - (time.time() - start) / (end - start)) ** 2 + 1e-9
        for _ in range(50):
            new = change(state)
            if new is None:
                continue
            v = value(new)
            if v <= now or dice.random() < math.exp((now - v) / heat):
                state, now = new, v
                if now < best:
                    keep, best = state, now
    return keep


def merge():
    """order of the two branches; every train goes as early as it can"""
    T = table("train.csv")
    names = sorted({r["branch"] for r in T})
    line = {b: [(int(r["ready_minute"]), float(r["riders_on_board"]), int(r["planned_minute"]), r["trip_id"]) for r in T if r["branch"] == b] for b in names}

    def times(order):
        at, last = dict.fromkeys(names, 0), -99
        for b in order:
            ready, riders, planned, trip = line[b][at[b]]
            at[b] += 1
            last = max(ready, last + c["minutes_between_trains"])
            yield trip, last, riders * (last - planned)

    def change(order):
        i = dice.randrange(len(order) - 1)
        j = min(len(order) - 1, i + dice.randint(1, 3))
        if order[i] == order[j]:
            return None
        new = list(order)
        new[i], new[j] = new[j], new[i]
        return new
    first = [r["branch"] for r in sorted(T, key=lambda r: int(r["ready_minute"]))]
    return [(k, t) for k, t, _ in times(search(first, lambda o: sum(x[2] for x in times(o)), change, 200))]


def yard():
    """who leaves as which departure; tracks are then filled one after the other, first in, last out"""
    A, D, K, plan = table("arrival.csv"), table("departure.csv"), table("track.csv"), []
    global end
    places, stop = sorted({a["yard"] for a in A}), end
    begin = time.time()
    for n, place in enumerate(places, 1):
        end = begin + (stop - begin) * n / len(places)
        a = sorted((int(r["minute"]), int(r["cars"]), r["arrival_id"]) for r in A if r["yard"] == place)
        d = [(int(r["minute"]) + 1440, int(r["cars"]), r["departure_id"]) for r in D if r["yard"] == place]
        tracks = sorted(((int(r["cars"]), r["track"]) for r in K if r["yard"] == place), reverse=True)

        def fill(leaves):
            stands, room, top, out = [], [], [], 0
            for (minute, cars, k), j in zip(a, leaves):
                go = d[j][0]
                fits = [x for x in range(len(room)) if room[x] >= cars and top[x] >= go] if go - minute >= c["shortest_stay_minutes"] else []
                if fits:
                    x = min(fits, key=lambda x: top[x])
                elif go - minute >= c["shortest_stay_minutes"] and len(room) < len(tracks) and tracks[len(room)][0] >= cars:
                    x = len(room)
                    room.append(tracks[x][0])
                    top.append(go)
                else:
                    out += 1
                    stands.append((k, "", d[j][2]))
                    continue
                room[x] -= cars
                top[x] = go
                stands.append((k, tracks[x][1], d[j][2]))
            return len(room) + c["value_of_a_train_without_a_track"] * out, stands

        def change(leaves):
            i, j = dice.sample(range(len(a)), 2)
            if a[i][1] != a[j][1]:
                return None
            new = list(leaves)
            new[i], new[j] = new[j], new[i]
            return new
        free, first = sorted(range(len(d)), key=lambda j: -d[j][0]), []
        for _, cars, _ in a:                                             # who comes first leaves last
            j = next(j for j in free if d[j][1] == cars)
            free.remove(j)
            first.append(j)
        plan += fill(search(first, lambda s: fill(s)[0], change, 1))[1]
    return plan


def small_vehicles():
    """groups of riders; the best order inside a group is found by trying all"""
    way, plan = defaultdict(dict), []
    global end
    for r in table("minutes.csv"):
        way[r["train"]][int(r["from_rider"]), int(r["to_rider"])] = int(r["minutes"])
    begin, stop = time.time(), end
    for n, (train, m) in enumerate(way.items(), 1):
        end, known = begin + (stop - begin) * n / len(way), {(): (0, ())}

        def tour(group):
            if group not in known:
                best = (10 ** 6, ())
                if len(group) <= c["places"]:
                    for p in permutations(group):
                        ride = sum(c["stop_min"] + m[x, y] for x, y in zip(p, (*p[1:], 0)))
                        if ride <= c["longest_ride_min"]:
                            best = min(best, (m[0, p[0]] + ride + c["tour_min"], p))
                known[group] = best
            return known[group]

        def change(groups):
            i, j = dice.randrange(len(groups)), dice.randrange(len(groups) + 1)
            if i == j:
                return None
            new = list(groups) + [()]
            x = dice.choice(new[i])
            back = (dice.choice(new[j]),) if new[j] and dice.random() < .5 else ()
            new[i] = tuple(sorted({*new[i], *back} - {x}))
            new[j] = tuple(sorted({*new[j], x} - {*back}))
            return [g for g in new if g] if tour(new[i])[0] + tour(new[j])[0] < 10 ** 6 else None
        first = [(i,) for i in sorted({i for i, _ in m if i})]
        best = search(first, lambda groups: sum(tour(g)[0] for g in groups), change, 8)
        plan += [(train, k, p, i) for k, g in enumerate(best, 1) for p, i in enumerate(tour(g)[1], 1)]
    return plan


def hold():
    """change one hold after the other until nothing gets better"""
    T = [(r["trip_id"], int(r["ready_minute"]), float(r["riders_on_board"]), float(r["riders_a_minute_further_on"])) for r in table("train.csv")]
    h = [0] * len(T)

    def lost(k):
        gap = c["first_gap"] + h[0] if k == 0 else T[k][1] + h[k] - T[k - 1][1] - h[k - 1]
        return T[k][2] * h[k] + T[k][3] * gap ** 2 / 2 if gap >= c["minutes_between_trains"] else 10 ** 9 * (3 - gap)
    better = True
    while better and time.time() < end:
        better = False
        for k in range(len(T)):
            near = [k] + [k + 1] * (k + 1 < len(T))
            old, was = h[k], sum(map(lost, near))
            tries = []
            for v in range(c["longest_hold"] + 1):
                h[k] = v
                tries.append((sum(map(lost, near)), v))
            now, h[k] = min(tries)
            if now < was - 1e-9:
                better = True
            else:
                h[k] = old
    return [(r[0], v) for r, v in zip(T, h)]


def driver_match():
    """at every place the driver who has rested longest goes first"""
    line, plan = defaultdict(list), []
    for r in table("run.csv"):
        line[r["destination"]].append((int(r["arrival_min"]) + c["shortest_break"], 0, r["trip_id"]))
        line[r["origin"]].append((int(r["departure_min"]), 1, r["trip_id"]))
    for events in line.values():
        rested = []
        for _, leaves, trip in sorted(events):
            if not leaves:
                rested.append(trip)
            elif rested:
                plan.append((rested.pop(0), trip))
    return plan


def driver_days():
    """along the clock: a run goes to a rested driver at its station who can still end the day in time; who began first goes first. Then again, with a little luck"""
    R, best = sorted(table("run.csv"), key=lambda r: (int(r["departure_min"]), int(r["arrival_min"]))), None
    while best is None or time.time() < end:
        luck, here, count, plan = 0 if best is None else dice.choice((5, 20, 60, 180)), defaultdict(list), 0, []
        for r in R:
            a, b = int(r["departure_min"]), int(r["arrival_min"])
            can = [x for x in here[r["origin"]] if x[1] <= a and b - x[0] <= c["longest_day"]]
            if can:
                x = min(can, key=lambda x: x[0] + luck * dice.random())
                here[r["origin"]].remove(x)
            else:
                count += 1
                x = a, 0, count
            here[r["destination"]].append((x[0], b + c["shortest_break"], x[2]))
            plan.append((r["trip_id"], x[2]))
        if best is None or count < best[0]:
            best = count, plan
    return best[1]


def crew_days():
    """the simple rule of tools/crews.py, again and again with a little luck: who began first goes first, but not always"""
    sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
    sys.path.append(str(Path(__file__).resolve().parents[1] / "judge"))
    import crews
    R, best = [dict(r, departure_min=int(r["departure_min"]), arrival_min=int(r["arrival_min"])) for r in table("run.csv")], None
    while best is None or time.time() < end:
        luck = 0 if best is None else dice.choice((5, 20, 60, 180))
        days = crews.plan(R, c, lambda: luck * dice.random())
        if best is None or len(days) < len(best):
            best = days
    return [(R[k]["trip_id"], n) for n, d in enumerate(best, 1) for k in d]


def crowded_line():
    """begin with the simple timetable; move 1 train or a few in a row by some minutes, take a run out, put a run in"""
    ends = {int(r["direction"]): r for r in table("end.csv")}
    N, last, known = {d: ends[3 - d] for d in ends}, c["last_minute"], {}
    come = {d: [0] * (last + 1) for d in ends}
    for r in table("riders.csv"):
        come[int(r["direction"])][int(r["minute"])] += int(r["riders"])
    first = {d: next(t for t, n in enumerate(q) if n) for d, q in come.items()}
    late = {d: max(t for t, n in enumerate(q) if n) for d, q in come.items()}
    total = {d: [0] * (last + 2) for d in ends}                         # riders who came until t, and the sum of these numbers
    area = {d: [0] * (last + 2) for d in ends}
    for d, q in come.items():
        for t, n in enumerate(q):
            total[d][t] = total[d][t - 1] + n if t else n
            area[d][t + 1] = area[d][t] + total[d][t]

    def waits(d, go):
        """minutes that riders of a direction wait, or None if the gaps are not legal"""
        if (d, go) in known:
            return known[d, go]
        ok = go and all(c["min_gap"] <= b - a <= c["max_gap"] or b - a >= c["min_gap"] and b <= first[d] for a, b in zip(go, go[1:])) and go[-1] >= late[d] and go[0] <= first[d] + c["max_gap"] - 1
        gone = lost = 0
        for a, b in zip(go, (*go[1:], last + 1)) if ok else ():         # after the train of minute a, `gone` riders have left
            gone = min(total[d][a], gone + c["places"])
            lost += area[d][b] - area[d][a] - gone * (b - a)
        known[d, go] = v = area[d][go[0]] + lost if ok and gone == total[d][last] else None
        return v

    def value(state):
        w = [waits(d, state[d - 1]) for d in (1, 2)]
        if None in w:
            return math.inf
        for d in (1, 2):                                                # where no train stands, none can leave
            moves = sorted([(t, 1) for t in state[d - 1]] + [(t + int(N[d]["minutes_to_other_end"]), 0) for t in state[2 - d]])
            stand = int(ends[d]["trains_standing_here_in_the_morning"])
            for _, leaves in moves:
                stand += -1 if leaves else 1
                if stand < 0:
                    return math.inf
        return sum(w) + c["cost_of_a_run"] * (len(state[0]) + len(state[1]))

    def change(state):
        d, how = dice.randrange(2), dice.random()
        go = list(state[d])
        i = dice.randrange(len(go))
        if how < .1:
            go.pop(i)
        elif how < .2:
            go.append(dice.randrange(last + 1))
        else:
            step = dice.choice((-5, -3, -2, -1, 1, 2, 3, 5))
            for j in range(i, min(len(go), i + dice.choice((1, 1, 2, 4, 8)))):
                go[j] = min(last, max(0, go[j] + step))
        go = tuple(sorted(set(go)))
        return (go, state[1]) if d == 0 else (state[0], go)
    S = [(int(r["direction"]), int(r["minute"])) for r in table("simple.csv")]
    state = tuple(tuple(sorted(t for d, t in S if d == k)) for k in (1, 2))
    best = search(state, value, change, 3000)
    return [(d, t) for d in (1, 2) for t in best[d - 1]]


def line_trains():
    """trains enter the plan one after the other, each as early as the others allow; the search changes the order"""
    B, T, W = table("block.csv"), table("train.csv"), c["most_wait"]
    can = {r["place"]: r["trains_can_wait"] == "1" for r in table("place.csv")}
    run = {(r["block"], r["speed"]): int(r["minutes"]) for r in table("minutes.csv")}
    ways = []                                                           # for each train its sections: [(block, tracks, minutes after the start of the section, minutes that it takes the block)]
    for t in T:
        way, out = [], t["direction"] == "out"
        for n, b in enumerate(B if out else B[::-1]):
            if n == 0 or can[b["from_place"] if out else b["to_place"]]:
                way.append([])
                now = 0
            way[-1].append((int(b["block"]), int(b["tracks"]), now, run[b["block"], t["speed"]] + c["minutes_behind"]))
            now += run[b["block"], t["speed"]]
        ways.append(way)

    def plan(order):
        there, lost, starts = defaultdict(int), 0, [None] * len(T)
        for i in order:
            now, mine = int(T[i]["ready_minute"]), []
            for part in ways[i]:
                while not all(there[b, now + a + m] < tracks for b, tracks, a, long in part for m in range(long)):
                    now, lost = now + 1, lost + 1
                mine.append(now)
                for b, _, a, long in part:
                    for m in range(long):
                        there[b, now + a + m] += 1
                now += part[-1][2] + part[-1][3] - c["minutes_behind"]
            free = sum(p[-1][2] + p[-1][3] - c["minutes_behind"] for p in ways[i])
            if now - int(T[i]["ready_minute"]) - free > W:
                return math.inf, (i, now - int(T[i]["ready_minute"]) - free - W)   # this train would wait so many minutes too long
            starts[i] = mine
        return lost, starts

    def change(order):
        order, i = list(order), dice.randrange(len(order))
        x = order.pop(i)
        order.insert(max(0, i + dice.choice((-6, -4, -3, -2, -1, 1, 2, 3, 4, 6))), x)
        return tuple(order)
    place = [int(t["ready_minute"]) for t in T]                         # first come, first served
    while (order := sorted(range(len(T)), key=lambda i: place[i])) and plan(order)[0] == math.inf:
        late, by = plan(order)[1]
        place[late] -= by                                               # a train that would wait too long is served as if it had come earlier by the minutes too many
    starts = plan(search(tuple(order), lambda o: plan(o)[0], change, 10) if seconds > 0 else order)[1]
    return [(t["train"], b, at + a) for t, way, mine in zip(T, ways, starts) for part, at in zip(way, mine) for b, _, a, _ in part]


def gates():
    """move flights near the busiest minutes; gates are then given out first come, first served"""
    S, most = table("stay.csv"), c["most_shift"]
    T = [(int(r["arrival_minute"]) if r["arrival_minute"] else None, int(r["departure_minute"]) if r["departure_minute"] else None) for r in S]

    def times(i, p, q):
        a, d = T[i]
        return (a + p if a is not None else d + q - c["minutes_at_gate_before_departure"]), (d + q if d is not None else a + p + c["minutes_at_gate_after_landing"])

    def value(shift):
        events = []
        for i, (p, q) in enumerate(shift):
            s, e = times(i, p, q)
            events += (s, 1), (e + c["minutes_between_planes"], 0)
        events.sort()
        now = top = busy = 0
        for _, k in events:
            now += 1 if k else -1
            if now > top:
                top, busy = now, 0
            busy += k and now == top
        return c["cost_of_a_gate"] * top + 20 * busy + sum(abs(p) + abs(q) for p, q in shift)

    def change(shift):
        i, side = dice.randrange(len(T)), dice.randrange(2)
        a, d = T[i]
        if T[i][side] is None:
            return None
        pair = list(shift[i])
        pair[side] = dice.choice((0, dice.randint(-most, most)))
        if a is not None and d is not None and d + pair[1] - a - pair[0] < min(d - a, c["shortest_turn"]):
            return None
        return [*shift[:i], tuple(pair), *shift[i + 1:]]
    best, free, plan, count = search([(0, 0)] * len(T), value, change, 15), [], [], 0
    for (s, e), i in sorted((times(i, *best[i]), i) for i in range(len(T))):
        free.sort()
        if free and free[0][0] <= s:
            gate = free.pop(0)[1]
        else:
            count += 1
            gate = count
        free.append((e + c["minutes_between_planes"], gate))
        plan.append((S[i]["stay"], gate, *best[i]))
    return plan


def signal():
    """greens in a row; one of them gets longer or shorter, comes in, goes out or changes its phase"""
    step = c["step_seconds"]
    T, clear, short, G = c["last_second"] // step, {}, {}, []
    for r in table("change.csv"):
        k = int(r["from_phase"]), int(r["to_phase"])
        clear[k], short[k] = (math.ceil(int(r[x]) / step) for x in ("clearance_seconds", "shortest_green_seconds"))
    phases = sorted({b for _, b in clear})
    for r in table("lane_group.csv"):
        n, come = int(int(r["cars_an_hour"]) * c["minutes_of_arrivals"] / 60 + .5), [0] * T
        for j in range(n):
            come[(2 * j + 1) * c["minutes_of_arrivals"] * 30 // (n * step)] += 1
        G.append((int(r["lanes"]), come, {int(x) for x in r["phases"].split()}))

    def rows(way):
        """(phase, steps above the shortest green) ... -> (phase, first step, last step), cut or drawn out to the end"""
        out, was, t = [], 0, 0
        for p, more in way:
            a = t + clear[was, p]
            if a >= T:
                break
            t = min(T, a + short[was, p] + more)
            out.append([p, a, t])
            was = p
        out[-1][2] = T
        return out

    def value(way):
        total, R = 0, rows(way)
        for lanes, come, green in G:
            queue = t = 0
            for k, (p, a, b) in enumerate(R):
                if p in green:
                    a = R[k - 1][2] if k and R[k - 1][0] in green else a
                    for u in range(t, a):
                        queue += come[u]
                        total += queue
                    for u in range(a, b):
                        queue = max(0, queue + come[u] - lanes)
                        total += queue
                    t = b
            for u in range(t, T):
                queue += come[u]
                total += queue
            total += 1000 * queue                                       # cars that are still there at the end
        return step * total

    def change(way):
        way, k, what = list(way), dice.randrange(len(way)), dice.random()
        if what < .6:
            way[k] = way[k][0], max(0, way[k][1] + dice.choice((-4, -2, -1, 1, 2, 4)))
        elif what < .75:
            way.insert(k, (dice.choice(phases), dice.randint(0, 5)))
        elif what < .9 and len(way) > 2:
            way.pop(k)
        else:
            way[k] = dice.choice(phases), way[k][1]
        return None if any(a[0] == b[0] for a, b in zip(way, way[1:])) else way

    first, was = [], 0                                                  # start from the example answer
    for r in table("simple.csv"):
        p, length = int(r["phase"]), (int(r["green_until"]) - int(r["green_from"])) // step
        first.append((p, max(0, length - short[was, p])))
        was = p
    return [(p, a * step, b * step) for p, a, b in rows(search(first, value, change, 40 * step))]


def fleet():
    """in the order of time every trip takes the vehicle that has least to wait; a new one only if none can be there"""
    T, way = table("trip.csv"), {(r["from_place"], r["to_place"]): int(r["minutes"]) for r in table("empty.csv")}
    near, free, plan, count = defaultdict(list), defaultdict(list), [], 0
    for (p, q), m in way.items():
        near[q].append((m, p))
    for r in sorted(T, key=lambda r: (int(r["start_minute"]), int(r["end_minute"]))):
        a, best = int(r["start_minute"]), None
        for m, p in [(0, r["from_place"]), *near[r["from_place"]]]:
            for x in free[p]:
                spare = a - x[0] - c["shortest_rest"] - m
                if spare >= 0 and (best is None or spare + 3 * m < best[0]):
                    best = spare + 3 * m, p, x
        if best:
            free[best[1]].remove(best[2])
            v = best[2][1]
        else:
            count += 1
            v = count
        free[r["to_place"]].append((int(r["end_minute"]), v))
        plan.append((r["trip_id"], v))
    return plan


def blocks():
    """a set of blocks is open; every group takes its cheapest way through them; blocks that stay too empty are closed again"""
    Y, G = {r["yard_id"]: r for r in table("yard.csv")}, table("group.csv")
    miles = {(r["from_yard"], r["to_yard"]): float(r["miles"]) for r in table("miles.csv")}
    least = {e: c["least_cars_short"] if m < c["short_miles"] else c["least_cars_long"] if m > c["long_miles"] else c["least_cars_medium"] for e, m in miles.items()}
    ways = []
    for g in G:
        o, d, q = g["origin"], g["destination"], int(g["cars"])
        most, found, todo = c["longest_detour"] * miles[o, d] + 1e-9, [], [((o,), 0.0, 0.0)]
        while todo:
            way, far, cost = todo.pop()
            for y in Y:
                if y in way or (way[-1], y) not in miles:
                    continue
                f = far + miles[way[-1], y]
                if y == d and f <= most:
                    found.append((q * (f - miles[o, d]) * c["dollars_a_car_mile"] + cost, tuple(zip(way, (*way[1:], y)))))
                elif y != d and len(way) < min(3, c.get("most_blocks", 3)) and f + miles.get((y, d), 1e9) <= most:
                    todo.append(((*way, y), f, cost + q * float(Y[y]["dollars_a_car"])))
        ways.append((q, q * miles[o, d] * c["dollars_a_car_mile_left_behind"], sorted(found)))

    def carry(blocks):
        blocks = set(blocks)
        while True:
            load, sorts, plan, total = defaultdict(int), defaultdict(int), [], 0
            for q, behind, found in ways:
                pick = next((w for cost, w in found if cost < behind and all(e in blocks for e in w) and all(sorts[a] + q <= int(Y[a]["cars"]) for a, _ in w[1:])), None)
                cost = next(x for x, w in found if w is pick) if pick else behind
                for e in pick or ():
                    load[e] += q
                for a, _ in (pick or ())[1:]:
                    sorts[a] += q
                plan.append(pick)
                total += cost
            poor = [e for e in load if load[e] < least[e]]
            out = defaultdict(list)
            for e in load:
                out[e[0]].append(e)
            poor += [min(es, key=load.get) for y, es in out.items() if len(es) > int(Y[y]["tracks"])]
            if not poor:
                return total + c["dollars_a_block"] * len(load), plan
            blocks = set(load) - {min(poor, key=lambda e: load[e] / least[e])}

    links = sorted({e for _, _, found in ways for _, w in found for e in w})

    def change(blocks):
        new = set(blocks)
        for _ in range(dice.choice((1, 1, 2))):
            if dice.random() < .7:                                      # open a whole way of one group
                new |= set(dice.choice(dice.choice([f for _, _, f in ways if f])[:12])[1])
            else:
                new ^= {dice.choice(links)}
        return new
    full = defaultdict(int)
    for (q, _, _), g in zip(ways, G):
        full[g["origin"], g["destination"]] += q
    state = {e for e, q in full.items() if q >= least[e]}
    now, plan = carry(state)
    while time.time() < end:
        new = change(state)
        v, p = carry(new)
        if v <= now:
            now, plan, state = v, p, {e for w in p if w for e in w}
    return [(g["group_id"], n, a, b) for g, w in zip(G, plan) if w for n, (a, b) in enumerate(w, 1)]


KINDS = dict(fleet=fleet, blocks=blocks, merge=merge, yard=yard, small_vehicles=small_vehicles, hold=hold, driver_match=driver_match, driver_days=driver_days, crew_days=crew_days, crowded_line=crowded_line, line_trains=line_trains, gates=gates, signal=signal)
if test["judge"] in KINDS:
    rows = KINDS[test["judge"]]()
else:                                                                   # a question that asks for numbers: hand in the example answer
    rows = [tuple(r.values()) for r in table("simple.csv")]
with open(answer, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([x["name"] for x in test["answer"]["columns"]])
    w.writerows(rows)
