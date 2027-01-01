"""AI Transportation Scheduling Benchmark. Python 3.10 or later, no packages.

    python grade.py list                                   the tests
    python grade.py simple                                 grade the example answer of every test: does it work here?
    python grade.py TEST answer.csv                        grade 1 answer; add --json for a machine
    python grade.py solver my_program.py [TEST ...]        run your program on the tests and grade it (--seconds 300)
    python grade.py solver my_program.py TEST --days 20 --seed 1       the same on 20 new days, for methods that learn
    python grade.py from-model TEST solution.sol           turn a solution of the model file into an answer and grade it
    python grade.py bound TEST evidence                    check a lower bound: prices of rows or minutes (.csv), or a proof by cases (.json.gz)
    python grade.py json TEST                              the whole test in 1 JSON text, tables included
    python grade.py save TEST answer.csv NAME key=value .. your result as files in results/, ready for a pull request
    python grade.py city my_feed.zip my-city               any timetable in GTFS form becomes a test: how few vehicles? (tools/city.py)
    python grade.py crews my_feed.zip my-railway           the same for train crews: how few, if everybody is home again in time? (tools/crews.py)
    python grade.py week my_feed.zip                       how few train sets does a whole railway need, week after week? (tools/week.py)
    python grade.py replay TEST answer.csv                 what happens: every train, queue, car and driver, event by event
    python grade.py late TEST answer.csv                   how does this plan stand late trains, buses or planes? (tools/late.py)
    python grade.py again RESULT answer.csv by="Name"      you ran a stored result again: your name and your value go into its file
    python grade.py paper DOI key=value ..                 add a paper to the list of papers (tools/papers.py)
    python grade.py twin TEST                              the same model with a limit just below the best value: no plan exists, for solvers to prove
    python grade.py find 401 | T05 | F | "path"            tests by the beginning of their number, their category or their kind of model
    python grade.py near 37.80 -122.27 [LEVEL]             tests in the same S2 cell (level 9 is about 20 km wide, 13 about 1 km)
    python grade.py copy TEST NEW_NAME [number=value ...]  your own test: a copy with other numbers

    python grade.py build                                  write the pages, the catalog and the table of results again
    python grade.py check                                  check everything here; the same check runs on every pull request

Your program is called as   python my_program.py TEST_FOLDER ANSWER.csv SECONDS
It may also write its lower bound next to the answer: prices.csv or proof.json.gz. Then both sides are graded.
"""
import argparse
import csv
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE / "judge"), str(HERE / "models"), str(HERE / "tools")]
import address                                                                                         # noqa: E402
import bound                                                                                           # noqa: E402
import core                                                                                            # noqa: E402
import crews                                                                                           # noqa: E402
import days                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import late                                                                                            # noqa: E402
import city                                                                                            # noqa: E402
import pages                                                                                           # noqa: E402
import papers                                                                                          # noqa: E402
import replay                                                                                          # noqa: E402
import s2                                                                                              # noqa: E402
import week                                                                                            # noqa: E402
import write                                                                                           # noqa: E402


def number(x):
    return "-" if x is None else f"{x:,}"


def floor(test):
    """the best lower bound that is known for this version of the test, and who says so"""
    try:
        c = next(c for c in json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))["tests"] if c["name"] == test.name and c["version"] == test.about["version"])
    except (StopIteration, OSError):
        return None, ""
    a, b = c["lower_bound_checked"], c["lower_bound_reported"]
    return (b, "a solver says so") if b is not None and (a is None or b > a + 1e-6 * abs(b)) else (a, "proven")


def show(test, g):
    if not g["legal"]:
        print(f"{test.name:<32} not legal: {g['reason']}", flush=True)
        return
    if "lower_bound" in g:
        print(f"{test.name:<32} {number(g['value'])}   lower bound {number(g['lower_bound'])}   {gap(g):.2%} between them", flush=True)
        return
    if "bound_reason" in g:
        print(f"{test.name:<32} the prices are not accepted: {g['bound_reason']}", flush=True)
    v, s = g["value"], test.about["simple"]["value"]
    low, who = floor(test)
    far = "" if not low or not v else f"; the best possible is at most {max(0, v - low) / v:.2%} below ({number(low)}, {who})" if v > low * (1 + 1e-6) else f"; the best possible ({who})"
    side = "" if s is None else "same as the example answer" if v == s else f"{abs(v - s) / s:.2%} {'below' if v < s else 'above'} the example answer" if s else ""
    print(f"{test.name:<32} {number(v)}   {side}{far}   ({', '.join(f'{k} {number(x)}' for k, x in g['parts'].items())})", flush=True)


