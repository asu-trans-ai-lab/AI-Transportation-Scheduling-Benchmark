"""How many train sets does a whole railway need, week after week? Any timetable in GTFS form (zip file or folder), Python only.

    python grade.py week my_feed.zip
    python grade.py week my_feed.zip start=2027-01-11 agency=Amtrak kind=rail turn=60

A train that runs for two days is still on the way when the next one leaves. So 1 day says little about a railway with long lines; here the week from `start` on
repeats for ever. A train set stays on its line. After a train it stands at least `turn` minutes, then it takes the next train of its line from the same station.

For every line this gives the fewest train sets, and nobody can do better: at each station take the minute in which the departures so far are most ahead of the sets
that came in and are ready. So many sets must stand there when the week begins, and the others are on the way at that moment. Whoever leaves first with the set that
is ready first needs no more than that. (The largest deficit; Ceder and Stern 1981, doi 10.1287/trsc.15.4.338, use it for buses.)
A line on which some station has more departures than arrivals in the week needs empty runs; it gets no number here.
"""
import collections
import datetime
import math

import city

WEEK = 7 * 1440


def trains(path, start=None, kind="rail", agency=""):
    """-> first day, [(line, from, to, departure, arrival)] of one week, in minutes from the first day on; names of the stations"""
    feed = city.Feed(path)
    run, who = city.services(feed), {r.get("agency_id", ""): r["agency_name"].strip().lower() for r in feed.rows("agency.txt")}
    routes = {r["route_id"]: r for r in feed.rows("routes.txt") if city.KINDS.get(r["route_type"].strip()) == kind and (not agency or who.get(r.get("agency_id", "")) == agency.lower())}
    trips = {t["trip_id"]: t for t in feed.rows("trips.txt") if t["route_id"] in routes}
    size = collections.Counter(t["service_id"] for t in trips.values())
    if start:
        first = datetime.date.fromisoformat(start)
    else:                                                               # the week with the middle number of trains
        mondays = sorted((sum(size[s] for k in range(7) for s in run.get(d + datetime.timedelta(k), ())), d) for d in run if d.weekday() == 0)
        first = [d for n, d in mondays if n][len([d for n, d in mondays if n]) // 2]
    stops = city.stops_of(feed)
    top = lambda s: stops[s]["station"] if stops[s]["station"] in stops else s
    out = []
    for t, (a, b) in city.first_and_last(feed, trips, stops).items():
        line = routes[trips[t]["route_id"]]
        for k in range(7):
            if trips[t]["service_id"] in run.get(first + datetime.timedelta(k), ()):
                out.append((line.get("route_long_name") or line.get("route_short_name") or line["route_id"], top(a[0]), top(b[0]), k * 1440 + math.floor(a[1]), k * 1440 + math.ceil(b[1])))
    return first, out, {s: stops[s]["name"] for x in out for s in x[1:3]}


def sets(line, turn):
    """trains of one line -> fewest train sets, or None if a station is out of balance; and the stations that are"""
    events, away = collections.defaultdict(list), 0
    for _, a, b, leaves, comes in line:
        ready = comes + turn
        away += ready // WEEK - leaves // WEEK                          # sets on the way, or not yet ready, when a week begins
        events[a].append((leaves % WEEK, 1))
        events[b].append((ready % WEEK, 0))
    stand, odd = 0, {}
    for place, e in events.items():
        ahead = most = 0
        for _, leaves in sorted(e):                                     # ready at a minute: may leave in it
            ahead += 1 if leaves else -1
            most = max(most, ahead)
        stand += most
        if ahead:
            odd[place] = ahead
    return (None if odd else away + stand), odd


def main(path, turn="60", **choices):
    first, rows, names = trains(path, **choices)
    lines = collections.defaultdict(list)
    for r in rows:
        lines[r[0]].append(r)
    print(f"week from {first}, {len(rows):,} trains on {len(lines)} lines, {sum(r[4] - r[3] for r in rows) / 60:,.0f} hours on the way; {turn} minutes at least between two trains of a set")
    print(f"{'line':<42}{'trains':>7}{'longest, h':>12}{'fewest sets':>13}")
    total = out = 0
    for name, v in sorted(lines.items(), key=lambda x: -len(x[1])):
        n, odd = sets(v, int(turn))
        total, out = total + (n or 0), out + (n is None) * len(v)
        print(f"{name[:41]:<42}{len(v):>7}{max(r[4] - r[3] for r in v) / 60:>12.1f}{n if n else '-':>13}" + ("   needs empty runs: " + ", ".join(f"{names[p]} {'+' if k > 0 else ''}{k}" for p, k in odd.items()) if odd else ""))
    print(f"together {total:,} train sets for {len(rows) - out:,} trains" + (f"; {out:,} trains are on lines without a number" if out else ""))
    return first, lines
