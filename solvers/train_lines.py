"""The proof for trains on one line: no plan with less waiting exists.

    python solvers/train_lines.py freight-06-time-bluefield --processes 4          needs: g++, pip install numpy highspy

It takes the best stored plan of the test, writes the test in the form that `train_lines/train_tree.py` reads, and lets that program look
for a plan that is 1 minute better. `END ... open 0` without a line `PLAN` means: there is none, so the stored plan is the best one.
About 11 minutes with 4 processes for 24 trains (Bluefield), 12 minutes for Waynoka, 70 minutes for Clovis.

How it works: a linear program over whole train runs, with a price for every block and minute; a walk along the clock finds the next run of
one train under these prices; then the search splits on which train goes first on a single-track block, or on leaving before or after a minute.
Written by the Transportation+AI Lab, Arizona State University, December 2026.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent / "train_lines"
FACTOR = {"fast": "1.25", "normal": "1.0", "slow": "0.85"}


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def case(test, answer, folder):
    """the test in the files of train_tree.py"""
    blocks, trains = rows(test / "block.csv"), rows(test / "train.csv")
    speed = {t["train"]: t["speed"] for t in trains}
    run = {(r["block"], r["speed"]): int(r["minutes"]) for r in rows(test / "minutes.csv")}

    def write(name, head, lines):
        with open(folder / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(lines)
    write("input_link.csv", "from,to,length,speed_ft,speed_tf,capacity,link_type,bidir".split(","),
          [(b["from_place"], b["to_place"], b["miles"], b["miles_an_hour"], b["miles_an_hour"], b["tracks"], 4, 1) for b in blocks])
    first, last = blocks[0]["from_place"], blocks[-1]["to_place"]
    write("input_train_info.csv", "train_id,origin,dest,dir,TOB,length,hazmat,speed_mult,entry,cost_stop,cost_early,cost_run,intended_arrival".split(","),
          [(t["train"], *((first, last, 1) if t["direction"] == "out" else (last, first, 2)), 0, 0, 0, FACTOR[t["speed"]], t["ready_minute"], 0, 0, 0, 0) for t in trains])
    write("start.csv", "train_id,index,resource,entry,exit".split(","),
          [(r["train"], 0, f"L{r['block']}-{int(r['block']) + 1}", r["minute"], int(r["minute"]) + run[r["block"], speed[r["train"]]]) for r in rows(answer)])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("test")
    a.add_argument("--processes", type=int, default=2)
    a.add_argument("--seconds", type=int, default=7200)
    a = a.parse_args()
    test = ROOT / "tests" / a.test
    if json.loads((test / "test.json").read_text(encoding="utf-8"))["judge"] != "line_trains":
        sys.exit("this program is for trains on one line")
    stored = [json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "results").glob(a.test + "--*.json")]
    best = min((r for r in stored if r["value"] is not None and r["answer"]), key=lambda r: r["value"], default=None)
    if best is None:
        sys.exit("there is no stored plan for this test")
    with tempfile.TemporaryDirectory() as t:
        folder = Path(t)
        case(test, ROOT / "results" / best["answer"], folder)
        for name in ("train_tree.py", "rail2.cpp"):
            (folder / name).write_bytes((HERE / name).read_bytes())
        subprocess.run(["g++", "-O3", "-march=native", "-shared", "-fPIC", "-o", "rail2.so", "rail2.cpp"], cwd=folder, check=True)
        print(f"best stored plan: {best['value']} minutes; is there one with {best['value'] - 1:.0f}?", flush=True)
        more = dict(os.environ, NSHD=str(folder), UBT=str(int(best["value"])), PS=str(a.processes), CR="8", NO="6", NT="6", K2="2", TB="2")
        subprocess.run([sys.executable, "train_tree.py", str(int(best["value"]) - 1), str(a.seconds), str(a.processes), "out"], cwd=folder, env=more, check=False)


if __name__ == "__main__":
    main()
