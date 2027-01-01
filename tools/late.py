"""Two plans can cost the same and stand a bad day very differently. This tool lets trains, buses and planes be late and counts what breaks.

    python grade.py late TEST answer.csv                    share=0.3 minutes=12 nights=2000 seed=1 can follow

It is not part of the value: a plan is still compared by what the test counts. But of two plans of the same value, the one that breaks less is the better plan.

- yard: every train comes late with probability `share`, by 1 to `minutes` minutes, and still goes on its track. A night fails if a train then stands in the way of another one.
- buses and drivers: every trip ends late in the same way. The next trip of the bus or the driver waits for it, and may be late itself.
- gates: no dice. Every flight is as late as it really was on that day; a plane that finds its gate taken waits.
"""
import random
from collections import defaultdict

from core import need


def draw(dice, share, minutes):
    return 1 + int(dice.random() * minutes) if dice.random() < share else 0


def yard(test, answer, share, minutes, nights, dice):
    A, D, on = {r["arrival_id"]: r for r in test.table("arrival.csv")}, {r["departure_id"]: r for r in test.table("departure.csv")}, defaultdict(list)
    for r in answer:
        if r["track"] is not None:
            on[A[r["arrival_id"]]["yard"], r["track"]].append((A[r["arrival_id"]]["minute"], D[r["departure_id"]]["minute"]))
    pairs = [sorted((a, b)) for q in on.values() for n, a in enumerate(q) for b in q[n + 1:]]
    fail = 0
    for _ in range(nights):
        late = defaultdict(lambda: draw(dice, share, minutes))
        fail += any(q[0] + late[p] < y[0] + late[r] if q[1] < y[1] else y[0] + late[r] < q[0] + late[p] for q, y, p, r in ((x[0], x[1], (i, 0), (i, 1)) for i, x in enumerate(pairs)))
    return {"trains that share a track, pairs": len(pairs), "shortest time between two of them, minutes": min((b[0] - a[0] for a, b in pairs), default=None), "nights that fail": f"{fail / nights:.1%}"}


def chain(days, share, minutes, nights, dice):
    """days: for each bus or driver its trips in order as (start, end, minutes needed before the next trip)"""
    total = worst = trips = 0
    for _ in range(nights):
        for day in days:
            ready = -10 ** 9
            for start, end, after in day:
                behind = max(0, ready - start)
                trips += behind > 0
                total += behind
                worst = max(worst, behind)
                ready = end + behind + draw(dice, share, minutes) + after
    return {"trips that start late, a day": round(trips / nights, 1), "minutes they are late in all, a day": round(total / nights, 1), "the latest start, minutes": worst}


def driver_days(test, answer, *how):
    R, work = {r["trip_id"]: r for r in test.table("run.csv")}, defaultdict(list)
    for r in answer:
        work[r["driver"]].append(R[r["trip_id"]])
    return chain([[(r["departure_min"], r["arrival_min"], test.numbers["shortest_break"]) for r in sorted(day, key=lambda r: r["departure_min"])] for day in work.values()], *how)


def fleet(test, answer, *how):
    R, empty, work = {r["trip_id"]: r for r in test.table("trip.csv")}, {(r["from_place"], r["to_place"]): r["minutes"] for r in test.table("empty.csv")}, defaultdict(list)
    for r in answer:
        work[r["vehicle"]].append(R[r["trip_id"]])
    days = []
    for day in work.values():
        day.sort(key=lambda r: (r["start_minute"], r["end_minute"]))
        days.append([(a["start_minute"], a["end_minute"], test.numbers["shortest_rest"] + (0 if b is None or a["to_place"] == b["from_place"] else empty[a["to_place"], b["from_place"]])) for a, b in zip(day, [*day[1:], None])])
    return chain(days, *how)


def gates(test, answer, *_):
    F, S, at = {(r["kind"], r["flight"]): r for r in test.table("flight.csv")}, {r["stay"]: r for r in test.table("stay.csv")}, defaultdict(list)

    def late(kind, flight):
        r = F[kind, flight]
        x = r["actual_minute"] - r["scheduled_minute"]
        return x + 1440 if x < -720 else x                              # an actual time after midnight is written as a small minute
    c = test.numbers
    for r in answer:
        s = S[r["stay"]]
        a = None if s["arrival_minute"] is None else s["arrival_minute"] + r["arrival_shift"] + late("lands", s["landing"])
        d = None if s["departure_minute"] is None else s["departure_minute"] + r["departure_shift"] + late("leaves", s["departure"])
        plan = s["arrival_minute"] if s["arrival_minute"] is not None else s["departure_minute"] - c["minutes_at_gate_before_departure"]
        at[r["gate"]].append((plan, a if a is not None else d - c["minutes_at_gate_before_departure"], d if d is not None else a + c["minutes_at_gate_after_landing"]))
    pairs = [(a, b) for q in at.values() for a, b in zip(sorted(q), sorted(q)[1:])]
    taken = [a[2] - b[1] for a, b in pairs if a[2] > b[1]]
    return {"times a gate goes from one plane to the next": len(pairs), "times the gate is still taken": len(taken), "minutes of waiting": sum(taken), "times with less than the planned minutes in between": sum(b[1] - a[2] < c["minutes_between_planes"] for a, b in pairs)}


LATE = {f.__name__: f for f in (yard, driver_days, fleet, gates)}


def late(test, file, share=".3", minutes="12", nights="2000", seed="1"):
    """-> dict of what happens to a legal plan"""
    need(test.about["judge"] in LATE, f"{test.name}: there is no rule for being late yet")
    return LATE[test.about["judge"]](test, test.answer(file), float(share), int(minutes), int(nights), random.Random(int(seed)))
