"""Which train waits, and where: an exact walk along the clock for trains on one line.

    python grade.py solver solvers/train_state.py freight-06-time-moffat --seconds 120          needs: g++

The state at a minute is the picture of the line: where every train stands or runs. Two pasts that lead to the same picture have the same future,
so only the one with less waiting is kept. When the walk is complete, no other timetable waits less, and the program says so.
It is quick where few trains are on the line at the same time. With more trains the number of pictures grows fast; then only the best ones are kept,
and the plan comes without a proof. With 200 seconds or more the program then walks again with the prices of groups of trains in
train_lines/groups, if there are any (made by train_groups.py). The walk is in train_lines/train_state.cpp.
Written by the Transportation+AI Lab, Arizona State University, December 2026.
"""
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from train_lines import HERE, case, rows


def main():
    test, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
    about = json.loads((test / "test.json").read_text(encoding="utf-8"))
    if about["judge"] != "line_trains":
        sys.exit("this program is for trains on one line")
    with tempfile.TemporaryDirectory() as t:
        folder = Path(t)
        case(test, test / "simple.csv", folder)
        (folder / "FTSettings.ini").write_text(f"[lagrangian]\nSafetyHeadway={about['numbers']['minutes_behind']['value']}\n")
        subprocess.run(["g++", "-O3", "-march=native", "-std=c++17", "-o", folder / "walk", HERE / "train_state.cpp"], check=True)
        long = seconds >= 200
        p = subprocess.run([folder / "walk", folder, str(round((.1 if long else .65) * seconds)), folder / "plan.csv"], env=dict(os.environ, HEUR=str(max(1, round((.1 if long else .25) * seconds))), QUIET="1"), capture_output=True, text=True, check=True)
        q = None
        high, groups = int(re.search(r"upper bound (\d+)", p.stdout)[1]), HERE / "groups" / f"{about['name']}.csv"
        if "PROVED" not in p.stdout and groups.exists() and seconds >= 200:    # prices of groups of trains make the walk shorter
            (folder / "prices.cut").write_text("".join(f"{r['first_train']} {r['last_train']} {r['minutes']}\n" for r in rows(groups)))
            q = subprocess.run([folder / "walk", folder, str(round(.6 * seconds)), folder / "better.csv"], env=dict(os.environ, HEUR="0", QUIET="1", UB=str(high + 1), PRICES=str(folder / "prices.cut")), capture_output=True, text=True)
            if "PROVED" in q.stdout:
                p = q
                (folder / "better.csv").replace(folder / "plan.csv")
        plan = [(r["train_id"], int(r["resource"][1:].split("-")[0]), int(r["entry"])) for r in rows(folder / "plan.csv")]
    with open(answer, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([("train", "block", "minute"), *plan])
    low, high = re.search(r"lower bound (\d+) upper bound (\d+)", p.stdout).groups()
    states = re.search(r"states (\d+)", p.stdout) if p is not q else None
    print((f"{int(states[1]):,} pictures of the line; " if states else "with prices of groups of trains; ") + f"{high} minutes of waiting; no plan is below {low}")


if __name__ == "__main__":
    main()
