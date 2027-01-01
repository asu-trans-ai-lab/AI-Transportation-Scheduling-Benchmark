"""Gives a test's model file to a solver, turns the solution into an answer, and grades it.

    python solvers/solve_model.py TEST --with highs
    python solvers/solve_model.py TEST --with scip                      cbc, glpk, cpsat, gurobi, cplex, xpress, copt, mosek, ampl:highs
                                                                        `solvers/adapters.py` lists what to install and who needs a license

    --seconds 300     time limit
    --threads 1       threads of the solver
    --save NAME       keep the answer and a result file in `results/`, ready for a pull request
    --by "..."        who you are, for the result file

Another solver: write one function in `solvers/adapters.py`.
"""
import argparse
import csv
import math
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "solvers"), str(ROOT / "judge"), str(ROOT / "models"), str(ROOT / "tools")]
import adapters                                                                                        # noqa: E402
import bound                                                                                           # noqa: E402
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import pages                                                                                           # noqa: E402
import write                                                                                           # noqa: E402


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("test")
    a.add_argument("--with", dest="solver", default="highs")
    a.add_argument("--seconds", type=int, default=300)
    a.add_argument("--threads", type=int, default=1)
    a.add_argument("--save", metavar="NAME")
    a.add_argument("--by", default="")
    a = a.parse_args()
    try:
        test = core.Test(ROOT / "tests" / a.test)
    except core.Broken as e:
        sys.exit(str(e))
    if not write.has_model(test):
        sys.exit(f"{a.test} has no model file: it asks for numbers, not for a plan")
    model = write.file(a.test)
    start = time.time()
    try:
        values, low, status, version, prices = adapters.find(a.solver)(model, a.seconds, a.threads)
    except KeyError as e:
        sys.exit(e.args[0])
    except ImportError as e:
        sys.exit(f"{e}. The first lines of solvers/adapters.py say which package to install.")
    except Exception as e:                                               # a license, a model that is too large for it, ...
        sys.exit(f"{a.solver} stopped: {e}")
    seconds = round(time.time() - start, 1)
    if not values:
        sys.exit(f"{a.test}: {a.solver} {version} found no plan in {seconds} seconds ({status}); no plan is below {low:,.6g}")

    folder = Path(tempfile.mkdtemp())
    answer, price_file = folder / "answer.csv", folder / "prices.csv"
    with open(answer, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([c["name"] for c in test.about["answer"]["columns"]])
        w.writerows(write.answer(test, values))
    g = kinds.grade(test, answer)
    print(f"{a.test}: {a.solver} {version}, {status}, {seconds} s, {a.threads} thread(s)")
    print(f"  value (graded again)      {g['value']:,}" if g["legal"] else f"  not legal: {g['reason']}")
    print(f"  lower bound of the solver {low:,.6f}".rstrip("0").rstrip("."))
    if test.about["judge"] == "crew_days":
        print("  this lower bound holds for the days in the file only, not for all legal days: it is not stored")
        low = -math.inf
    if write.caution(test, values):
        print(f"  careful: {write.caution(test, values)}")
    checked, prices = None, prices() if prices else None
    if prices:
        with open(price_file, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("row", "price"))
            w.writerows((k, f"{v:.9g}") for k, v in prices.items() if abs(v) > 1e-9)
        checked = bound.check(model, price_file)
        print(f"  lower bound anybody can check, from the prices of the rows {checked['lower_bound']:,}")
    if a.save and g["legal"]:
        pages.save(test, a.save, answer, g["value"], dict(by=a.by, kind="solver", method="the model file", program=a.solver, program_version=version, code="solvers/solve_model.py", seconds=seconds, threads=a.threads,
                                                          ended=status, lower_bound=round(low, 6) if math.isfinite(low) else None), price_file if checked else None)


if __name__ == "__main__":
    main()
