"""One command for everything: grade all stored plans and proofs again, solve every test again with the open programs, compare, and write 1 page.

    python replicate.py --install          first installs the open solvers (requirements.txt), then all of it; about an hour
    python replicate.py --quick            no packages: all stored plans, lower bounds and proofs are counted again; 1 minute
    python replicate.py --seconds 10       shorter runs
    python replicate.py --only bus         only the tests with this in their name
    python replicate.py --with highs scip  only these programs

Without a computer: the button "Run workflow" on the page Actions of your fork, or `replicate.ipynb` in Google Colab.

What comes out is in the folder `replicated`: README.md (the page), table.csv (every run) and the plans. It never changes anything else here.
Every program gets the same: 1 thread, the same seconds, the same file. All values are counted by the judge, never taken from the program.
"""
import argparse
import csv
import importlib.util
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "judge"), str(ROOT / "models"), str(ROOT / "tools"), str(ROOT / "solvers")]
import bound                                                                                           # noqa: E402
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import pages                                                                                           # noqa: E402
import write                                                                                           # noqa: E402

NEEDS = dict(highs="highspy", scip="pyscipopt", cbc="cbcbox", glpk="swiglpk", cpsat="ortools")
OWN = {"heuristic": "heuristic.py", "phase-time walk": "phase_time_walk_fast.py", "whole days": "driver_days.py", "crew days": "crew_days.py", "crowded line": "crowded_line.py"}
ONLY = {"phase-time walk": "signal", "whole days": "driver_days", "crew days": "crew_days", "crowded line": "crowded_line"}                       # made for one kind of test
HEAD = ("test", "program", "version", "plan", "lower_bound", "gap", "seconds", "ended", "best_known", "above_best")


def one(name, program, seconds, out):
    """a solver on one model, in a process of its own: if it falls over, the rest goes on"""
    import adapters
    t, start = core.Test(ROOT / "tests" / name), time.time()
    values, low, status, version, _ = adapters.find(program)(write.file(name), seconds, 1)
    used = time.time() - start
    if values:
        core.save(out, [c["name"] for c in t.about["answer"]["columns"]], write.answer(t, values))
    print(json.dumps(dict(low=low if math.isfinite(low) else None, status=status, version=version, seconds=used)))


def run(t, program, seconds, folder):
    """-> dict for one row of the table"""
    out = folder / "plans" / f"{t.name}--{program.replace(' ', '-')}.csv"
    out.unlink(missing_ok=True)
    own, start = program in OWN, time.time()
    call = [sys.executable, str(ROOT / "solvers" / OWN[program]), str(t.folder), str(out), str(seconds)] if own else [sys.executable, __file__, "--one", t.name, program, str(seconds), str(out)]
    said = {}
    try:
        p = subprocess.run(call, capture_output=True, text=True, timeout=2 * seconds + 120, env={**os.environ, "OMP_NUM_THREADS": "1"})
        status = "done" if own and p.returncode == 0 else f"stopped with an error: {(p.stderr.strip().splitlines() or ['no message'])[-1][:120]}" if p.returncode else ""
        if not own and p.returncode == 0:
            said = json.loads(p.stdout.strip().splitlines()[-1])
        elif own and "no plan is below" in p.stdout:                     # the walk says what it has proven
            said = dict(low=float(p.stdout.split("no plan is below")[-1].split(";")[0]), status="done", version="1")
        prices = out.with_name("prices.csv")
        if own and prices.exists():                                      # its lower bound counts only as far as the judge can prove it
            said = dict(low=bound.evidence(t, write.file(t.name), prices)["lower_bound"], status="done", version="1")
            prices.unlink()
    except subprocess.TimeoutExpired:
        status = "did not stop in time"
    used = said.get("seconds", time.time() - start)
    row = dict(test=t.name, program=program, version=said.get("version", "1" if own else ""), plan=None, lower_bound=said.get("low"), gap=None, seconds=round(used, 1), ended=said.get("status", status))
    if out.exists():
        g = kinds.grade(t, out)
        row["plan"] = g["value"] if g["legal"] else None
        row["ended"] += "" if g["legal"] else f"; not legal: {g['reason']}"
    if t.about["judge"] == "crew_days" and not own and row["lower_bound"] is not None:
        row["lower_bound"], row["ended"] = None, row["ended"] + "; best among the days in the file, which are not all legal days"
    if row["plan"] and row["lower_bound"] is not None:
        row["gap"] = max(0.0, (row["plan"] - row["lower_bound"]) / row["plan"])
    return row