def gap(g):
    """between a program's own value and its own lower bound; 100% is the value. No best answer is needed to know it"""
    return float(g["value"] - g["lower_bound"]) / float(g["value"]) if g["value"] else 0.0


def run(program, test, seconds, keep):
    """a program gets a copy of the test folder and writes its answer, and if it likes prices.csv or proof.json.gz next to it"""
    with tempfile.TemporaryDirectory() as d:
        case, answer = Path(d) / test.name, Path(d) / "answer.csv"
        shutil.copytree(test.folder, case, ignore=shutil.ignore_patterns("index.html", "__pycache__"))
        try:
            said = ""
            p = subprocess.run([sys.executable, str(Path(program).resolve()), str(case), str(answer), str(seconds)], cwd=d, timeout=seconds + 15, capture_output=True, text=True)
            said = p.stdout
            if p.returncode:
                print(f"{test.name:<32} the program stopped: {(p.stderr.strip().splitlines() or ['no message'])[-1]}")
        except subprocess.TimeoutExpired:
            print(f"{test.name:<32} stopped after {seconds + 15} seconds")
        g = kinds.grade(test, answer)
        for file in ("prices.csv", "proof.json.gz"):
            if g["legal"] and (Path(d) / file).exists():
                try:
                    g["lower_bound"] = bound.evidence(test, write.file(test.name), Path(d) / file)["lower_bound"]
                except core.Broken as e:
                    g["bound_reason"] = str(e)
        if keep and answer.exists():
            Path(keep).mkdir(parents=True, exist_ok=True)
            shutil.copy(answer, Path(keep) / f"{test.name}.csv")
            for file in ("prices.csv", "proof.json.gz"):
                if (Path(d) / file).exists():
                    shutil.copy(Path(d) / file, Path(keep) / f"{test.name}.{file}")
            if said.strip():
                (Path(keep) / f"{test.name}.txt").write_text(said, encoding="utf-8")
        return g


