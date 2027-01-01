"""The rule of practice for the tunnel: the train that is ready first goes first; if two are ready in the same
minute, the fuller one. Every new method should beat it.

    python grade.py solver solvers/first_come.py metro-05-time-station --days 50 --seed 900001

It also writes its lower bound without any price (all prices 0): what the day costs if the two branches never meet.
"""
import csv
import json
import sys
from fractions import Fraction
from pathlib import Path

folder, answer = Path(sys.argv[1]), Path(sys.argv[2])
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
if test["judge"] != "merge":
    raise SystemExit("this rule is for two branches that meet")
gap = Fraction(str(test["numbers"]["minutes_between_trains"]["value"]))
branches = {}
for row in csv.DictReader((folder / "train.csv").open(newline="", encoding="utf-8")):
    branches.setdefault(row["branch"], []).append(row)
lines, last = [list(reversed(x)) for x in branches.values()], None
with answer.open("w", newline="", encoding="utf-8") as f:
    out = csv.writer(f)
    out.writerow(["trip_id", "minute"])
    while any(lines):
        train = min((x for x in lines if x), key=lambda x: (Fraction(x[-1]["ready_minute"]), -Fraction(x[-1]["riders_on_board"]))).pop()
        ready = Fraction(train["ready_minute"])
        last = ready if last is None else max(ready, last + gap)
        out.writerow([train["trip_id"], int(last) if last == int(last) else float(last)])
(answer.parent / "prices.csv").write_text("minute,price\n400,0\n", encoding="utf-8")
