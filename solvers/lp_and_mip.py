"""The least that every model should show: its linear program, then a short search with whole numbers. HiGHS, open source, 1 thread.

    python solvers/lp_and_mip.py                    all tests, 60 seconds each; writes results/lp_and_mip.csv
    python solvers/lp_and_mip.py TEST --seconds 10  1 test, only shown
"""
import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "solvers"), str(ROOT / "judge"), str(ROOT / "models")]
import adapters                                                                                        # noqa: E402
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import write                                                                                           # noqa: E402

HEAD = ("test", "linear_program", "linear_seconds", "plan", "plan_seconds", "lower_bound", "ended", "best_known")


def linear(model):
    """value of the linear program and the seconds for it"""
    import highspy
    h = highspy.Highs()
    for k, v in dict(output_flag=False, threads=1, solve_relaxation=True, solver="ipm").items():
        h.setOptionValue(k, v)
    h.readModel(str(model))
    start = time.time()
    h.run()
    return h.getInfo().objective_function_value, time.time() - start


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("test", nargs="?")
    a.add_argument("--seconds", type=int, default=60)
    a = a.parse_args()
    best = {t["name"]: t["best"] for t in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"]}
    out = []
    for t in core.tests().values():
        if not write.has_model(t) or a.test not in (None, t.name):
            continue
        model = write.file(t.name)
        lp, s = linear(model)
        start = time.time()
        values, low, status, _, _ = adapters.highs(model, a.seconds, 1)
        used, value = time.time() - start, None
        if values:
            file = ROOT / f".{t.name}.csv"
            try:
                with open(file, "w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow([c["name"] for c in t.about["answer"]["columns"]])
                    w.writerows(write.answer(t, values))
                value = kinds.grade(t, file)["value"]                   # counted by the judge
            finally:
                file.unlink()
        low = max(low, lp)                                               # both are lower bounds; the search may be stopped before it knows as much
        out.append((t.name, round(lp, 3), round(s, 1), value, round(used, 1), round(low, 3) if math.isfinite(low) else None, status, best.get(t.name)))
        print(", ".join(f"{h} {v:,}" if isinstance(v, (int, float)) else f"{h} {v}" for h, v in zip(HEAD, out[-1])), flush=True)
    if not a.test:
        with open(ROOT / "results" / "lp_and_mip.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(HEAD)
            w.writerows(out)


if __name__ == "__main__":
    main()
