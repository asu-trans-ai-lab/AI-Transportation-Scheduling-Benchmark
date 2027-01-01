"""Any city in one line: a timetable in GTFS form (zip file or folder) becomes a test, "how few vehicles can run this day?"

    python grade.py city my_feed.zip my-city
    python grade.py city my_feed.zip my-city day=2024-01-10 kind=bus rest=0 speed=30 longest_empty=60

    day             the day to plan; without it the middle one of all Wednesdays of the feed
    kind            tram, metro, rail, bus, ferry ...; without it the kind with the most trips
    rest            minutes that a vehicle stands between two trips at least
    speed           km/h of an empty run, over 1.3 times the straight line
    longest_empty   minutes; longer empty runs are not offered

The feed stays yours: this program only reads it. Python only. If highspy is there, the test is solved at once.
"""
import collections
import csv
import datetime
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import core
import kinds
import s2

KINDS = {"0": "tram", "1": "metro", "2": "rail", "3": "bus", "4": "ferry", "5": "cable tram", "6": "gondola", "7": "funicular", "11": "trolleybus", "12": "monorail"}
NEAR = 200                                                              # meters: terminal stops that are closer than this are one place


class Feed:
    def __init__(self, path):
        self.path, self.zip = Path(path), None
        if self.path.is_file():
            self.zip = zipfile.ZipFile(self.path)
            self.names = {n.rsplit("/", 1)[-1]: n for n in self.zip.namelist() if "__MACOSX" not in n}
        elif self.path.is_dir():
            self.names = {p.name: p for p in self.path.iterdir()}
        else:
            sys.exit(f"there is no feed {path}")

    def rows(self, file, must=True):
        if file not in self.names:
            if must:
                sys.exit(f"the feed has no {file}")
            return
        raw = self.zip.open(self.names[file]) if self.zip else open(self.names[file], "rb")
        with raw, io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
            r = csv.reader(f, skipinitialspace=True)
            head = [h.strip() for h in next(r)]
            for x in r:
                if x:
                    yield dict(zip(head, x))


def services(feed):
    """day -> services that run"""
    out, date = collections.defaultdict(set), lambda x: datetime.datetime.strptime(x.strip(), "%Y%m%d").date()
    for r in feed.rows("calendar.txt", False):
        a, b = date(r["start_date"]), date(r["end_date"])
        for k in range(min(1500, (b - a).days) + 1):
            d = a + datetime.timedelta(k)
            if r[("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")[d.weekday()]].strip() == "1":
                out[d].add(r["service_id"])
    for r in feed.rows("calendar_dates.txt", False):
        (out[date(r["date"])].add if r["exception_type"].strip() == "1" else out[date(r["date"])].discard)(r["service_id"])
    return out


def minute(text):
    h, m, s = map(int, text.strip().split(":"))
    return h * 60 + m + s / 60


def km(a, b):
    """straight line between two places on the globe"""
    (x, y), (u, v) = ((math.radians(p[0]), math.radians(p[1])) for p in (a, b))
    return 12742 * math.asin(math.sqrt(math.sin((u - x) / 2) ** 2 + math.cos(x) * math.cos(u) * math.sin((v - y) / 2) ** 2))


