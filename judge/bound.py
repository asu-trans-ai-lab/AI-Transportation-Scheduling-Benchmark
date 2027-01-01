"""Checks a lower bound without trusting anybody: exact arithmetic, Python only. It takes five forms of evidence.

    prices of the rows      a CSV file `row,price`: one price for each row of the model file, from any linear program solver
    prices of the minutes   a CSV file `minute,price`: what a minute of the track or of a gate costs, from a rule, a neural network, a person
    prices of the runs      a CSV file `run,price`: what it is worth to have a run covered; the judge itself looks for the dearest day of a driver
    a proof by cases        a JSON file with cuts, a tree of cases and the prices of every last case
    a walk                  a JSON file {"walk": "phase-time network"}: the judge itself walks through all light plans that could be better

Prices can be weak, but they cannot be wrong: whatever they are, the number that comes out is a true lower bound.

PRICES OF THE ROWS. For any prices y the smallest possible value of the model is at least

    sum over the rows of (price x right side) + sum over the columns of min(0, cost - prices of its rows) x its upper bound

because every column lies between 0 and its upper bound. A price with the wrong sign for its row (above 0 for "at most", below 0 for
"at least") proves nothing and counts as 0. If all columns are whole numbers and all costs are multiples of 1/q, the value is one too, and the
bound is rounded up to the next one. Otherwise it is rounded down to 6 decimals, so that it never claims more than it proves.
"""
import csv
import functools
import gzip
import json
import math
from collections import defaultdict
from fractions import Fraction

import kinds
from core import NUMBER, need, plain


exact = functools.lru_cache(maxsize=None)(Fraction)                     # the same few numbers stand in a model many thousand times


def read(path):
    """free MPS -> rows {name: (sense, right side)}, columns {name: [cost, upper, whole, {row: factor}]}"""
    rows, columns, goal, part, whole = {}, {}, None, None, False
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt", encoding="utf-8") as f:
        for line in f:
            w = line.split()
            if not w or line.startswith("*"):
                continue
            if not line[0].isspace():
                part = w[0]
            elif part == "ROWS":
                if w[0] == "N":
                    goal = goal or w[1]
                else:
                    rows[w[1]] = (w[0], Fraction(0))
            elif part == "COLUMNS":
                if len(w) == 3 and w[1] == "'MARKER'":
                    whole = w[2] == "'INTORG'"
                    continue
                c = columns.setdefault(w[0], [Fraction(0), None, whole, {}])
                for r, v in zip(w[1::2], w[2::2]):
                    if r == goal:
                        c[0] = exact(v)
                    else:
                        c[3][r] = exact(v)
            elif part == "RHS":
                for r, v in zip(w[1::2], w[2::2]):
                    rows[r] = (rows[r][0], exact(v))
            elif part == "BOUNDS":
                need(w[0] == "UP", f"this check knows upper bounds only, not {w[0]}")
                columns[w[2]][1] = exact(w[3])
            else:
                need(False, f"this check does not know the part {part}")
    return rows, columns


def size(path):
    """rows, columns, whole columns and entries of a model file, without keeping it in memory"""
    rows, columns, entries, whole, wholes, part, goal, last = 0, 0, 0, False, 0, None, None, None
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt", encoding="utf-8") as f:
        for line in f:
            w = line.split()
            if not w or line.startswith("*"):
                continue
            if not line[0].isspace():
                part = w[0]
            elif part == "ROWS":
                goal = goal or (w[1] if w[0] == "N" else None)
                rows += w[0] != "N"
            elif part == "COLUMNS":
                if len(w) == 3 and w[1] == "'MARKER'":
                    whole = w[2] == "'INTORG'"
                    continue
                if w[0] != last:
                    last, columns, wholes = w[0], columns + 1, wholes + whole
                entries += sum(r != goal for r in w[1::2])
    return dict(rows=rows, columns=columns, whole_columns=wholes, entries=entries)