def again():
    """everything that is stored is counted again -> lines of text, all good?"""
    tests, rs = core.tests(), pages.results()
    wrong = []
    for p, r in rs:
        t = tests[r["test"]]
        g = kinds.grade(t, ROOT / "results" / r["answer"])
        if r["test_version"] == t.about["version"] and (not g["legal"] or abs(g["value"] - r["value"]) > 1e-6 * max(1, abs(r["value"]))):
            wrong.append(f"{p.name}: the file says {r['value']}, the judge says {g['value'] if g['legal'] else g['reason']}")
    start = time.time()
    bounds = {p.name: b for p, r in rs if (b := pages.checked_bound(r)) is not None}
    cat = {c["name"]: c for c in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"]}
    for name, c in cat.items():
        now = pages.standing(tests[name], rs, {p.name: bounds.get(p.name) for p, _ in rs})
        if (now["best"], now["status"]) != (c["best"], c["status"]):
            wrong.append(f"{name}: the catalog says {c['best']}, {c['status']}; counted again: {now['best']}, {now['status']}")
    return [f"{len(rs)} stored plans graded again, {len(bounds)} proofs of lower bounds counted again ({time.time() - start:.0f} s): " + ("every value is the same." if not wrong else f"{len(wrong)} differ."), *wrong], not wrong


def show(rows, seconds, first):
    """the page"""
    programs, tests = list(dict.fromkeys(r["program"] for r in rows)), list(dict.fromkeys(r["test"] for r in rows))
    at = {(r["test"], r["program"]): r for r in rows}
    versions = {r["program"]: r["version"] for r in rows if r["version"]}

    def cell(r):
        if r is None:
            return ""
        if r["plan"] is None:
            return f"no plan, {r['seconds']:.0f} s"
        best = r["above_best"] is not None and r["above_best"] < 1e-6
        value = f"{r['plan']:,.6g}" if r["plan"] < 1e6 else f"{r['plan'] / 1e6:,.2f} million"
        g = r["gap"]
        gap = "no floor" if g is None else "closed" if g < 1e-6 else "gap over 100%" if g > 1 else f"gap {g:.0%}" if g >= .1 else f"gap {g:.2%}"
        return f"{f'**{value}**' if best else value}, {gap}, {r['seconds']:.0f} s"
    table = pages.grid(("Test", "Best known", *(f"{p} {versions.get(p, '')}".strip() for p in programs)),
                       [(f"[{t}](../tests/{t})", pages.num(next(r["best_known"] for r in rows if r["test"] == t)), *(cell(at.get((t, p))) for p in programs)) for t in tests])

    def summary(p):
        mine = [r for r in rows if r["program"] == p]
        far = [min(1.0, r["above_best"] / (1 + r["above_best"])) if r["above_best"] is not None else 1.0 for r in mine]
        return (p, f"{sum(r['plan'] is not None for r in mine)} of {len(mine)}", sum(r["above_best"] is not None and r["above_best"] < 1e-6 for r in mine), sum(r["gap"] is not None and r["gap"] < 1e-6 for r in mine), f"{sum(far) / len(far):.1%}", f"{sum(r['seconds'] for r in mine):,.0f}")
    sums = pages.grid(("Program", "Tests with a plan", "Best known value reached", "Closed: plan and floor meet", "Mean distance to the best known value", "Seconds in all"), [summary(p) for p in programs])
    return (f"# Every open program on every test, {seconds} seconds and 1 thread each\n\n" + "\n".join(first and [*first, ""] or []) + f"""
Machine: {pages.machine()}, Python {platform.python_version()}. Written by `python replicate.py --seconds {seconds}`; run it yourself.

Smaller is better. **Bold**: the best known value. *Gap*: (plan - the program's own lower bound) / plan. *Closed*: the two meet, so the program has proven its plan. *No floor*: the program gives no lower bound, or none yet. A plan counts only if the judge finds it legal.

{table}
{sums}
*Mean distance*: (plan - best known value) / plan, and 100% for a test without a plan.

**This is no ranking of solvers.** A few tests, one short time limit and one thread say little about a solver in general: OR-Tools CP-SAT, for example, is made for many threads. It says which of these tests are easy, which are hard, and for whom.
""")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--install", action="store_true")
    a.add_argument("--quick", action="store_true")
    a.add_argument("--seconds", type=int, default=60)
    a.add_argument("--only", default="")
    a.add_argument("--with", dest="programs", nargs="+", default=[*NEEDS, *OWN], metavar="PROGRAM")
    a.add_argument("--out", type=Path, default=ROOT / "replicated")
    a.add_argument("--one", nargs=4, help=argparse.SUPPRESS)
    a = a.parse_args()
    if a.one:
        return one(a.one[0], a.one[1], int(a.one[2]), a.one[3])
    if a.install:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
        importlib.invalidate_caches()
    first, good = again()
    print("\n".join(first), flush=True)
    if a.quick:
        sys.exit(not good)
    (a.out / "plans").mkdir(parents=True, exist_ok=True)
    best = {c["name"]: c["best"] for c in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"]}
    missing = [p for p in a.programs if p in NEEDS and not importlib.util.find_spec(NEEDS[p])]
    if missing:
        print(f"left out, not installed: {', '.join(missing)}; python replicate.py --install brings them")
    rows = []
    for t in core.tests().values():
        if a.only not in t.name or not write.has_model(t):
            continue
        for p in a.programs:
            if p in missing or t.about["judge"] != ONLY.get(p, t.about["judge"]):
                continue
            r = run(t, p, a.seconds, a.out)
            b = r["best_known"] = best.get(t.name)
            if b is not None and r["lower_bound"] is not None and r["lower_bound"] > b + 1e-5 * abs(b):
                r["lower_bound"], r["gap"], r["ended"] = None, None, r["ended"] + f"; its lower bound cannot be right: a plan of {b:,} is stored"
            r["above_best"] = (r["plan"] - b) / b if r["plan"] is not None and b else None
            rows.append(r)
            news = " BETTER than the best known value!" if r["above_best"] is not None and r["above_best"] < -1e-6 else ""
            print(f"{t.name:<34} {p:<16} plan {r['plan'] if r['plan'] is not None else '-':>12}  floor {'-' if r['lower_bound'] is None else round(r['lower_bound'], 1):>12}  {r['seconds']:>6} s  {r['ended']}{news}", flush=True)
            core.save(a.out / "table.csv", HEAD, [[x[k] if x[k] is not None else "" for k in HEAD] for x in rows])
    if rows:
        (a.out / "README.md").write_text(show(rows, a.seconds, first), encoding="utf-8")
        print("written:", a.out / "README.md")
    sys.exit(not good)


if __name__ == "__main__":
    main()
