"""The walk through the phase-time network in C++, for larger lights. It needs g++ on Linux or macOS and 1 to 5 GB of memory.

    python grade.py solver solvers/phase_time_walk_fast.py road-17-control-mill-us60 --seconds 300

First a quick walk that keeps 300 plans for each node. Then, for a light with up to 4 phases, the walk that covers every plan; for a larger one, a walk that
keeps 2,000. The last line says what is proven.
"""
import csv
import itertools
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(os.environ.get("BENCHMARK", Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(ROOT / "judge"))
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
begin = time.time()
test = core.Test(folder)
STEP = test.numbers["step_seconds"]
T, phases, groups, clear, short = kinds.signal_rules(test)


def teams():
    """three lane groups that never have green together, the busiest first; then pairs"""
    left, out = [g for g in range(len(groups)) if groups[g]["cars"]], []
    load = lambda g: groups[g]["cars"] / groups[g]["lanes"]
    while len(left) > 2:
        three = [c for c in itertools.combinations(left, 3) if not any(groups[a]["green_in"] & groups[b]["green_in"] for a, b in itertools.combinations(c, 2))]
        if not three:
            break
        best = max(three, key=lambda c: sum(map(load, c)))
        out.append(best)
        left = [g for g in left if g not in best]
    while len(left) > 1:                                                # then pairs, if possible two that never have green together
        best = max(itertools.combinations(left, 2), key=lambda c: (not groups[c[0]]["green_in"] & groups[c[1]]["green_in"], sum(map(load, c))))
        out.append(best)
        left = [g for g in left if g not in best]
    return out + [(g,) for g in left]


with tempfile.TemporaryDirectory() as d:
    program, file = Path(d) / "walk", Path(d) / "light.txt"
    subprocess.run(["g++", "-O3", "-march=native", "-fopenmp", "-o", str(program), str(ROOT / "solvers" / "phase_time_walk.cpp")], check=True)
    square = lambda x: [" ".join(str(x.get((a, b), x[0, b])) for b in phases) for a in phases]
    file.write_text("\n".join([f"{len(phases)} {T} {len(groups)}", *square(clear), *square(short), *(f"{g['lanes']} " + " ".join(str(int(p in g["green_in"])) for p in phases) + " " + " ".join(map(str, g["come"])) for g in groups)]) + "\n")
    known, floor = None, 0
    for keep in (300, 0) if len(phases) < 5 else (300, 2000):          # more phases: no walk that covers every plan fits into the memory
        left = begin + seconds - time.time() - 2
        if left < 1:
            break
        try:
            p = subprocess.run([str(program), str(file), "75" if len(phases) < 5 else "40", str(keep), *(",".join(map(str, t)) for t in teams())], capture_output=True, text=True, timeout=left, env={**os.environ, **({"UB": str(known + 1)} if known else {})})
        except subprocess.TimeoutExpired:
            break
        lines = p.stdout.split("\n")
        at_start = [x for x in p.stderr.split("\n") if x.startswith("lower bound at the start")]
        floor = max([floor, *(int(x.split()[5]) // 2 * STEP for x in at_start)])
        rows = [tuple(map(int, x.split())) for x in lines[1:] if x]
        if rows:
            known = int(lines[0])
            while len(rows) > 1 and rows[-1][1] >= T:                   # a change that reaches past the end: stay instead
                rows.pop()
            rows[-1] = (*rows[-1][:2], T)
            with open(answer, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["phase", "green_from", "green_until"])
                w.writerows((phases[a], b * STEP, e * STEP) for a, b, e in rows)
        whole = keep == 0 and p.returncode == 0 and known
        print(f"{keep or 'all'} plans a node: {known * STEP if known else '-'} seconds of waiting; no plan is below {known * STEP if whole else floor}; {time.time() - begin:.0f} s", flush=True)
