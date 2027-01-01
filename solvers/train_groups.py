"""Lower bounds and better plans for trains on one line, group by group.

    python solvers/train_groups.py freight-06-time-crescent --seconds 600 --workers 4 --folder work          needs: pip install ortools

Trains that follow each other are taken out of the line and solved alone. What they wait at least, they also wait with all others around them:
a price on the whole group. The prices of small groups help to solve larger ones, up to the whole line. The prices that we found are in
train_lines/groups, one row for each group: first train, last train (counted from 0 by ready minute, then name), minutes.
The program starts from them and from the best stored plan, and goes on.
Written by the Transportation+AI Lab, Arizona State University, December 2026.
"""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

from train_lines import HERE, ROOT, case, rows


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("test")
    a.add_argument("--seconds", type=int, default=600)
    a.add_argument("--workers", type=int, default=2)
    a.add_argument("--folder", type=Path, default=Path("work"))
    a = a.parse_args()
    about = json.loads((ROOT / "tests" / a.test / "test.json").read_text(encoding="utf-8"))
    if about["judge"] != "line_trains":
        sys.exit("this program is for trains on one line")
    line = a.folder / "line" / a.test
    line.mkdir(parents=True, exist_ok=True)
    stored = [json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "results").glob(a.test + "--*.json")]
    best = min((r for r in stored if r["value"] is not None and r["answer"]), key=lambda r: r["value"], default=None)
    case(ROOT / "tests" / a.test, ROOT / "results" / best["answer"] if best else ROOT / "tests" / a.test / "simple.csv", line)
    (line / "FTSettings.ini").write_text(f"[lagrangian]\nSafetyHeadway={about['numbers']['minutes_behind']['value']}\n")
    plan, prices = a.folder / f"{a.test}.csv", a.folder / f"{a.test}.cut"
    if not plan.exists():                                                 # the blocks of a train in the order in which it runs over them
        seen, out = {}, []
        for r in sorted(rows(line / "start.csv"), key=lambda r: (r["train_id"], int(r["entry"]))):
            out.append((r["train_id"], seen.get(r["train_id"], 0), r["resource"], r["entry"], r["exit"]))
            seen[r["train_id"]] = out[-1][1] + 1
        with open(plan, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows([("train_id", "index", "resource", "entry", "exit"), *out])
    known = HERE / "groups" / f"{a.test}.csv"
    if known.exists() and not prices.exists():
        prices.write_text("".join(f"{r['first_train']} {r['last_train']} {r['minutes']}\n" for r in rows(known)))
    subprocess.run([sys.executable, HERE / "group_prices.py", str(line), str(a.folder), str(a.seconds), str(a.workers)], check=True)


if __name__ == "__main__":
    main()
