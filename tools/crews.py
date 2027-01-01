"""Any railway in one line: a timetable in GTFS form (zip file or folder) becomes a test, "how few train crews can run this day?"

    python grade.py crews my_feed.zip my-railway
    python grade.py crews my_feed.zip my-railway day=2027-01-13 kind=rail agency=Amtrak longest_run=300

    day             the day to plan; without it the middle one of all Wednesdays of the feed
    kind            rail (as given), metro, tram, bus
    agency          only the trains of this agency, if a feed has several
    longest_run     minutes; longer trains are left out, because one crew does not run them out and home again on one day
    near=1          terminal stops less than 200 m apart are one station (for buses and trams, whose stops differ by direction)
    longest_day, longest_day_with_rest, long_rest, shortest_break, sign_on_and_off          the rules, in minutes

The feed stays yours: this program only reads it. Python only. With highspy, `solvers/crew_days.py` finds the best plan and its lower bound.
"""
import bisect
import collections
import csv
import json
import math
import sys

import city
import core
import kinds
import s2

RULES = dict(shortest_break=10, sign_on_and_off=45, longest_day=720, long_rest=240, longest_day_with_rest=960)


def ways_home(runs, c):
    """home[k][h] = (earliest arrival at h after train k, the next train on the way or None)"""
    home, at = [{} for _ in runs], collections.defaultdict(lambda: ([], []))            # place -> minutes (negative, so they grow), ways from then on
    for k in sorted(range(len(runs)), key=lambda k: -runs[k]["departure_min"]):
        r = runs[k]
        minutes, ways = at[r["destination"]]
        n = bisect.bisect_right(minutes, -(r["arrival_min"] + c["shortest_break"]))
        home[k] = {h: (t, j) for h, (t, j) in (ways[n - 1] if n else {}).items()}
        home[k][r["destination"]] = (r["arrival_min"], None)
        minutes, ways = at[r["origin"]]
        best = dict(ways[-1]) if ways else {}
        for h, (t, _) in home[k].items():
            if h not in best or t < best[h][0]:
                best[h] = (t, k)
        minutes.append(-r["departure_min"])
        ways.append(best)
    return home


def ride(home, k, h):
    """the trains after train k on the way to h"""
    out = []
    while home[k][h][1] is not None:
        k = home[k][h][1]
        out.append(k)
    return out


def possible(runs, c):
    """train -> a legal day that holds it, the one that begins last. A train that no legal day can hold is missing"""
    home, clock, out = ways_home(runs, c), [], {}
    for n, r in enumerate(runs):
        clock += (r["arrival_min"] + c["shortest_break"], 0, n), (r["departure_min"], 1, n)
    clock.sort()
    for at in range(len(clock) - 1, -1, -1):
        start, leaves, first = clock[at]
        if not leaves or len(out) == len(runs):
            continue
        h, end = runs[first]["origin"], start + c["longest_day"] - c["sign_on_and_off"]
        waiting, before = {}, {}
        for minute, leaves, n in clock[at:]:
            if minute > end:
                break
            r = runs[n]
            if leaves and (n == first or r["origin"] in waiting) and r["arrival_min"] <= end:
                before[n] = None if n == first else waiting[r["origin"]]
                if n not in out and home[n].get(h, (end + 1,))[0] <= end:
                    day = [n]
                    while before[day[0]] is not None:
                        day.insert(0, before[day[0]])
                    out[n] = day + ride(home, n, h)
            elif not leaves and n in before:
                waiting.setdefault(r["destination"], n)
    return out


