"""Judge of the AI Transportation Scheduling Benchmark. Python 3.9 or later, no packages.

    python grade.py list                                    the tests
    python grade.py simple                                  grade the simple answer of every test: does it work here?
    python grade.py TEST answer.csv                         grade 1 answer
    python grade.py solver my_solver.py [TEST ...]          run a program on the tests, then grade it

    --seconds 300     time for each test, for "solver"
    --out FILE.csv    also write the results to a table

A program is called as   python my_solver.py TEST_FOLDER ANSWER.csv SECONDS
It gets a copy of the test folder without the judge, and writes its answer.
"""
import csv
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "tests").glob("*/test.json"))}


def grade(name, path):
    """-> (value or None, note)"""
    f = HERE / "tests" / name / "grade.py"
    spec = importlib.util.spec_from_file_location("judge_" + name.replace("-", "_"), f)
    judge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(judge)
    try:
        return judge.grade(str(path))
    except FileNotFoundError:
        return None, "no answer"
    except Exception as e:                                   # a file that cannot be read as an answer
        return None, "cannot be read: %s: %s" % (type(e).__name__, e)


def show(name, path, table):
    value, note = grade(name, path)
    simple = TESTS[name]["simple"]
    if value is None:
        print("%-32s not legal: %s" % (name, note), flush=True)
        table.append((name, "", simple, TESTS[name]["unit"], note))
    else:
        gain = "same as the simple answer" if abs(value - simple) <= 1e-6 * max(1, abs(simple)) else "%.2f%% %s the simple answer" % (100 * abs(value / simple - 1), "below" if value < simple else "above")
        print("%-32s %s   %s   (%s)" % (name, "{:,.10g}".format(value), gain, note), flush=True)
        table.append((name, value, simple, TESTS[name]["unit"], note))
    return value


def run(solver, name, seconds, table):
    with tempfile.TemporaryDirectory() as d:
        case, answer = Path(d) / name, Path(d) / "answer.csv"
        shutil.copytree(HERE / "tests" / name, case, ignore=shutil.ignore_patterns("grade.py", "index.html", "__pycache__"))
        try:
            p = subprocess.run([sys.executable, str(Path(solver).resolve()), str(case), str(answer), str(seconds)], cwd=d, timeout=seconds + 15, capture_output=True, text=True)
            if p.returncode and not answer.exists():
                print("%-32s the program stopped: %s" % (name, (p.stderr.strip().splitlines() or ["no message"])[-1]))
        except subprocess.TimeoutExpired:
            print("%-32s stopped after %d seconds" % (name, seconds + 15))
        show(name, answer, table)


def main():
    words, seconds, out, table, it = [], 300, None, [], iter(sys.argv[1:])
    for x in it:
        if x == "--seconds":
            seconds = int(next(it))
        elif x == "--out":
            out = Path(next(it))
        else:
            words.append(x)
    if not words:
        return print(__doc__)
    if words[0] == "list":
        for n, t in TESTS.items():
            print("%-32s %s  [%s]" % (n, t["question"], t["size"]))
    elif words[0] == "simple":
        for n in TESTS:
            show(n, HERE / "tests" / n / "simple.csv", table)
    elif words[0] == "solver" and len(words) > 1:
        for n in words[2:] or TESTS:
            if n not in TESTS:
                sys.exit("no test " + n)
            run(words[1], n, seconds, table)
    elif words[0] in TESTS and len(words) == 2:
        if show(words[0], words[1], table) is None:
            sys.exit(1)
    else:
        sys.exit(__doc__)
    if out and table:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("test", "value", "simple_answer", "unit", "note"))
            w.writerows(table)
        print("written:", out)


if __name__ == "__main__":
    main()
