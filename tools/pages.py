"""Everything that is written from the JSON files: the page of each test, catalog.json, the table of results. And the check of the whole folder.

Nobody edits these pages by hand, so a page never says something else than the JSON file next to it.
"""
import csv
import datetime
import gzip
import hashlib
import io
import json
import os
import platform
import re
import shutil
import sys
import tempfile
from pathlib import Path

import address
import bound
import core
import gams_source
import kinds
import papers
import s2
import schema
import write

ROOT = core.ROOT
HOME = "Transportation+AI Lab, Arizona State University"
SAME = 1e-6                                                             # two values are the same if they differ by less than 1 part in a million


def dump(x):
    return json.dumps(x, indent=1, ensure_ascii=False) + "\n"


def num(x):
    return "-" if x is None else f"{int(x) if x == int(x) else x:,}"


def grid(head, rows):
    line = lambda r: "| " + " | ".join(str(x).replace("|", "\\|") for x in r) + " |\n"
    return line(head) + line(["---"] * len(head)) + "".join(map(line, rows))


EXAMPLE = "road-17-control-rural-us60"                                     # the one model that is stored here, as MPS and as GAMS


def stem(name):
    return write.file(name)


# ---------- pages ----------

def columns(c):
    kind = {"integer": "whole number", "number": "number", "text": "text"}
    return grid(("Column", "Type", "Unit", "What it says"), [(f"`{x['name']}`", kind[x["type"]] + (", may be empty" if x.get("empty") else ""), x.get("unit", ""), x["meaning"]) for x in c])


def page(t):
    a, d = t.about, t.about["data"]
    cells = ", ".join(f"{q['name']} `{q['s2']}`" for q in a["places"][:4]) + (f" and {len(a['places']) - 4} more in `test.json`" if len(a["places"]) > 4 else "")
    out = [f"# {a['title']}\n\n*Number {a['number']}. {a['mode'][0].upper() + a['mode'][1:]}, {a['decision']}, {a['scale']}; {a['place']}. Kind of model: {a['form']}. S2 cells: {cells}*\n\n{a['story']}\n\n## Rules\n\n" + "".join(f"- {r}\n" for r in a["rules"])]
    out.append("\n" + grid(("Number", "Value", "Unit", "What it says"), [(f"`{k}`", num(v["value"]), v["unit"], v["meaning"]) for k, v in a["numbers"].items()]))
    out.append("\n## Tables\n" + "".join(f"\n**`{s['file']}`**, {s['rows']:,} rows: {s['holds']}\n\n{columns(s['columns'])}" for s in a["tables"]))
    out.append(f"\n## Hand in\n\nA CSV file with the header `{','.join(c['name'] for c in a['answer']['columns'])}`, {a['answer']['rows']}:\n\n{columns(a['answer']['columns'])}\n")
    out.append(f"**Value (smaller is better):** {a['value']['counts']}.\n\n")
    if a["simple"]["value"] is not None:
        out.append(f"`{a['simple']['file']}` is an example. It shows the form of an answer and is no method that anybody uses. Its value is {num(a['simple']['value'])}.\n\n")
    out.append(f"```bash\npython grade.py {t.name} answer.csv\n```\n")
    if write.has_model(t):
        out.append(f"\nFor a solver: `python models/write.py {t.name}` writes this test as a model file (MPS), `python models/gams_source.py {t.name}` as complete GAMS source.\n")
    if (t.folder / "index.html").exists() and "index.html" not in d["note"]:
        out.append("\n`index.html` is a web page that draws the test and grades an answer in the browser. Download the folder and open it.\n")
    out.append(f"\n## What is real, what is not\n\n- Real: {d['real']}.\n" + "".join(f"- Chosen or made up: {x}.\n" for x in d["chosen_or_made_up"]))
    out.append("\n## Sources and terms\n\n" + "".join(f"- {s['text']}. Terms: {s['license']}" + (f", {s['url']}" if s.get("url") else "") + ".\n" for s in d["sources"]))
    if a.get("papers"):
        out.append("\n## Papers on this question\n\n" + "".join(f"- {x['text']}, [{x['doi']}](https://doi.org/{x['doi'].replace('(', '%28').replace(')', '%29')})\n" for x in a["papers"]))
    if (ROOT / "pictures" / f"{t.name}.png").exists():
        out.append(f"\n## A picture\n\n[The best stored plan as a picture](../../pictures/{t.name}.png). It shows an answer, so look at it after your own try.\n")
    out.append(f"\n{d['note']} Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.\n\nThis page is written from `test.json`.\n")
    return "".join(out)