def plan(runs, c, luck=lambda: 0):
    """along the clock: a train goes to a crew that stands there, is rested and can still be home in time; who began first goes first -> list of days"""
    home, holds = ways_home(runs, c), possible(runs, c)
    days, here = [], collections.defaultdict(list)                      # a day: trains, start, rested at home?
    late = lambda day, k, rested: home[k].get(runs[day[0]]["origin"], (10 ** 9,))[0] - runs[day[0]]["departure_min"] + c["sign_on_and_off"] > c["longest_day_with_rest" if rested else "longest_day"]
    for k in sorted(range(len(runs)), key=lambda k: (runs[k]["departure_min"], runs[k]["arrival_min"])):
        r, can = runs[k], []
        for x in here[r["origin"]]:
            free = r["departure_min"] - runs[x[0][-1]]["arrival_min"]
            rested = x[1] or (r["origin"] == runs[x[0][0]]["origin"] and free >= c["long_rest"])
            if free >= c["shortest_break"] and not late(x[0], k, rested):
                can.append((runs[x[0][0]]["departure_min"] + luck(), len(can), x, rested))
        if can:
            _, _, x, rested = min(can, key=lambda y: y[:2])
            here[r["origin"]].remove(x)
            x[0].append(k)
            x[1] = rested
        else:
            day = holds[k]
            x = [day[:day.index(k) + 1], False]
            days.append(x)
        here[r["destination"]].append(x)
    return [d + ride(home, d[-1], runs[d[0]]["origin"]) for d, _ in days]