def solution(path, columns):
    """lines of `column value`, as Gurobi, COPT, HiGHS, SCIP and MIPLIB write them -> dict; a column counts the first time (HiGHS lists prices later)"""
    values = {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        w = line.split()
        if len(w) >= 2 and w[0] in columns and w[0] not in values and core.NUMBER.fullmatch(w[1]):
            values[w[0]] = float(w[1])
    return values


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage="python grade.py COMMAND ...")
    a.add_argument("words", nargs="*")
    a.add_argument("--seconds", type=int, default=300)
    a.add_argument("--json", action="store_true")
    a.add_argument("--days", type=int, default=0, help="new days instead of the public one")
    a.add_argument("--seed", type=int, default=1, help="the first of these days")
    a.add_argument("--keep", metavar="FOLDER", help="keep the answers, the proofs and the words of the program here")
    a = a.parse_args([" " + x if x[:1] == "-" and core.NUMBER.fullmatch(x) else x for x in sys.argv[1:]])           # a longitude below 0 is no option
    a.words = [x.strip() for x in a.words]
    if not a.words:
        return print(__doc__)
    command, *rest = a.words
    if command == "check":
        sys.exit(pages.check())
    try:
        tests = core.tests()
    except (ValueError, KeyError, core.Broken) as e:
        sys.exit(f"a test.json cannot be read ({e}); `python grade.py check` says which one")

    def test(name):
        if name not in tests:
            sys.exit(f"there is no test {name}; `python grade.py list` shows them")
        return tests[name]

    if command == "list":
        for t in tests.values():
            print(f"{t.about['number']:<18} {t.name:<32} {t.about['question']}  [{t.about['size']}]")
    elif command == "simple":
        for t in tests.values():
            show(t, kinds.grade(t, t.folder / t.about["simple"]["file"]))
    elif command == "solver" and len(rest) == 2 and a.days:
        t, results = test(rest[1]), []
        with tempfile.TemporaryDirectory() as d:
            for seed in range(a.seed, a.seed + a.days):
                day = days.new_day(t, seed, Path(d) / str(seed))
                g = run(rest[0], day, a.seconds, None)
                results.append({**g, "seed": seed})
                if not a.json:
                    print(f"day {seed}: " + (f"{number(g['value'])}" + (f", lower bound {number(g['lower_bound'])}, {gap(g):.2%} between them" if "lower_bound" in g else "") if g["legal"] else f"not legal: {g['reason']}"), flush=True)
        good = [g for g in results if g["legal"]]
        print(json.dumps(results, indent=1) if a.json else f"{len(good)} of {a.days} days legal; mean value {number(round(sum(g['value'] for g in good) / max(1, len(good)), 2))}" + (f"; mean gap {sum(map(gap, good)) / len(good):.2%}, largest {max(map(gap, good)):.2%}" if good and all("lower_bound" in g for g in good) else ""))
    elif command == "solver" and rest:
        results = []
        for t in ([test(n) for n in rest[1:]] or tests.values()):
            results.append(run(rest[0], t, a.seconds, a.keep))
            None if a.json else show(t, results[-1])
        if a.json:
            print(json.dumps(results, indent=1))
    elif command == "from-model" and len(rest) == 2:
        t = test(rest[0])
        if not write.has_model(t):
            sys.exit(f"{t.name} has no model file")
        values = solution(rest[1], bound.read(write.file(t.name))[1])
        if not values:
            sys.exit(f"{rest[1]} has no line with a column of the model and its value")
        try:
            rows = write.answer(t, values)
        except (IndexError, KeyError, ValueError):
            sys.exit(f"{rest[1]} is not a whole solution of the model")
        out = Path(rest[1]).with_suffix(".answer.csv")
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow([c["name"] for c in t.about["answer"]["columns"]])
            w.writerows(rows)
        show(t, kinds.grade(t, out))
        print("written:", out)
    elif command == "bound" and len(rest) == 2:
        t = test(rest[0])
        try:
            r = bound.evidence(t, write.file(t.name), rest[1])
        except (core.Broken, OSError) as e:
            sys.exit(f"not accepted: {e}")
        print(json.dumps(r) if a.json else f"{t.name}: no plan is below {number(r['lower_bound'])}   ({', '.join(f'{k} {number(v) if not isinstance(v, str) else v}' for k, v in r.items() if k != 'lower_bound')})")
    elif command == "json" and len(rest) == 1:
        t = test(rest[0])
        whole = {**t.about, "tables": [{**s, "data": [[None if v is None else core.plain(v) if s["columns"][k]["type"] != "text" else v for k, v in enumerate(r.values())] for r in t.table(s["file"])]} for s in t.about["tables"]]}
        print(json.dumps(whole, ensure_ascii=False))
    elif command == "save" and len(rest) >= 3:
        t = test(rest[0])
        g = kinds.grade(t, rest[1])
        if not g["legal"]:
            sys.exit(f"not legal: {g['reason']}")
        extra = dict(x.split("=", 1) for x in rest[3:])
        proof = extra.pop("proof", None)
        if proof:
            try:
                print("lower bound of the proof:", number(bound.evidence(t, write.file(t.name), proof)["lower_bound"]))
            except (core.Broken, OSError) as e:
                sys.exit(f"the proof is not accepted: {e}")
        pages.save(t, rest[2], rest[1], g["value"], {k: json.loads(v) if k in ("seconds", "threads", "lower_bound", "tries", "saw_simple_answer", "cpu_mark") else v for k, v in extra.items()}, proof)
    elif command == "city" and len(rest) >= 2:
        t, _ = city.make(rest[0], rest[1], **dict(x.split("=", 1) for x in rest[2:]))
        pages.finish(t)
        try:
            sys.path.insert(0, str(HERE / "solvers"))
            import adapters
            values, low, status, _, _ = adapters.highs(write.file(t.name), a.seconds, 1)
        except ImportError:
            return print("  for the best plan: pip install highspy, then python solvers/solve_model.py", t.name)
        if values:
            out = t.folder / "best.csv"
            core.save(out, [c["name"] for c in t.about["answer"]["columns"]], write.answer(t, values))
            g = kinds.grade(t, out)
            print(f"  best plan found: {', '.join(f'{number(x)} {k}' for k, x in g['parts'].items())}; value {number(g['value'])}, lower bound {number(round(low, 2))} ({status}); it is in tests/{t.name}/best.csv")
    elif command == "crews" and len(rest) >= 2:
        t = crews.make(rest[0], rest[1], **dict(x.split("=", 1) for x in rest[2:]))
        pages.finish(t)
        out = t.folder / "best.csv"
        try:
            import highspy                                                                             # noqa: F401
        except ImportError:
            return print(f"  for the best plan: pip install highspy, then python grade.py solver solvers/crew_days.py {t.name}")
        p = subprocess.run([sys.executable, str(HERE / "solvers" / "crew_days.py"), str(t.folder), str(out), str(a.seconds)], capture_output=True, text=True)
        if not out.exists():
            return print(f"  no plan: {(p.stderr.strip().splitlines() or ['no message'])[-1]}")
        g, low = kinds.grade(t, out), bound.evidence(t, None, out.with_name("prices.csv"))["lower_bound"]
        with open(out.with_name("days.csv"), "rb") as f, open(HERE / "models" / f"{t.name}.days.csv.gz", "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as z:
            z.write(f.read())                                            # the days it made are the columns of the model file
        out.with_name("days.csv").unlink()
        pages.finish(t)
        print(f"  whole days as columns: {', '.join(f'{number(x)} {k}' for k, x in g['parts'].items())}; no plan has fewer than {number(low)} crews; it is in tests/{t.name}/best.csv")
    elif command == "week" and rest:
        week.main(rest[0], **dict(x.split("=", 1) for x in rest[1:]))
    elif command == "replay" and len(rest) == 2:
        t = test(rest[0])
        if t.about["judge"] not in replay.EVENTS:
            sys.exit(f"{t.name} asks for numbers, not for a plan")
        g = kinds.grade(t, rest[1])
        if not g["legal"]:
            sys.exit(f"not legal: {g['reason']}")
        out = Path(rest[1]).with_suffix(".replay.csv")
        lines = replay.events(t, rest[1])
        core.save(out, ("time", "who", "where", "what"), lines)
        print(f"{len(lines):,} events, for example:", *(" | ".join(map(str, x)) for x in lines[:3]), f"written: {out}", sep="\n")
    elif command == "late" and len(rest) >= 2:
        t = test(rest[0])
        g = kinds.grade(t, rest[1])
        if not g["legal"]:
            sys.exit(f"not legal: {g['reason']}")
        try:
            r = late.late(t, rest[1], **dict(x.split("=", 1) for x in rest[2:]))
        except (core.Broken, TypeError, ValueError) as e:
            sys.exit(str(e))
        print(json.dumps(r) if a.json else f"{t.name}, value {number(g['value'])}: " + "; ".join(f"{k}: {'-' if v is None else v}" for k, v in r.items()))
    elif command == "again" and len(rest) >= 3:
        pages.again(rest[0], rest[1], dict(x.split("=", 1) for x in rest[2:]))
    elif command == "paper" and len(rest) >= 2:
        papers.add(rest[0], dict(x.split("=", 1) for x in rest[1:]))
        pages.build()
    elif command == "twin" and len(rest) == 1:
        t = test(rest[0])
        low, who = floor(t)
        if low is None or not write.has_model(t):
            sys.exit(f"{t.name} has no model or no lower bound yet")
        print("written:", write.twin(t, low))
    elif command == "find" and rest:
        for t in tests.values():
            if address.fits(t.about, rest):
                print(f"{t.about['number']:<18} {t.name:<32} {t.about['question']}")
    elif command == "near" and len(rest) in (2, 3):
        level = int(rest[2]) if len(rest) > 2 else 9
        here = s2.cell(float(rest[0]), float(rest[1]), level)
        print(f"S2 cell {s2.token(here)}, level {level}")
        for t in tests.values():
            found = [q["name"] for q in t.about["places"] if s2.parent(s2.from_token(q["s2"]), level) == here]
            if found:
                print(f"{t.name:<32} {', '.join(found)}")
    elif command == "copy" and len(rest) >= 2:
        pages.copy(test(rest[0]), rest[1], dict(x.split("=", 1) for x in rest[2:]))
    elif command == "build":
        pages.build()
    elif command in tests and len(rest) == 1:
        g = kinds.grade(tests[command], rest[0])
        print(json.dumps(g)) if a.json else show(tests[command], g)
        sys.exit(0 if g["legal"] else 1)
    else:
        sys.exit(f"this is no command, or something is missing in it: {' '.join(a.words)}\n`python grade.py` alone shows all commands, `python grade.py list` all tests")


if __name__ == "__main__":
    main()