def check(model, prices):
    rows, columns = read(model)
    y = {}
    with open(prices, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            name, text = (r.get("row") or "").strip(), (r.get("price") or "").strip()
            need(name in rows, f"the model has no row {name!r}")
            need(name not in y, f"row {name} has two prices")
            need(NUMBER.fullmatch(text), f"the price of row {name} is {text[:30]!r}, which is not a number")
            y[name] = Fraction(text)
    dropped = [r for r, v in y.items() if (rows[r][0] == "L" and v > 0) or (rows[r][0] == "G" and v < 0)]
    for r in dropped:
        y[r] = Fraction(0)
    low = sum((v * rows[r][1] for r, v in y.items()), Fraction(0))
    for name, (cost, upper, _, terms) in columns.items():
        left = cost - sum(v * y[r] for r, v in terms.items() if r in y)
        if left < 0:
            need(upper is not None, f"column {name} has no upper bound")
            low += left * upper
    if all(whole for _, _, whole, _ in columns.values()):
        q = math.lcm(*(c.denominator for c, *_ in columns.values()))
        proven = Fraction(math.ceil(low * q), q)
    else:
        proven = Fraction(math.floor(low * 10 ** 6), 10 ** 6)
    return dict(lower_bound=plain(proven), before_rounding=float(low), prices=len(y), prices_with_wrong_sign=len(dropped))


def next_multiple(low, costs):
    """whole columns: the value is a multiple of 1/q, so a bound goes up to the next one"""
    q = math.lcm(*(c.denominator for c in costs))
    return Fraction(math.ceil(low * q), q)


# ---------- a proof by cases ----------

def number(x, what):
    text = str(x)
    if "/" in text:
        a, b = text.split("/", 1)
        need(a.isdigit() and b.isdigit() and int(b) > 0, f"{what} is {text[:30]!r}, which is not a number")
        return Fraction(int(a), int(b))
    need(NUMBER.fullmatch(text), f"{what} is {text[:30]!r}, which is not a number")
    return Fraction(text)


def check_cases(model, proof):
    """The rows are divided into parts that share no column. Each part has cuts (a sum of rows, rounded down: true for whole columns) and a tree.
    A branch of the tree says that two rows share a column that is used, or do not: one of the two is always true."""
    rows, columns = read(model)
    need(isinstance(proof, dict) and isinstance(proof.get("parts"), list) and proof["parts"], "the proof has no parts")
    home = {}
    for n, part in enumerate(proof["parts"]):
        for r in part["rows"]:
            need(r in rows and r not in home, f"row {r!r} is unknown or in two parts")
            home[r] = n
    of = defaultdict(list)
    for name, (cost, upper, whole, terms) in columns.items():
        need(whole and upper is not None, f"column {name}: a proof by cases needs whole columns with an upper bound")
        where = {home[r] for r in terms if r in home}
        need(len(where) == 1, f"column {name} belongs to {len(where)} parts")
        of[where.pop()].append(name)
    total, leaves = Fraction(0), 0
    for n, part in enumerate(proof["parts"]):
        cuts = []
        for i, weights in enumerate(part.get("cuts", [])):
            w = {r: number(v, f"a weight of cut {i}") for r, v in weights.items()}
            for r, v in w.items():
                need(home.get(r) == n and v >= 0 and rows[r][0] in "EL", f"cut {i} uses row {r!r}, which it may not")
            factor = {}
            for k in of[n]:
                f = math.floor(sum((v * columns[k][3].get(r, 0) for r, v in w.items()), Fraction(0)))
                if f:
                    factor[k] = f
            cuts.append((math.floor(sum((v * rows[r][1] for r, v in w.items()), Fraction(0))), factor))

        def lowest(tree, cases):
            nonlocal leaves
            if "together" in tree:
                a, b = tree["together"]
                need(home.get(a) == n and home.get(b) == n and a != b, "a case names a row of another part")
                both = [k for k in of[n] if a in columns[k][3] and b in columns[k][3]]
                return min(lowest(tree["no"], [*cases, ("L", 0, both)]), lowest(tree["yes"], [*cases, ("G", 1, both)]))
            leaves += 1
            low, left = Fraction(0), {k: columns[k][0] for k in of[n]}

            def use(price, sense, right, factor):
                nonlocal low
                if (sense == "L" and price > 0) or (sense == "G" and price < 0):
                    return                                              # a price with the wrong sign proves nothing
                low += price * right
                for k, f in factor.items():
                    left[k] -= price * f
            priced = {r: number(v, f"the price of row {r}") for r, v in tree.get("rows", {}).items()}
            for r in priced:
                need(home.get(r) == n, f"row {r!r} is not in this part")
            by_row = defaultdict(dict)
            for k in of[n]:
                for r, f in columns[k][3].items():
                    if r in priced:
                        by_row[r][k] = f
            for r, v in priced.items():
                use(v, *rows[r], by_row[r])
            for i, v in tree.get("cuts", {}).items():
                need(i.isdigit() and int(i) < len(cuts), f"there is no cut {i}")
                use(number(v, f"the price of cut {i}"), "L", *cuts[int(i)])
            need(len(tree.get("cases", [])) <= len(cases), "more prices than cases")
            for v, (sense, right, both) in zip(tree.get("cases", []), cases):
                use(number(v, "the price of a case"), sense, right, dict.fromkeys(both, 1))
            return low + sum(min(Fraction(0), v) * columns[k][1] for k, v in left.items())

        total += next_multiple(lowest(part["tree"], []), [columns[k][0] for k in of[n]])
    return dict(lower_bound=plain(total), evidence="cases", parts=len(proof["parts"]), cuts=sum(len(p.get("cuts", [])) for p in proof["parts"]), cases=leaves)


# ---------- prices of the minutes ----------

def minute_prices(path):
    price = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            m, v = (r.get("minute") or "").strip(), (r.get("price") or "").strip()
            need(m.isdigit() and len(m) < 6 and int(m) not in price, f"line {n}: the minute is {m[:20]!r}; every whole minute once")
            need(NUMBER.fullmatch(v), f"line {n}: the price is {v[:30]!r}, which is not a number")
            price[int(m)] = max(Fraction(0), Fraction(v))               # a price below 0 proves nothing
    need(price, "there are no prices")
    return price


def merge_minutes(test, price):
    """Tunnel: a passage in minute t pays the prices of t - gap + 1 ... t. Every branch takes its cheapest passage of all trains, in its order. All times of
    the tables are whole, so whole minutes are enough."""
    gap, trains = test.numbers["minutes_between_trains"], test.table("train.csv")
    last = max(max(price), max(r["ready_minute"] for r in trains)) + gap * (len(trains) + 1)
    total = Fraction(0)
    pay = {t: sum((price.get(u, 0) for u in range(t - gap + 1, t + 1)), Fraction(0)) for t in range(min(price) - gap, max(price) + gap + 1)}
    for branch in sorted({r["branch"] for r in trains}):
        before, start = None, None                                      # before[t - start]: cheapest passage of the trains so far, the last one by minute t
        for r in (r for r in trains if r["branch"] == branch):
            first = r["ready_minute"] if before is None else max(r["ready_minute"], start + gap)
            now, best = [], None
            for t in range(first, last + 1):
                v = r["riders_on_board"] * (t - r["planned_minute"]) + pay.get(t, 0) + (before[min(t - gap - start, len(before) - 1)] if before else 0)
                best = v if best is None or v < best else best
                now.append(best)
            before, start = now, first
        total += before[-1]
    return total - sum(price.values()), [r["riders_on_board"] for r in trains]


def gates_minutes(test, price):
    """Gates: a plane pays the prices of the minutes in which it holds a gate, with the minutes between two planes. Every plane takes its cheapest shifts."""
    c, total = test.numbers, Fraction(0)
    least, most, sums = min(price), max(price), [Fraction(0)]
    for t in range(least, most + 1):
        sums.append(sums[-1] + price.get(t, 0))
    paid = lambda a, b: sums[min(max(b - least, 0), len(sums) - 1)] - sums[min(max(a - least, 0), len(sums) - 1)]          # minutes a ... b - 1
    stays, move = test.table("stay.csv"), range(-c["most_shift"], c["most_shift"] + 1)
    for r in stays:
        a, d = r["arrival_minute"], r["departure_minute"]
        best = None
        for p in (move if a is not None else (0,)):
            for q in (move if d is not None else (0,)):
                start = a + p if a is not None else d + q - c["minutes_at_gate_before_departure"]
                end = d + q if d is not None else a + p + c["minutes_at_gate_after_landing"]
                if a is None or d is None or end - start >= min(d - a, c["shortest_turn"]):
                    v = abs(p) + abs(q) + paid(start, end + c["minutes_between_planes"])
                    best = v if best is None or v < best else best
        total += best
    return total + min(Fraction(0), c["cost_of_a_gate"] - sum(price.values())) * len(stays), [Fraction(1)]


# ---------- prices of the runs ----------

def dearest_day(test, price):
    """Every run belongs to exactly one day of one driver. So the prices of all runs are at most (number of drivers) x (price of the dearest day), and
    (sum of the prices) / (price of the dearest day) is a lower bound on the drivers. The dearest day is found by a walk along the clock, once for every
    minute in which a day can begin: at each station it keeps the highest price that a rested driver has collected so far."""
    c, runs = test.numbers, sorted(test.table("run.csv"), key=lambda r: (r["departure_min"], r["arrival_min"]))
    q = math.lcm(*(v.denominator for v in price.values()))                                             # whole numbers from here on: exact and quick
    p = {k: int(v * q) for k, v in price.items()}
    dearest = 0
    for start in sorted({r["departure_min"] for r in runs}):
        events = []
        for r in runs:
            if r["departure_min"] >= start and r["arrival_min"] <= start + c["longest_day"]:
                events += (r["departure_min"], 1, r), (r["arrival_min"] + c["shortest_break"], 0, r)    # who is rested at a minute may leave in it
        rested, got = {}, {}
        for _, leaves, r in sorted(events, key=lambda e: e[:2]):
            k = r["trip_id"]
            if leaves:
                got[k] = p.get(k, 0) + max(0, rested.get(r["origin"], 0))
                dearest = max(dearest, got[k])
            else:
                rested[r["destination"]] = max(got[k], rested.get(r["destination"], 0))
    return Fraction(sum(p.values()), dearest) if dearest else Fraction(0)


def dearest_crew_day(test, price):
    """The same for crews of trains. Every train belongs to at least one day of a crew, so with prices that are not below 0 the bound holds as above. A day begins and
    ends at the same station. It is walked once for every train that it can begin with, and twice side by side: without and with a long rest at home so far."""
    c, runs = test.numbers, test.table("run.csv")
    q = math.lcm(*(v.denominator for v in price.values()))
    p = {k: int(v * q) for k, v in price.items()}
    clock = []
    for n, r in enumerate(runs):
        clock += (r["arrival_min"] + c["shortest_break"], 0, n), (r["arrival_min"] + c["long_rest"], 1, n), (r["departure_min"], 2, n)
    clock.sort()
    dearest = 0
    for at, (start, what, first) in enumerate(clock):
        if what < 2:
            continue
        home, plain_end, rest_end = runs[first]["origin"], start + c["longest_day"] - c["sign_on_and_off"], start + c["longest_day_with_rest"] - c["sign_on_and_off"]
        ready, ready_after_rest, got, got_after_rest = {}, {}, {}, {}
        for minute, what, n in clock[at:]:
            if minute > rest_end + max(c["shortest_break"], c["long_rest"]):
                break
            r = runs[n]
            if what == 2:
                v = p.get(r["trip_id"], 0)
                if n == first and r["arrival_min"] <= plain_end:
                    got[n] = v
                elif r["origin"] in ready and r["arrival_min"] <= plain_end:
                    got[n] = ready[r["origin"]] + v
                if r["origin"] in ready_after_rest and r["arrival_min"] <= rest_end:
                    got_after_rest[n] = ready_after_rest[r["origin"]] + v
                if r["destination"] == home:
                    dearest = max(dearest, got.get(n, 0), got_after_rest.get(n, 0))
            elif what == 0:
                for mine, waiting in ((got, ready), (got_after_rest, ready_after_rest)):
                    if n in mine:
                        waiting[r["destination"]] = max(mine[n], waiting.get(r["destination"], 0))
            elif r["destination"] == home and (n in got or n in got_after_rest):
                ready_after_rest[home] = max(got.get(n, 0), got_after_rest.get(n, 0), ready_after_rest.get(home, 0))
    return Fraction(sum(p.values()), dearest) if dearest else Fraction(0)


# ---------- a walk through the phase-time network ----------

def walk(test, most=3_000_000):
    """One traffic light: walks step by step through all plans at once and carries the queues along. Of two plans that stand at the same phase and step, one
    is dropped only if the other has no more waiting so far and no longer queue anywhere: whatever follows, it cannot become better. So the smallest value at
    the end is the best possible one, without any solver. The phase-time network is that of Li, Mirchandani and Zhou (2015)."""
    T, phases, groups, clear, short = kinds.signal_rules(test)
    lanes, come, made = [g["lanes"] for g in groups], [[g["come"][t] for g in groups] for t in range(T)], 0
    green = {(p, r): [p in g["green_in"] and r in g["green_in"] for g in groups] for p in phases for r in phases}
    at, best = defaultdict(dict), None                                  # (step, phase) -> {queues: waiting so far}

    def move(queues, waited, a, b, on):
        for t in range(a, min(b, T)):
            queues = tuple(q + n - min(q + n, k) if g else q + n for q, n, k, g in zip(queues, come[t], lanes, on))
            waited += sum(queues)
        return queues, waited

    def put(t, p, queues, waited):
        nonlocal best
        if t >= T:
            if not any(queues) and (best is None or waited < best):
                best = waited
        elif waited < at[t, p].get(queues, waited + 1):
            at[t, p][queues] = waited

    for p in phases:
        put(short[0, p], p, *move((0,) * len(groups), 0, 0, short[0, p], green[p, p]))
    for t in range(T):
        for p in phases:
            kept = []
            for waited, queues in sorted((w, q) for q, w in at.pop((t, p), {}).items()):
                if any(all(a <= b for a, b in zip(q, queues)) for _, q in kept):
                    continue
                kept.append((waited, queues))
                made += 1
                need(made <= most, f"more than {most:,} plans side by side: too many for this check")
                put(t + 1, p, *move(queues, waited, t, t + 1, green[p, p]))
                for r in phases:
                    if r != p:
                        a, b = t + clear[p, r], t + clear[p, r] + short[p, r]
                        put(b, r, *move(*move(queues, waited, t, a, green[p, r]), a, b, green[r, r]))
    need(best is not None, "no plan serves all cars")
    return dict(lower_bound=best * test.numbers["step_seconds"], evidence="walk", plans_side_by_side=made)


ONLY_SOME = "the model file of this test holds only some of the legal days, so its rows prove nothing about the others: hand in prices of the trains, header `run,price`"
RUNS = {"driver_days": dearest_day, "crew_days": dearest_crew_day}
MINUTES = {"merge": merge_minutes, "gates": gates_minutes}


def evidence(test, model, path):
    """any of the five forms -> dict with the lower bound"""
    path = str(path)
    if path.endswith((".json", ".json.gz")):
        with (gzip.open if path.endswith(".gz") else open)(path, "rt", encoding="utf-8") as f:
            try:
                proof = json.load(f)
                if isinstance(proof, dict) and set(proof) == {"walk"}:
                    need(test.about["judge"] == "signal", "only a traffic light can be walked through")
                    return walk(test)
                need(test.about["judge"] != "crew_days", ONLY_SOME)
                return check_cases(model, proof)
            except (KeyError, TypeError, AttributeError, ValueError, RecursionError) as e:
                need(False, f"the proof cannot be read: {type(e).__name__} {e}")
    with open(path, encoding="utf-8-sig") as f:
        head = f.readline().replace(" ", "").strip()
    if head == "minute,price":
        need(test.about["judge"] in MINUTES, "this test has no prices of minutes")
        price = minute_prices(path)
        low, costs = MINUTES[test.about["judge"]](test, price)
        return dict(lower_bound=plain(next_multiple(low, costs)), evidence="minutes", before_rounding=float(low), prices=len(price))
    if head == "run,price":
        need(test.about["judge"] in RUNS, "this test has no prices of runs")
        names, price = {r["trip_id"] for r in test.table("run.csv")}, {}
        with open(path, newline="", encoding="utf-8-sig") as f:
            for n, r in enumerate(csv.DictReader(f), 2):
                k, v = (r.get("run") or "").strip(), (r.get("price") or "").strip()
                need(k in names and k not in price, f"line {n}: the run is {k[:20]!r}; every run of the table once")
                need(NUMBER.fullmatch(v), f"line {n}: the price is {v[:30]!r}, which is not a number")
                price[k] = Fraction(v)
                need(price[k] >= 0 or test.about["judge"] != "crew_days", f"line {n}: a price below 0 proves nothing where several crews may be on a train")
        need(price, "there are no prices")
        low = RUNS[test.about["judge"]](test, price)
        return dict(lower_bound=plain(Fraction(max(0, math.ceil(low)))), evidence="runs", before_rounding=float(low), prices=len(price))
    need(head == "row,price", "the header must be `row,price`, `minute,price` or `run,price`")
    need(test.about["judge"] != "crew_days", ONLY_SOME)
    return dict(evidence="rows", **check(model, path))