def make(path, name, day=None, kind="rail", agency="", longest_run="100000", place=None, near="0", **rules):
    folder = core.ROOT / "tests" / name
    if folder.exists():
        sys.exit(f"tests/{name} is there already")
    if set(rules) - set(RULES):
        sys.exit(f"there is no option {sorted(set(rules) - set(RULES))[0]}")
    c = {**RULES, **{k: int(v) for k, v in rules.items()}}
    day, kind, today, ends, stops, routes, who = city.read(path, day, kind)
    if agency:
        mine = {r["agency_id"]: r["agency_name"] for r in city.Feed(path).rows("agency.txt") if r["agency_name"].strip().lower() == agency.lower()}
        ends, who = {t: x for t, x in ends.items() if routes[today[t]["route_id"]].get("agency_id") in mine}, " and ".join(dict.fromkeys(mine.values()))
    top = lambda s: stops[s]["station"] if stops[s]["station"] in stops else s
    if int(near):                                                        # terminal stops less than 200 m apart are one place, as in `grade.py city`
        where, first = city.places(stops, {e[0] for x in ends.values() for e in x})
        top = lambda s: first[where[s]]
    rows, names = [], {}
    for t, (a, b) in ends.items():
        start, end = math.floor(a[1]), math.ceil(b[1])
        p, q = top(a[0]), top(b[0])
        if start <= end <= start + int(longest_run):
            rows.append(dict(trip_id=t, line=routes[today[t]["route_id"]].get("route_long_name") or routes[today[t]["route_id"]].get("route_short_name") or today[t]["route_id"], origin=p, destination=q, departure_min=start, arrival_min=end))
    rows.sort(key=lambda r: (r["departure_min"], r["arrival_min"], r["trip_id"]))
    if not rows:
        sys.exit(f"no {kind} trips on {day} after the choices you made")
    holds = possible(rows, c)
    lost, runs = len(rows) - len(holds), [r for k, r in enumerate(rows) if k in holds]
    if not runs:
        sys.exit("no train can be run out and home again within these rules")
    used = sorted({r[k] for r in runs for k in ("origin", "destination")})
    folder.mkdir(parents=True)
    core.save(folder / "run.csv", list(runs[0]), [list(r.values()) for r in runs])
    simple = [(runs[k]["trip_id"], n) for n, d in enumerate(plan(runs, c), 1) for k in d]
    core.save(folder / "simple.csv", ("trip_id", "crew"), simple)
    col = lambda n, k, m, u=None: dict(name=n, type=k, **({"unit": u} if u else {}), meaning=m)
    spots = [dict(id=s, name=stops[s]["name"], lat=round(stops[s]["at"][0], 5), lon=round(stops[s]["at"][1], 5)) for s in used]
    for s in spots:
        s["s2"] = s2.token(s2.cell(s["lat"], s["lon"]))
    says = dict(shortest_break="shortest time between two trains of a crew", sign_on_and_off="time for signing on before the first train and signing off after the last one, together", longest_day="longest day of a crew, from signing on to signing off",
                long_rest="a rest at home of at least this length makes the day a day with a long rest", longest_day_with_rest="longest day of a crew that has a long rest at home in between")
    out = f"{lost} of the {len(rows)} trains cannot be reached, or not be left again, on a legal day with the trains of this timetable; they are left out. A railway sends the crew by road or with an empty train"
    about = {"$schema": "../../schemas/test.schema.json", "name": name, "number": "9-R23-0-99", "version": "0.0.1", "title": f"Whole days for the train crews of {who}", "question": "How few crews can run this day, if every crew is home again in time?",
             "story": f"{len(runs):,} trains run on {day}. A crew takes trains one after the other and ends its day where it began. It may also ride along on a train that another crew runs. Which crew is on which trains, so that as few crews as possible come to work?",
             "mode": {"rail": "rail", "bus": "bus"}.get(kind, "metro"), "place": place or who, "places": spots, "decision": "drivers", "scale": "network", "cell": "R23" if kind == "rail" else "T23", "also": [], "form": "choose columns", "judge": "crew_days",
             "size": f"{len(runs):,} trains, {len(used)} stations", "rules": ["Every train of `run.csv` gets at least one crew. If a train has several crews, one runs it and the others ride along; for them it is work too.", "The next train of a crew starts at the station where its last one ended, at least `shortest_break` minutes later.",
                                                                          "A crew ends its day at the station where it began.", "From signing on to signing off a day lasts at most `longest_day` minutes. If the crew has a rest of at least `long_rest` minutes in between at the station where it began, the day may last `longest_day_with_rest` minutes."],
             "numbers": {k: dict(value=v, unit="minutes", meaning=says[k]) for k, v in c.items()},
             "tables": [dict(file="run.csv", rows=len(runs), holds="the trains of the day", columns=[col("trip_id", "text", "the train"), col("line", "text", "its line"), col("origin", "text", "station where it starts"), col("destination", "text", "station where it ends"), col("departure_min", "integer", "it leaves then, rounded down", "minutes after midnight"), col("arrival_min", "integer", "it arrives then, rounded up", "minutes after midnight")])],
             "answer": dict(rows="one row for each crew on each train", columns=[col("trip_id", "text", "the train"), col("crew", "integer", "number of the crew")]), "value": dict(counts="crews", better="smaller"), "simple": dict(file="simple.csv", value=0),
             "data": dict(real="trains, times and stations of the timetable; the 12 hours and the rest of 4 hours follow the federal rules for passenger train crews, 49 CFR 228.405, in a short form",
                          chosen_or_made_up=[f"{c['shortest_break']} minutes between two trains, {c['sign_on_and_off']} minutes for signing on and off", "a crew may begin at any station where a train starts; a railway has fixed home stations", "one crew for each train; the number of people in it, days off, labor agreements, spare crews and trips by road are left out"] + ([out] if lost else []),
                          sources=[dict(text=f"Timetable (GTFS) of {who}", license="the terms of the agency")], note="This is a test of planning methods, not advice to an agency."),
             "papers": [dict(text="Caprara, Fischetti, Toth, Vigo, Guida (1997), Algorithms for railway crew management, Mathematical Programming", doi="10.1007/bf02614314")]}
    (folder / "test.json").write_text(json.dumps(about, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    g = kinds.grade(core.Test(folder), folder / "simple.csv")
    if not g["legal"]:
        sys.exit(f"the example answer is not legal: {g['reason']}")
    about["simple"]["value"] = g["value"]
    (folder / "test.json").write_text(json.dumps(about, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"tests/{name}: {who}, {day}, {len(runs):,} trains between {len(used)} stations" + (f"; {lost} trains left out that no legal day can hold" if lost else ""))
    print(f"  first come, first served: {g['value']} crews (simple.csv)")
    return core.Test(folder)
