"""A traffic light: the strongest lower bound that we have, and the walk that uses it. Needs g++ on Linux or macOS and up to 8 GB of memory.

    python grade.py solver solvers/light_prices.py road-17-control-rural-southern --seconds 1800

First a quick walk through the phase-time network finds a good plan. Then the lane groups are split into teams of three, and prices for every step and
phase make the teams agree on one plan as far as they can: the lower bound goes up with every round. At last a walk that uses this bound. The last line says
what is proven. The C++ program light_prices.cpp explains how it works.
"""
import csv
import itertools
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
    """lane groups that never have green together belong into one team, the busiest first; three in a team"""
    load = lambda g: groups[g]["cars"] / groups[g]["lanes"]
    apart = lambda a, b: not groups[a]["green_in"] & groups[b]["green_in"]
    left, out = [g for g in range(len(groups)) if groups[g]["cars"]], []
    while left:
        size = min(3, len(left))
        best = max(itertools.combinations(left, size), key=lambda c: (sum(apart(a, b) for a, b in itertools.combinations(c, 2)) if size > 1 else 0) * 1000 + sum(map(load, c)))
        out.append(best)
        left = [g for g in left if g not in best]
    return [",".join(map(str, t)) for t in out]


with tempfile.TemporaryDirectory() as d:
    program, file = Path(d) / "light_prices", Path(d) / "light.txt"
    subprocess.run(["g++", "-O3", "-march=native", "-fopenmp", "-o", str(program), str(ROOT / "solvers" / "light_prices.cpp")], check=True)
    square = lambda x: [" ".join(str(x.get((a, b), x[0, b])) for b in phases) for a in phases]
    file.write_text("\n".join([f"{len(phases)} {T} {len(groups)}", *square(clear), *square(short), *(f"{g['lanes']} " + " ".join(str(int(p in g["green_in"])) for p in phases) + " " + " ".join(map(str, g["come"])) for g in groups)]) + "\n")
    known, floor, whole = int(test.about["simple"]["value"]) // STEP, 0, False
    for longest, last, keep, rounds, share in ((12, 12, 300, 0, .1), (20, 45, 4000, 2000, .5)):
        left = begin + seconds - time.time() - 5
        if left < 5 or whole:
            break
        try:
            p = subprocess.run([str(program), str(file), str(longest), str(last), str(keep), str(rounds), str(left * share), str(known), *teams()], capture_output=True, text=True, timeout=left)
            said, log = p.stdout, p.stderr
        except subprocess.TimeoutExpired as e:
            said, log = ((x or b"").decode() if isinstance(x, (bytes, type(None))) else x for x in (e.stdout, e.stderr))
        for line in said.split("\n"):
            w = line.split()
            if line.startswith("floor"):
                floor = max(floor, int(w[1]) * STEP)
            elif line.startswith("value"):
                whole = "not every" not in line
                if int(w[1]) > 0:
                    known = int(w[1])
                    rows = [tuple(map(int, x.split())) for x in said.split("value")[1].split("\n")[1:] if x]
                    while len(rows) > 1 and rows[-1][1] >= T:           # a change that reaches past the end: stay instead
                        rows.pop()
                    rows[-1] = (*rows[-1][:2], T)
                    with open(answer, "w", newline="", encoding="utf-8") as f:
                        w = csv.writer(f, lineterminator="\n")
                        w.writerow(["phase", "green_from", "green_until"])
                        w.writerows((phases[a], b * STEP, e * STEP) for a, b, e in rows)
        rounds_done = [x for x in log.split("\n") if x.startswith("round")]
        print(f"{keep} plans a node{', ' + rounds_done[-1].split(':')[0] + 's of prices' if rounds else ''}: {known * STEP} seconds of waiting; no plan is below {known * STEP if whole else floor}{', every plan covered' if whole else ''}; {time.time() - begin:.0f} s", flush=True)