def results():
    out = []
    for p in sorted((ROOT / "results").glob("*.json")):
        out.append((p, json.loads(p.read_text(encoding="utf-8"))))
    return out


def checked_bound(r):
    return bound.evidence(core.Test(ROOT / "tests" / r["test"]), stem(r["test"]), ROOT / "results" / r["proof"])["lower_bound"] if r.get("proof") else None


def standing(t, rs, low):
    """best value and lower bounds of one test"""
    rs = [(p, r) for p, r in rs if r["test"] == t.name and r["test_version"] == t.about["version"]]
    best = min((r["value"] for _, r in rs), default=None)
    checked = max((low[p.name] for p, _ in rs if low[p.name] is not None), default=t.about["value"].get("least_possible"))
    said = max((r["lower_bound"] for _, r in rs if r.get("lower_bound") is not None), default=None)
    near = lambda x: x is not None and best is not None and best - x <= SAME * max(1, abs(best))
    words = len({r["program"] for _, r in rs if near(r.get("lower_bound"))})
    if best is None:
        status = "waits for answers" + (f"; {num(checked)} is perfect" if checked is not None else "")
    elif near(checked):
        status = "solved, anybody can check it"
    else:
        status = f"solved, {words} program{'s say' if words > 1 else ' says'} so" if words else "open"
    return dict(best=best, by=sorted({r["program"] for _, r in rs if r["value"] == best}), lower_bound_checked=checked, lower_bound_reported=said, status=status)


def catalog(tests, rs, low):
    out = []
    for t in tests.values():
        a, m = t.about, None
        if stem(t.name).exists():
            m = dict(mps=f"python models/write.py {t.name}", gams=f"python models/gams_source.py {t.name}", **bound.size(stem(t.name)))
        files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(t.folder.iterdir()) if p.name in {"simple.csv", *(s["file"] for s in a["tables"])}}
        out.append({k: a.get(k) for k in ("name", "number", "version", "question", "mode", "place", "places", "decision", "scale", "cell", "also", "form", "judge", "size")} | dict(folder=f"tests/{t.name}", description=f"tests/{t.name}/test.json", value=a["value"]["counts"], simple=a["simple"]["value"], **standing(t, rs, low), papers=[x["doi"] for x in a.get("papers", [])], model=m, sha256=files))
    return dict(name="AI Transportation Scheduling Benchmark", schema="schemas/test.schema.json", tests=out)


def table_of_results(tests, rs, low, cat):
    link = lambda n: f"[{n}](../tests/{n})"
    out = ["# Results\n\nThis page is written from the files in this folder. Every value here was counted again by the judge, and every checked bound was counted again from its prices.\n\n",
           "**How to read it.** The *value* of a plan is an upper bound on the best possible value. A *lower bound* is a floor that no plan can go below. If the two meet, the test is solved. *Lower bound, checked* is proven by a file in `results/proofs` with exact arithmetic, so nobody has to trust a solver. *Lower bound, reported* is the word of a solver. *Above the best*: 100% is the best value known for the test.\n\nAll open programs side by side, with the same minute and the same machine: [OPEN_PROGRAMS.md](OPEN_PROGRAMS.md).\n\n## Where each test stands\n\n",
           grid(("Test", "Example answer", "Best value", "By", "Lower bound, checked", "Lower bound, reported", "Status"),
                [(link(c["name"]), num(c["simple"]), num(c["best"]), ", ".join(c["by"]), num(c["lower_bound_checked"]), num(c["lower_bound_reported"]), c["status"]) for c in cat["tests"]])]
    for c in cat["tests"]:
        mine = sorted(((p, r) for p, r in rs if r["test"] == c["name"]), key=lambda x: (x[1]["value"], x[1]["seconds"]))
        if mine:
            out.append(f"\n## {c['name']}\n\n{c['value'][0].upper() + c['value'][1:]}.\n\n")
            out.append(grid(("Program", "Kind", "Value", "Above the best", "Lower bound, checked", "Seconds", "Threads", "Ended", "Date", "By"),
                            [(f"[{r['program']} {r['program_version']}]({p.name})", r["kind"], num(r["value"]), f"{(r['value'] - c['best']) / c['best']:.2%}" if c["best"] else "-", num(low[p.name]), r["seconds"], r["threads"], r["ended"], r["date"], r["by"] + ("" if r["test_version"] == c["version"] else f" (test version {r['test_version']})")) for p, r in mine]))
    return "".join(out)


