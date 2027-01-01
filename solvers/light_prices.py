"""A traffic light: the strongest lower bound that we have, and the walk that uses it. Needs g++ on Linux or macOS and up to 8 GB of memory.

    python grade.py solver solvers/light_prices.py road-17-control-rural-southern --seconds 1800

First a quick walk through the phase-time network finds a good plan. Then the lane groups are split into teams of three, and prices for every step and
phase make the teams agree on one plan as far as they can: the lower bound goes up with every round. At last a walk that uses this bound. The last line says
what is proven. The C++ program light_prices.cpp explains how it works.
"""
import csv
import math
import os
import random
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


def queues(rows):
    """the longest queue of each lane group in a plan; the same walk as in the judge"""
    q, most = [0] * len(groups), [0] * len(groups)
    for u in range(T):
        k = max((i for i, r in enumerate(rows) if r[1] <= u), default=0)
        now, later = rows[k][0], rows[k + 1][0] if k + 1 < len(rows) else None
        for i, g in enumerate(groups):
            go = phases[now] in g["green_in"] and (u < rows[k][2] or later is not None and phases[later] in g["green_in"])
            q[i] += g["come"][u]
            q[i] -= min(q[i], g["lanes"]) if go else 0
            most[i] = max(most[i], q[i])
    return most


def split(cap, pick):
    """lane groups into teams of up to three, at random, but no team with more than 40,000 states of its queues"""
    left, out = [g for g in range(len(groups)) if groups[g]["cars"]], []
    pick.shuffle(left)
    left.sort(key=lambda g: -cap[g] + pick.random() * 25)
    while left:
        team = [left.pop(0)]
        for g in left[:]:
            if len(team) < 3 and math.prod(cap[x] + 1 for x in (*team, g)) <= 40000:
                team.append(g)
                left.remove(g)
        out.append(",".join(map(str, sorted(team, key=lambda g: -cap[g]))))
    return out


with tempfile.TemporaryDirectory() as d:
    program, file = Path(d) / "light_prices", Path(d) / "light.txt"
    subprocess.run(["g++", "-O3", "-march=native", "-fopenmp", "-o", str(program), str(ROOT / "solvers" / "light_prices.cpp")], check=True)
    square = lambda x: [" ".join(str(x.get((a, b), x[0, b])) for b in phases) for a in phases]
    file.write_text("\n".join([f"{len(phases)} {T} {len(groups)}", *square(clear), *square(short), *(f"{g['lanes']} " + " ".join(str(int(p in g["green_in"])) for p in phases) + " " + " ".join(map(str, g["come"])) for g in groups)]) + "\n")
    def start(cap, keep, rounds, share, known, teams, env=None):
        """-> (floor, value, every plan covered?, rows, the last words of the program)"""
        left = begin + seconds - time.time() - 5
        try:
            p = subprocess.run([str(program), str(file), ",".join(map(str, cap)), str(keep), str(rounds), str(max(1, left * share)), str(known), *teams], capture_output=True, text=True, timeout=max(1, left), env={**os.environ, **(env or {})})
            said, log = p.stdout, p.stderr
        except subprocess.TimeoutExpired as e:
            said, log = ((x or b"").decode() if isinstance(x, (bytes, type(None))) else x for x in (e.stdout, e.stderr))
        floor = max([int(x.split()[1]) for x in said.split("\n") if x.startswith("floor")], default=0)
        value = [x for x in said.split("\n") if x.startswith("value")]
        rows = [tuple(map(int, x.split())) for x in said.split("value")[1].split("\n")[1:] if x] if value else []
        return floor, int(value[0].split()[1]) if value else -1, bool(value) and "not every" not in value[0], rows, log

    def write(rows):
        rows = rows[:]
        while len(rows) > 1 and rows[-1][1] >= T:                       # a change that reaches past the end: stay instead
            rows.pop()
        rows[-1] = (*rows[-1][:2], T)
        with open(answer, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["phase", "green_from", "green_until"])
            w.writerows((phases[a], b * STEP, e * STEP) for a, b, e in rows)

    pick, known = random.Random(1), int(test.about["simple"]["value"]) // STEP
    cap = [min(12, g["cars"]) for g in groups]
    floor, value, whole, best, _ = start(cap, 300, 0, .1, known, split(cap, pick))
    if value > 0:
        known = value
        write(best)
    print(f"quick walk: {known * STEP} seconds of waiting; no plan is below {(known if whole else floor) * STEP}{', every plan covered' if whole else ''}; {time.time() - begin:.0f} s", flush=True)
    if not whole and best:
        cap = [min(g["cars"], int(1.15 * q) + 4) for g, q in zip(groups, queues(best))]
        tries = {}
        while len(tries) < 40 and time.time() - begin < .12 * seconds:     # teams whose floor is high before there are any prices
            teams = split(cap, pick)
            tries[" ".join(teams)] = start(cap, 1, 0, .1, known, teams, {"ROOT": "1"})[0]
        teams = max(tries, key=tries.get).split(" ")
        low, value, whole, rows, log = start(cap, 4000, 100000, .6, known, teams)
        floor = max(floor, low)
        if value > 0 and rows:
            known = value
            write(rows)
        rounds = [x for x in log.split("\n") if x.startswith("round")]
        print(f"teams {' '.join(teams)}, {rounds[-1].split(':')[0].split()[1] if rounds else 0} rounds of prices: {known * STEP} seconds of waiting; no plan is below {(known if whole else floor) * STEP}{', every plan covered' if whole else ''}; {time.time() - begin:.0f} s", flush=True)