def places(stops, used):
    """terminal stops -> number of their place; stops of one station or less than NEAR meters apart belong together"""
    top, used = {s: s for s in used}, sorted(used)
    def root(s):
        while top[s] != s:
            s = top[s]
        return s
    station, grid = {}, collections.defaultdict(list)
    for s in used:
        lat, lon = stops[s]["at"]
        mates = [station[stops[s]["station"]]] if stops[s]["station"] in station else []
        cell = (int(lat // .003), int(lon // .005))
        mates += [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in grid[cell[0] + i, cell[1] + j] if km(stops[q]["at"], (lat, lon)) * 1000 < NEAR]
        for q in mates:
            top[root(s)] = root(q)
        if stops[s]["station"]:
            station[stops[s]["station"]] = s
        grid[cell].append(s)
    names = {r: k for k, r in enumerate(sorted({root(s) for s in used}), 1)}
    return {s: names[root(s)] for s in used}, {k: r for r, k in names.items()}


def stops_of(feed):
    return {r["stop_id"]: dict(name=r["stop_name"], at=(float(r["stop_lat"]), float(r["stop_lon"])), station=r.get("parent_station", "").strip()) for r in feed.rows("stops.txt") if r.get("stop_lat", "").strip()}


def first_and_last(feed, trips, stops):
    """trip -> (first stop, minute it leaves), (last stop, minute it arrives). A feed can put a stop on the wrong day: if more than 20 hours pass between two
    stops in a row that are less than 300 km apart, all times from there on are taken 24 hours earlier, and the program says how many trips that were"""
    calls, out, mended = collections.defaultdict(list), {}, collections.Counter()
    for r in feed.rows("stop_times.txt"):
        if r["trip_id"] in trips:
            a, b = r.get("arrival_time", "").strip(), r.get("departure_time", "").strip()
            if a or b:
                calls[r["trip_id"]].append((int(r["stop_sequence"]), r["stop_id"], minute(a or b), minute(b or a)))
    for t, v in calls.items():
        v.sort()
        back = 0
        for x, y in zip(v, v[1:]):
            if y[2] - x[3] > 1200 and km(stops[x[1]]["at"], stops[y[1]]["at"]) < 300:
                back += 1440
                mended[stops[x[1]]["name"], stops[y[1]]["name"]] += 1
        out[t] = (v[0][1], v[0][3]), (v[-1][1], v[-1][2] - back)
    for (x, y), n in mended.most_common():
        print(f"  the feed lets {n} trips take a day longer from {x} to {y}, two stops in a row; here they arrive 24 hours earlier")
    return out


def read(path, day=None, kind=None):
    """one day of a feed -> day, kind, its trips, first and last stop of each, stops, routes, names of the agencies"""
    feed = Feed(path)
    run, routes = services(feed), {r["route_id"]: r for r in feed.rows("routes.txt")}
    trips = {r["trip_id"]: r for r in feed.rows("trips.txt") if r["route_id"] in routes}
    size = collections.Counter(r["service_id"] for r in trips.values())
    count = {d: sum(size[s] for s in v) for d, v in run.items()}
    good = sorted((n, d) for d, n in count.items() if n and d.weekday() == 2) or sorted((n, d) for d, n in count.items() if n)
    if not good:
        sys.exit("the feed has no day with trips")
    day = datetime.date.fromisoformat(day) if day else good[len(good) // 2][1]
    if not count.get(day):
        sys.exit(f"no trips on {day}; the feed runs from {min(d for d in count if count[d])} to {max(d for d in count if count[d])}")
    of = lambda t: KINDS.get(routes[t["route_id"]]["route_type"].strip(), "other")
    today = {k: t for k, t in trips.items() if t["service_id"] in run[day]}
    kind = kind or collections.Counter(map(of, today.values())).most_common(1)[0][0]
    today = {k: t for k, t in today.items() if of(t) == kind}
    if not today:
        sys.exit(f"no {kind} on {day}")
    stops = stops_of(feed)
    ends = first_and_last(feed, today, stops)
    agency = " and ".join(dict.fromkeys(r["agency_name"] for r in feed.rows("agency.txt", False) if r.get("agency_id") in {None, "", *(routes[t["route_id"]].get("agency_id") for t in today.values())})) or str(path)
    return day, kind, today, ends, stops, routes, agency


def make(path, name, day=None, kind=None, rest="0", speed="30", longest_empty="60"):
    folder = core.ROOT / "tests" / name
    if folder.exists():
        sys.exit(f"tests/{name} is there already")
    day, kind, today, ends, stops, routes, agency = read(path, day, kind)
    where, first = places(stops, {e[0] for x in ends.values() for e in x})
    rows = sorted((math.floor(a[1]), math.ceil(b[1]), t, where[a[0]], where[b[0]]) for t, (a, b) in ends.items() if b[1] >= a[1])
    empty = []
    for p, s in first.items():
        for q, u in first.items():
            way = math.ceil(km(stops[s]["at"], stops[u]["at"]) * 1.3 / float(speed) * 60)
            if p != q and way <= int(longest_empty):
                empty.append((p, q, way))
    folder.mkdir(parents=True)
    def table(file, head, lines):
        with open(folder / file, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(lines)
    table("trip.csv", ("trip_id", "line", "from_place", "to_place", "start_minute", "end_minute"), [(t, routes[today[t]["route_id"]].get("route_short_name") or today[t]["route_id"], p, q, a, b) for a, b, t, p, q in rows])
    table("place.csv", ("place", "name", "lat", "lon"), [(p, stops[s]["name"], round(stops[s]["at"][0], 5), round(stops[s]["at"][1], 5)) for p, s in first.items()])
    table("empty.csv", ("from_place", "to_place", "minutes"), empty)
    waiting, number, simple = collections.defaultdict(list), 0, []       # simple: a vehicle waits where it is, the one that came first leaves first
    for a, b, t, p, q in rows:
        ready = [x for x in waiting[p] if x[0] + int(rest) <= a]
        if ready:
            waiting[p].remove(ready[0])
            v = ready[0][1]
        else:
            number += 1
            v = number
        waiting[q].append((b, v))
        waiting[q].sort()
        simple.append((t, v))
    table("simple.csv", ("trip_id", "vehicle"), simple)
    col = lambda n, k, m, u=None: dict(name=n, type=k, **({"unit": u} if u else {}), meaning=m)
    spots = [dict(id=str(p), name=stops[s]["name"], lat=round(stops[s]["at"][0], 5), lon=round(stops[s]["at"][1], 5)) for p, s in first.items()]
    for q in spots:
        q["s2"] = s2.token(s2.cell(q["lat"], q["lon"]))
    about = {"$schema": "../../schemas/test.schema.json", "name": name, "number": "9-T15-0-99", "version": "0.0.1", "title": f"One day of {agency}: how few vehicles?", "question": "How few vehicles can run this day?",
             "story": f"{len(rows):,} {kind} trips run on {day}. After a trip the vehicle waits for the next one, or it drives empty to another place. Which vehicle runs which trip, so that the day needs as few vehicles as possible and little empty driving?",
             "mode": {"bus": "bus", "trolleybus": "bus", "rail": "rail", "ferry": "sea"}.get(kind, "metro"), "place": agency, "places": spots, "decision": "vehicles", "scale": "network", "cell": {"rail": "R15", "ferry": "S15"}.get(kind, "T15"), "also": [], "form": "path", "judge": "fleet",
             "size": f"{len(rows):,} trips, {len(first)} terminals", "rules": ["Every trip of `trip.csv` gets one vehicle.", "Between two trips a vehicle rests at least `shortest_rest` minutes. If the next trip starts at another place, it also needs the minutes of `empty.csv`. A pair of places that is not in that table is too far.", "Places are terminals: stops of one station or less than 200 meters apart."],
             "numbers": {"cost_of_a_vehicle": dict(value=1000, unit="points", meaning="a vehicle that is used on this day"), "shortest_rest": dict(value=int(rest), unit="minutes", meaning="shortest time between two trips of a vehicle")},
             "tables": [dict(file="trip.csv", rows=len(rows), holds="the trips of the day", columns=[col("trip_id", "text", "name of the trip in the timetable"), col("line", "text", "line"), col("from_place", "integer", "it starts here"), col("to_place", "integer", "it ends here"), col("start_minute", "integer", "minute of the day, rounded down", "minute"), col("end_minute", "integer", "minute of the day, rounded up", "minute")]),
                        dict(file="place.csv", rows=len(first), holds="the terminals", columns=[col("place", "integer", "number of the place"), col("name", "text", "name of one of its stops"), col("lat", "number", "latitude", "degrees"), col("lon", "number", "longitude", "degrees")]),
                        dict(file="empty.csv", rows=len(empty), holds="empty runs", columns=[col("from_place", "integer", "from"), col("to_place", "integer", "to"), col("minutes", "integer", "minutes of the empty run", "minutes")])],
             "answer": dict(rows="one row for each trip", columns=[col("trip_id", "text", "the trip"), col("vehicle", "integer", "number of the vehicle that runs it")]),
             "value": dict(counts="1000 for a vehicle, 1 for a minute of empty driving", better="smaller"), "simple": dict(file="simple.csv", value=0),
             "data": dict(real="trips, times and places of the timetable", chosen_or_made_up=[f"a vehicle rests {rest} minutes at least", f"empty runs go at {speed} km/h over 1.3 times the straight line, at most {longest_empty} minutes", "depots, chargers, sizes of vehicles and drivers are left out"], sources=[dict(text=f"Timetable (GTFS) of {agency}", license="the terms of the agency")], note="This is a test of planning methods, not advice to an agency."), "papers": [dict(text="Bunte, Kliewer (2009), An overview on vehicle scheduling models, Public Transport", doi="10.1007/s12469-010-0018-5")]}
    (folder / "test.json").write_text(json.dumps(about, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    g = kinds.grade(core.Test(folder), folder / "simple.csv")
    about["simple"]["value"] = g["value"]
    (folder / "test.json").write_text(json.dumps(about, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    e = sorted([(a, 1) for a, *_ in rows] + [(b + int(rest), -1) for _, b, *_ in rows])
    now = most = 0
    for _, x in e:
        now += x
        most = max(most, now)
    print(f"tests/{name}: {agency}, {day}, {len(rows):,} {kind} trips between {len(first)} places")
    print(f"  at the busiest minute {most} trips run at once: no plan has fewer vehicles")
    print(f"  without empty runs: {g['parts']['vehicles']} vehicles (simple.csv)")
    return core.Test(folder), most