def log(tests, rs, low):
    """one line for each result, in the order of time; the best value and the best bound of a test are only what these lines say"""
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("date", "number", "test", "test_version", "value", "lower_bound_checked", "lower_bound_reported", "program", "program_version", "kind", "seconds", "threads", "by", "reproduced_by", "file"))
    for p, r in sorted(rs, key=lambda x: (x[1]["date"], x[0].name)):
        w.writerow((r["date"], tests[r["test"]].about["number"], r["test"], r["test_version"], r["value"], low[p.name], r.get("lower_bound"), r["program"], r["program_version"], r["kind"], r["seconds"], r["threads"], r["by"], "; ".join(f"{x['by']} ({x['value']})" for x in r.get("reproduced", [])), p.name))
    return f.getvalue()


def people(tests, rs):
    """everybody who handed something in, from the files themselves"""
    did = {}
    for p, r in rs:
        did.setdefault(r["by"], []).append(f"result {p.stem}")
        for x in r.get("reproduced", []):
            did.setdefault(x["by"], []).append(f"ran {p.stem} again")
    for t in tests.values():
        did.setdefault(t.about.get("by") or HOME, []).append(f"test {t.name}")
    for p in papers.load():
        for x in p["added_by"]:
            did.setdefault(x, []).append(f"paper {p['doi']}")
    for x in json.loads((ROOT / "docs" / "reviews.json").read_text(encoding="utf-8"))["reviews"]:
        did.setdefault(x["by"], []).append(f"review {x['what']}")
    n = lambda things, what: sum(x.startswith(what) for x in things)
    rows = [(k, n(v, "test "), n(v, "result "), n(v, "ran "), n(v, "review "), n(v, "paper ")) for k, v in sorted(did.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
    return ("# Who made this\n\nEverybody who handed in a test, a result, a paper or a review, or who ran a result of somebody else again. The table is counted from the files, so nobody is forgotten and nobody is ranked by hand.\n\n"
            + grid(("Name", "Tests", "Results", "Ran again", "Reviews", "Papers added"), rows)
            + "\nSo far this is one lab. Every other name on this page makes the benchmark more trustworthy: a value that a second person has found is worth more than one that only its author has seen. [How to take part](../CONTRIBUTING.md).\n\nThe papers themselves, with their authors, are in [PAPERS.md](PAPERS.md).\n")


def map_of(tests):
    """all places as one map; GitHub draws it"""
    at = {}
    for t in tests.values():
        for q in t.about["places"]:
            at.setdefault((q["lon"], q["lat"], q["name"], q["s2"]), []).append(t.name)
    return dict(type="FeatureCollection", features=[dict(type="Feature", geometry=dict(type="Point", coordinates=[x, y]), properties=dict(name=name, s2=cell, tests=", ".join(names))) for (x, y, name, cell), names in sorted(at.items(), key=lambda v: v[0][2])])


# one line for each kind of test: how the names begin, the question, the test whose picture stands for all
FAMILIES = [("freight-06-time", "Which train waits where on a shared track?", "freight-06-time-clovis"), ("rail-23-crew", "How few crews run the trains and are home again?", "rail-23-crew-boston"), ("rail-15-vehicle", "How few train sets run the day?", "rail-15-vehicle-paris"),
            ("metro-05-time-station", "Which train goes first into the tunnel?", "metro-05-time-station"), ("metro-06-time-line", "When does each train leave a crowded line?", "metro-06-time-line"), ("metro-17-control-station", "How long to hold a train, so that the gaps are even?", "metro-17-control-station"),
            ("metro-09-track-yard", "Which train sleeps on which track?", "metro-09-track-yard"), ("metro-21-driver-station", "Which driver takes the next train?", "metro-21-driver-station"), ("metro-01-riders-station", "How long is the queue on a platform?", "metro-01-riders-station"),
            ("metro-23-driver-network", "How few drivers, if nobody works longer than ten hours?", "metro-23-driver-network"), ("metro-23-driver tram-23-driver", "How few metro and tram drivers are home again in time?", "metro-23-driver-tokyo"), ("bus-23-driver", "How few bus drivers are home again in time?", "bus-23-driver-amiens"),
            ("bus-15-vehicle", "How few buses run the day?", "bus-15-vehicle-phoenix"), ("ferry-15-vehicle", "How few ships run the day?", "ferry-15-vehicle-san-francisco"), ("metro-13-vehicle-station", "Which van picks up which rider?", "metro-13-vehicle-station"),
            ("airport-gates", "How few gates for one airline and one day?", "airport-gates-atlanta"), ("road-17-control", "Which light is green, and for how long?", "road-17-control-rural-southern"), ("freight-03-blocks", "Which freight cars travel together?", "freight-03-blocks-ras2026-large")]


def family(name):
    """the place of a test in FAMILIES; the first line that fits counts"""
    return next((i for i, (begin, _, _) in enumerate(FAMILIES) if name.startswith(tuple(begin.split()))), len(FAMILIES))


def families(tests):
    """-> [(question, test for the picture, its tests)]"""
    out = [(q, face, [c for c in tests if family(c["name"]) == i]) for i, (_, q, face) in enumerate(FAMILIES)]
    rest = [c for c in tests if family(c["name"]) == len(FAMILIES)]
    return [x for x in out if x[2]] + ([("Other questions", rest[0]["name"], rest)] if rest else [])


def anchor(title):
    """the address that GitHub gives to a heading"""
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


def floor_of(c):
    return max((x for x in (c["lower_bound_checked"], c["lower_bound_reported"]) if x is not None), default=None)


def state(tests):
    """how many are closed, and how large the gaps of the others are"""
    gaps = [(c["best"] - floor_of(c)) / c["best"] for c in tests if c["status"].startswith("open") and c["best"] and floor_of(c) is not None]
    closed = sum(c["status"].startswith("solved") for c in tests)
    none = len(tests) - closed - len(gaps)
    if len(tests) == 1:
        return "closed: plan and lower bound meet" if closed else f"open, gap {gaps[0]:.1%}" if gaps else "waits for answers"
    text = [f"{closed} closed"] if closed else []
    if gaps:
        text.append(f"{len(gaps)} open, gap {min(gaps):.1%}" + (f" to {max(gaps):.1%}" if len(gaps) > 1 else ""))
    return ", ".join(text + ([f"{none} without a bound"] if none else []))


# the pictures of the front page: the first nineteen tests, because no two of them look alike
FRONT = """freight-06-time-clovis metro-06-time-line road-17-control-rural-southern freight-03-blocks-ras2026-large rail-23-crew-boston airport-gates-san-francisco bus-15-vehicle-phoenix metro-23-driver-network metro-05-time-station
metro-13-vehicle-station metro-09-track-yard metro-17-control-station road-17-control-mill-us60 freight-06-time-waynoka metro-21-driver-station freight-03-blocks-ras2026 freight-06-time-bluefield road-17-control-rural-us60 metro-01-riders-station""".split()
# where the tests of a kind that has no picture of its own are found
LIKE = {"rail-23-crew": ("metro-23-driver tram-23-driver", "bus-23-driver"), "bus-15-vehicle": ("rail-15-vehicle", "ferry-15-vehicle")}


def front(tests):
    """-> [(test, how many more of its kind are not on the front page, the section of docs/TESTS.md)], in the order of FRONT"""
    by, kinds, out, said = {c["name"]: c for c in tests}, families(tests), [], set()
    of = {c["name"]: (q, mine) for q, _, mine in kinds for c in mine}
    for n in FRONT:
        if n not in by:
            continue
        question, mine = of[n]
        more = 0 if question in said else sum(c["name"] not in FRONT for c in mine)
        said.add(question)
        out.append((by[n], more, question))
    return out


def gallery(tests):
    """three pictures in a row"""
    cells = []
    for c, more, question in front(tests):
        begin = next((b for b in LIKE if c["name"].startswith(b)), None)
        links = [(more, question)] if more else []
        for k in LIKE.get(begin, ()):
            q, _, mine = next(x for x in families(tests) if x[0] == next(t for b, t, _ in FAMILIES if b == k))
            links.append((len(mine), q))
        names = {"How few crews run the trains and are home again?": "train crews", "How few metro and tram drivers are home again in time?": "metro and tram drivers", "How few bus drivers are home again in time?": "bus drivers", "How few train sets run the day?": "train sets", "How few ships run the day?": "ferries", "How few buses run the day?": "buses"}
        text = ", ".join(f'<a href="docs/TESTS.md#{anchor(q)}">{n} more {names.get(q, "of this kind")}</a>' for n, q in links)
        low = floor_of(c)
        value = f"best plan {num(c['best'])}, lower bound {num(low)}" if c["best"] is not None else "no answer yet"
        cells.append(f"""<td width="33%" valign="top"><a href="tests/{c['name']}"><img src="pictures/{c['name']}.png" alt="{c['question']}"></a><br><a href="tests/{c['name']}"><b>{c['question']}</b></a><br>{c['size']}<br><sub>{value}</sub>{'<br><sub>' + text + '</sub>' if text else ''}</td>\n""")
    return "<table>\n" + "".join("<tr>\n" + "".join(cells[i:i + 3]) + "</tr>\n" for i in range(0, len(cells), 3)) + "</table>\n"


def long_table(tests):
    """all tests, one table for each kind of question"""
    out = []
    for question, _, mine in families(tests):
        out.append(f"\n## {question}\n\n{len(mine)} test{'s' * (len(mine) > 1)}, {state(mine)}. Counted: {mine[0]['value']}.\n\n" if mine[0].get("value") else f"\n## {question}\n\n")
        out.append(grid(("Number", "Test", "Place", "Size", "Example answer", "Best known", "Lower bound", "Status"),
                        [(f"`{c['number']}`", f"[{c['name']}](../tests/{c['name']})", c["place"], c["size"], num(c["simple"]), num(c["best"]), num(floor_of(c)), c["status"]) for c in mine]))
    return "".join(out)


SQUARES = [("4001", "San Francisco Bay Area"), ("4032", "Arizona, New Mexico, Colorado"), ("410", "eastern United States"), ("1222", "Kyushu, Japan"), ("30000", "Tokyo and Ise Bay, Japan"), ("2033", "France, from Normandy to the Alps"), ("2032", "Poland, north and center")]


def squares(tests):
    """some beginnings of numbers, and what lies there"""
    of = lambda begin: [c for c in tests if c["number"].split("-")[0].startswith(begin)]
    words = lambda cs: ", ".join(f"{k} {n}" for k, n in sorted(((m, sum(c["mode"] == m for c in cs)) for m in {c["mode"] for c in cs}), key=lambda x: (-x[1], x[0])))
    return grid(("Number begins with", "Where", "Tests", "Modes"), [(f"`{b}`", where, len(of(b)), words(of(b))) for b, where in SQUARES if of(b)])


def cities():
    """the largest bus timetable of each place, from results/cities.csv"""
    with open(ROOT / "results" / "cities.csv", newline="", encoding="utf-8") as f:
        rows = [{k: int(v) if k in ("trips", "simple", "vehicles") else v for k, v in r.items()} for r in csv.DictReader(f)]
    best = {}
    for r in sorted(rows, key=lambda r: -r["trips"]):
        if r["kind"] == "bus":
            best.setdefault(r["city"], r)
    text = f"We have done it for {len(rows)} timetables in {len({r['city'] for r in rows})} places, {sum(r['trips'] for r in rows):,} trips in all. Each time the question is: how few vehicles can run this day? Each time the program finds the fewest and proves it. The ten places with the most bus trips:\n\n"
    text += grid(("Place", "Operator", "Day", "Trips", "Without empty runs", "Fewest buses, proven"), [(r["city"], r["operator"], r["day"], num(r["trips"]), num(r["simple"]), f"**{num(r['vehicles'])}**") for r in list(best.values())[:10]])
    return text + "\n![Trips and fewest vehicles of all timetables, on a log scale](pictures/cities.png)\n\nThe rules are simple: a bus may change lines and drive empty between terminals, and it knows no depot, no charging and no break. So these numbers are a floor and no advice, and they do not say how many buses an operator has. All of them: [results/cities.csv](results/cities.csv). The timetables stay with their owners.\n"


def written():
    """-> {path: text} of every page that is written from JSON"""
    tests, rs = core.tests(), results()
    low = {p.name: checked_bound(r) for p, r in rs}
    cat = catalog(tests, rs, low)
    out = {t.folder / "README.md": page(t) for t in tests.values()}
    out[ROOT / "catalog.json"] = dump(cat)
    out[ROOT / "docs" / "places.geojson"] = dump(map_of(tests))
    out[ROOT / "models" / f"{EXAMPLE}.gms"] = gams_source.text(tests[EXAMPLE])
    out[ROOT / "docs" / "map.svg"] = address.draw([t.about for t in tests.values()])
    out[ROOT / "results" / "README.md"] = table_of_results(tests, rs, low, cat)
    out[ROOT / "results" / "log.csv"] = log(tests, rs, low)
    out[ROOT / "docs" / "PAPERS.md"] = papers.page(papers.load())
    out[ROOT / "docs" / "PEOPLE.md"] = people(tests, rs)
    front, begin, end = (ROOT / "README.md").read_text(encoding="utf-8"), "<!-- gallery: written by grade.py build -->\n", "<!-- end -->"
    if begin in front:
        a, rest = front.split(begin, 1)
        front = a + begin + gallery(cat["tests"]) + end + rest.split(end, 1)[1]
    begin, stop = "<!-- squares: written by grade.py build -->\n", "<!-- end of squares -->"
    if begin in front:
        a, rest = front.split(begin, 1)
        front = a + begin + squares(cat["tests"]) + stop + rest.split(stop, 1)[1]
    begin, stop = "<!-- cities: written by grade.py build -->\n", "<!-- end of cities -->"
    if begin in front and (ROOT / "results" / "cities.csv").exists():
        a, rest = front.split(begin, 1)
        front = a + begin + cities() + stop + rest.split(stop, 1)[1]
    out[ROOT / "README.md"] = front
    front, begin = (ROOT / "docs" / "TESTS.md").read_text(encoding="utf-8"), "<!-- tests: written by grade.py build -->\n"
    if begin in front:
        out[ROOT / "docs" / "TESTS.md"] = front.split(begin, 1)[0] + begin + long_table(cat["tests"])
    return out


def wide(t):
    """columns of its model"""
    return bound.size(stem(t.name))["columns"] if stem(t.name).exists() and write.has_model(t) else 0


def count(tests):
    """gives a number to every test that has none yet (written as 9-...-0-99); a number that was given stays"""
    taken = {t.about["number"] for t in tests.values()}
    for t in tests.values():
        first = address.begin(t.about, wide(t))
        if t.about["number"].endswith("-0-99"):
            t.about["number"] = next(n for n in (f"{first}{k:02d}" for k in range(1, 100)) if n not in taken)
            taken.add(t.about["number"])
            (t.folder / "test.json").write_text(dump(t.about), encoding="utf-8")


def build():
    count(core.tests())
    for path, text in written().items():
        path.write_text(text, encoding="utf-8")
    print("written: pages, catalog.json, results/README.md")


# ---------- a result ----------

def machine():
    """processor and cores"""
    try:
        name = next(x.split(":")[1].strip() for x in open("/proc/cpuinfo", encoding="utf-8") if x.startswith("model name"))
    except (OSError, StopIteration):
        name = platform.processor() or platform.machine()
    return f"{name}, {os.cpu_count()} cores"


def save(t, name, answer, value, fields, proof=None):
    """an answer and what is known about it -> results/TEST--NAME.json"""
    file, out = f"{t.name}--{name}", ROOT / "results"
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        sys.exit(f"{name}: use letters, digits, dot, - and _")
    for sub in ("answers", "proofs"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    r = {"$schema": "../schemas/result.schema.json", "test": t.name, "test_version": t.about["version"], "by": "", "date": datetime.date.today().isoformat(), "kind": "heuristic", "method": "", "program": name, "program_version": "1",
         "code": None, "seconds": 0, "threads": 1, "machine": machine(), "ended": "time limit", "value": value, "answer": f"answers/{file}.csv", "lower_bound": None, "proof": None} | fields
    (out / r["answer"]).write_bytes(Path(answer).read_bytes())
    if proof:
        r["proof"] = f"proofs/{file}{'.json.gz' if str(proof).endswith('.gz') else Path(proof).suffix}"
        (out / r["proof"]).write_bytes(Path(proof).read_bytes())
    (out / f"{file}.json").write_text(dump(r), encoding="utf-8")
    empty = [k for k in ("by", "method") if not r[k]]
    print(f"saved: results/{file}.json" + (f"; fill in {' and '.join(empty)}" if empty else ""))


def again(result, answer, fields):
    """somebody ran a stored result again: name, date and value go into its file. Another value is worth as much as the same one"""
    p = ROOT / "results" / (re.sub(r"\.json$", "", Path(result).name) + ".json")
    if not p.exists():
        sys.exit(f"there is no results/{p.name}")
    r = json.loads(p.read_text(encoding="utf-8"))
    if not fields.get("by", "").strip():
        sys.exit('say who you are: by="Name, place"')
    t = core.Test(ROOT / "tests" / r["test"])
    g = kinds.grade(t, answer)
    if not g["legal"]:
        sys.exit(f"not legal: {g['reason']}")
    r.setdefault("reproduced", []).append(dict(by=fields["by"].strip(), date=datetime.date.today().isoformat(), value=g["value"]))
    p.write_text(dump(r), encoding="utf-8")
    print(f"results/{p.name}: {num(r['value'])} in the file, {num(g['value'])} from you" + (", the same" if abs(r["value"] - g["value"]) <= SAME * max(1, abs(r["value"])) else "; please say in the pull request what was different"))


# ---------- a copy with other numbers ----------

def finish(t):
    """page, model file and GAMS source of a new test"""
    (t.folder / "README.md").write_text(page(core.Test(t.folder)), encoding="utf-8")
    write.main([t.name])
    gams_source.main([t.name])


def copy(t, name, changes):
    folder = ROOT / "tests" / name
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or folder.exists():
        sys.exit(f"{name}: use small letters, digits and -, and a name that is not taken")
    about = json.loads(json.dumps(t.about))
    for k, v in changes.items():
        if k not in about["numbers"] or not core.NUMBER.fullmatch(v):
            sys.exit(f"{k}={v}: the numbers of this test are {', '.join(about['numbers'])}")
        about["numbers"][k]["value"] = core.plain(v)
    about.update(name=name, number=f"9-{about['cell']}-0-99", version="0.0.1", title=f"{about['title']} (copy of {t.name}{': ' if changes else ''}{', '.join(f'{k} = {v}' for k, v in changes.items())})")
    folder.mkdir()
    for f in ("simple.csv", *(s["file"] for s in about["tables"])):
        shutil.copy(t.folder / f, folder / f)
    (folder / "test.json").write_text(dump(about), encoding="utf-8")
    new = core.Test(folder)
    g = kinds.grade(new, folder / "simple.csv")
    about["simple"]["value"] = g["value"]
    (folder / "test.json").write_text(dump(about), encoding="utf-8")
    finish(new)
    print(f"written: tests/{name}. " + (f"The example answer is worth {num(g['value'])} there." if g["legal"] else f"The example answer is not legal there: {g['reason']}."))
    print("Change its tables and its test.json as you like, then: python grade.py build")


# ---------- the check ----------

def light(say):
    """everybody gets everything with a plain download: no large files, no Git LFS"""
    for p in ROOT.rglob("*"):
        if p.is_file() and not (p.parent.name == "models" and p.name.endswith((".mps.gz", ".gms", ".part")) and not p.name.startswith(EXAMPLE)) and not {".git", "__pycache__", "out", ".venv"} & set(p.relative_to(ROOT).parts):
            if p.stat().st_size > 5_000_000:
                say(p.relative_to(ROOT), f"{p.stat().st_size / 1e6:.1f} MB; keep every file below 5 MB")
            elif p.stat().st_size < 1000 and p.read_bytes().startswith(b"version https://git-lfs"):
                say(p.relative_to(ROOT), "is only a pointer of Git LFS; put the file itself here")


def check():
    bad = []
    say = lambda where, text: bad.append(f"{where}: {text}")
    light(say)
    look = {n: json.loads((ROOT / "schemas" / f"{n}.schema.json").read_text(encoding="utf-8")) for n in ("test", "result")}
    tests, numbers = {}, set()
    for folder in sorted(p for p in (ROOT / "tests").iterdir() if p.is_dir()):
        try:
            about = json.loads((folder / "test.json").read_text(encoding="utf-8"))
            wrong = schema.problems(about, look["test"], "test.json")
            if not wrong and about["name"] != folder.name:
                wrong = [f"the folder is {folder.name} and test.json says {about['name']}"]
            if not wrong and about["judge"] not in kinds.KINDS:
                wrong = [f"there is no judge {about['judge']}"]
            for text in wrong:
                say(folder.name, text)
            if wrong:
                continue
            t = tests[folder.name] = core.Test(folder)
            for q in about["places"]:
                if q["s2"] != s2.token(s2.cell(q["lat"], q["lon"])):
                    say(folder.name, f"{q['name']}: the S2 cell of level {s2.LEVEL} is {s2.token(s2.cell(q['lat'], q['lon']))} and test.json says {q['s2']}")
            if about["number"].split("-")[:2] != address.begin(about, 0).split("-")[:2] or about["number"].endswith("-0-99") or about["number"] in numbers:
                say(folder.name, f"the number {about['number']} is missing, is taken, or does not fit its place and category: python grade.py build")
            numbers.add(about["number"])
            for s in about["tables"]:
                n = len(t.table(s["file"]))
                if n != s["rows"]:
                    say(folder.name, f"{s['file']} has {n} rows and test.json says {s['rows']}")
            g = kinds.grade(t, folder / about["simple"]["file"])
            if g["value"] != about["simple"]["value"]:
                say(folder.name, f"the example answer is worth {g['value']} ({g.get('reason', 'legal')}) and test.json says {about['simple']['value']}")
            if write.has_model(t) and (ROOT / "models" / f"{t.name}.mps.gz").exists():     # a stored model must still fit its test; the others are written new
                with tempfile.TemporaryDirectory() as d:
                    write.MODELS[about["judge"]][0](t).write(Path(d) / "m.gz", t.name)
                    if not stem(t.name).exists() or gzip.open(stem(t.name)).read() != gzip.open(Path(d) / "m.gz").read():
                        say(folder.name, "the model file is old: delete it, it will be written again")
        except (core.Broken, ValueError, KeyError, OSError, AssertionError) as e:
            say(folder.name, e)
    try:
        for text in papers.problems(papers.load()):
            bad.append(text)
        for x in json.loads((ROOT / "docs" / "reviews.json").read_text(encoding="utf-8"))["reviews"]:
            if set(x) != {"by", "date", "what", "asked", "done"} or not x["by"].strip():
                say("docs/reviews.json", "every review needs by, date, what, asked and done")
    except (ValueError, KeyError, OSError) as e:
        say("docs/papers.json or docs/reviews.json", e)
    for p in sorted((ROOT / "results").glob("*.json")):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
            wrong = schema.problems(r, look["result"], "the result")
            if not wrong and r["test"] not in tests:
                wrong = [f"there is no test {r['test']}"]
            if not wrong and not r["by"].strip():
                wrong = ["`by` is empty: who made this?"]
            for text in wrong:
                say(p.name, text)
            if wrong or r["test_version"] != tests[r["test"]].about["version"]:
                continue
            g = kinds.grade(tests[r["test"]], ROOT / "results" / r["answer"])
            if not g["legal"]:
                say(p.name, f"the answer is not legal: {g['reason']}")
            elif abs(g["value"] - r["value"]) > SAME * max(1, abs(g["value"])):
                say(p.name, f"the judge counts {g['value']} and the file says {r['value']}")
            for what, low in (("the proof gives", checked_bound(r)), ("the file reports", r.get("lower_bound"))):
                if g["legal"] and low is not None and low > g["value"] + SAME * max(1, abs(g["value"])):
                    say(p.name, f"{what} a lower bound of {low}, above the value {g['value']}")
        except (core.Broken, ValueError, OSError) as e:
            say(p.name, e)
    if not bad:
        for path, text in written().items():
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                say(path.relative_to(ROOT), "is old: python grade.py build")
    print("\n".join(bad) if bad else f"all good: {len(tests)} tests, {len(results())} results")
    return 1 if bad else 0
