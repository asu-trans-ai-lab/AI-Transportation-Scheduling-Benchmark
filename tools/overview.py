"""The pictures that show the whole set: banner, world map, structure, gaps, decisions by mode, cities. All of them are drawn from the files here.

    python tools/overview.py            all of them, into the folder pictures
    python tools/overview.py world      one of them

Needs matplotlib and Pillow.
"""
import csv, gzip, json, re, sys
from collections import defaultdict
from pathlib import Path

from pictures import *                                                    # the same colors, fonts and readers
from pictures import ROOT
import pages

catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def world():
    fig, ax = plt.subplots(figsize=(12, 6.1), layout="constrained")
    for ring in json.loads((ROOT / "tools/maps/land.json").read_text()):
        if any(abs(a[0] - b[0]) > 180 for a, b in zip(ring, ring[1:])):    # a ring that crosses the date line
            ring = [(x + 360 if x < -100 else x, y) for x, y in ring]
        ax.add_patch(Polygon(ring, facecolor="#eceff2", edgecolor="none"))
    feeds = table(ROOT / "tools/maps/feeds.csv")
    ax.scatter([f["lon"] for f in feeds], [f["lat"] for f in feeds], s=7, color="#84b9f3", lw=0, zorder=2)
    done = table(ROOT / "results/cities.csv") if (ROOT / "results/cities.csv").is_file() else []
    spots = {}
    for c in done:
        spots.setdefault(c["city"], (c["lon"], c["lat"]))
    ax.scatter([p[0] for p in spots.values()], [p[1] for p in spots.values()], s=52, color=BLUE, edgecolor="white", lw=1, zorder=4)
    tests = []
    for folder in sorted((ROOT / "tests").iterdir()):
        about = json.loads((folder / "test.json").read_text(encoding="utf-8"))
        p = about.get("places") or []
        if p:
            tests.append((sum(q["lon"] for q in p) / len(p), sum(q["lat"] for q in p) / len(p)))
    ax.scatter(*zip(*tests), s=52, marker="D", color=ORANGE, edgecolor="white", lw=.9, zorder=6)
    ax.set_xlim(-170, 180)
    ax.set_ylim(-57, 78)
    ax.set_aspect(1.25)
    ax.axis("off")
    ax.scatter([], [], s=80, marker="D", color=ORANGE, label="a test of this set")
    ax.scatter([], [], s=80, color=BLUE, label="a city whose timetable we solved with the same program")
    ax.scatter([], [], s=26, color="#84b9f3", label="a public timetable in the same form, not tried yet")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(.0, .02), fontsize=14, labelspacing=.55)
    save(fig, "world")


def matrix(name="freight-06-time-waynoka"):
    """the real model of a line of trains: rows sorted by train, and the rows that tie trains together at the end"""
    column, rows, section = {}, defaultdict(list), ""
    with gzip.open(ROOT / "models" / f"{name}.mps.gz", "rt") as f:
        for text in f:
            if not text.startswith(" "):
                section = text.split()[0]
            elif section == "COLUMNS" and "MARKER" not in text:
                col, *rest = text.split()
                column.setdefault(col, len(column))
                for r in rest[::2]:
                    rows[r].append(column[col])
    return column, rows


def structure():
    name = "freight-06-time-waynoka"
    if not (ROOT / "models" / f"{name}.mps.gz").is_file():
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "models/write.py"), name], check=True)
    column, rows = matrix(name)
    owner = {i: int(c.split("_")[1]) for c, i in column.items()}
    fig = plt.figure(figsize=(13.2, 5.1), layout="constrained")
    a, b, c = fig.subplots(1, 3, width_ratios=[1, 1.12, 1])

    places, blocks = {r["place"]: r["mile"] for r in t(name, "place.csv")}, t(name, "block.csv")
    run = {(r["block"], r["speed"]): r["minutes"] for r in t(name, "minutes.csv")}
    enter = {(r["train"], r["block"]): r["minute"] for r in plan(name, "train-runs")}
    trains = t(name, "train.csv")

    def draw(ax, free, only=None, **style):
        for i, tr in enumerate(trains):
            if only is not None and i not in only:
                continue
            out, now, xs, ys = tr["direction"] == "out", tr["ready_minute"], [], []
            for k in blocks if out else blocks[::-1]:
                p, q = (k["from_place"], k["to_place"]) if out else (k["to_place"], k["from_place"])
                start = now if free else enter[tr["train"], k["block"]]
                if not free and start > now:
                    ax.plot([now, start], [places[p]] * 2, color=ORANGE, lw=4, solid_capstyle="round", zorder=4)
                now = start + run[k["block"], tr["speed"]]
                xs += [start, now]
                ys += [places[p], places[q]]
            ax.plot(xs, ys, **style)
        ax.set_xlim(0, 14 * 60)
        ax.set_ylim(0, max(places.values()))
        ax.set_xticks(range(0, 841, 240), [f"{h} h" for h in range(0, 15, 4)])
        ax.set_yticks([0, 100, 200])
        ax.set_ylabel("mile")

    draw(a, True, color="#b9c2cc", lw=1)
    draw(a, True, {9}, color=BLUE, lw=3.2, zorder=5)
    a.set_title("1  One train alone")
    a.set_xlabel("a shortest path through space and time")
    draw(c, False, color=BLUE, lw=1.1)
    c.set_title("3  All trains together")
    c.set_xlabel("best plan: 240 minutes of waiting in all")

    order = sorted(column.values(), key=lambda i: (owner[i], i))
    at = {i: n for n, i in enumerate(order)}
    inside = sorted((r for r in rows if r.startswith(("less", "later"))), key=lambda r: min(at[i] for i in rows[r]))
    shared = [r for r in rows if r.startswith("room")]
    step, xs, ys = max(1, len(inside) // 2600), [], []
    for n, r in enumerate(inside[::step]):
        for i in rows[r]:
            xs.append(at[i]); ys.append(n * step)
    b.scatter(xs, ys, s=.6, color=BLUE, lw=0)
    base, tall = len(inside) * 1.04, len(inside) * .2
    xs, ys = [], []
    for n, r in enumerate(shared):
        for i in rows[r]:
            xs.append(at[i]); ys.append(base + tall * n / len(shared))
    b.scatter(xs, ys, s=.5, color=ORANGE, lw=0)
    b.set_xlim(-len(column) * .01, len(column) * 1.01)
    b.set_ylim(base + tall * 1.02, -len(inside) * .01)
    b.set_xticks([])
    b.set_yticks([])
    for side in b.spines.values():
        side.set_visible(False)
    trains_n = len(set(owner.values()))
    b.text(len(column) * .97, len(inside) * .12, f"{trains_n} blocks,\none for each train", ha="right", va="center", color=BLUE, fontsize=15, fontweight="bold")
    b.text(len(column) * .02, len(inside) * .9, f"{len(shared):,} rows tie\nthem together:\none track, one train", ha="left", va="center", color="#b8460b", fontsize=15, fontweight="bold")
    b.set_title("2  One shared track")
    b.set_xlabel(f"the model itself: {len(column):,} columns")
    save(fig, "structure", 200)


def apart():
    """all tests in one picture: how far a quick heuristic is above the best known plan, and the lower bound below it"""
    quick = {r["test"]: r["value"] for r in table(ROOT / "results/quick_heuristic.csv")}
    rows = []
    for question, _, mine in pages.families(catalog["tests"]):
        dots = [(100 * pages.floor_of(c) / c["best"] - 100, 100 * quick[c["name"]] / c["best"] - 100) for c in mine if c["best"] and pages.floor_of(c) is not None and c["name"] in quick]
        if dots:
            rows.append((question.rstrip("?"), dots))
    rows.sort(key=lambda r: (-max(d[1] for d in r[1]), min(d[0] for d in r[1])))
    far = 62
    fig, ax = plt.subplots(figsize=(12.6, 8.6), layout="constrained")
    ax.axvline(0, color="#0e3d7e", lw=2.4, zorder=2)
    for y, (question, dots) in enumerate(rows):
        ax.axhline(y, color="#eef1f4", lw=1, zorder=0)
        for k, (low, high) in enumerate(sorted(dots, key=lambda d: d[1])):
            at = y + (0 if len(dots) == 1 else .32 * (2 * k / (len(dots) - 1) - 1))
            if low < -.05:
                ax.plot([low, 0], [at, at], color="#1b8a6b", lw=1.3, zorder=3)
                ax.scatter(low, at, s=34, color="#1b8a6b", lw=0, zorder=4)
            if high > .05:
                ax.plot([0, min(high, far)], [at, at], color=ORANGE, lw=1.1, alpha=.55, zorder=3)
                ax.scatter(min(high, far), at, s=34, color=ORANGE, marker=">" if high > far else "o", lw=0, zorder=4)
        more = [d[1] for d in dots if d[1] > far]
        if more:
            ax.text(far + 1.5, y, f"{min(more):,.0f}%" + (f" to\n{max(more):,.0f}%" if len(more) > 1 else ""), va="center", fontsize=13, color=INK, linespacing=1.05)
    ax.set_yticks(range(len(rows)), [f"{r[0]}  ({len(r[1])})" for r in rows], color=INK, fontsize=14)
    ax.set_ylim(len(rows) - .4, -.6)
    ax.set_xlim(-34, far + 9)
    ax.set_xticks([-30, -15, 0, 15, 30, 45, 60], ["-30%", "-15%", "best plan", "+15%", "+30%", "+45%", "+60%"])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.scatter([], [], s=70, color="#1b8a6b", label="lower bound")
    ax.plot([], [], color="#0e3d7e", lw=2.4, label="best known plan")
    ax.scatter([], [], s=70, color=ORANGE, label="heuristic, ten seconds")
    fig.legend(frameon=False, loc="outside upper center", ncols=3, fontsize=15, columnspacing=2)
    save(fig, "apart")


def bounds():
    """how high the lower bounds reach, one row for each kind of question, one mark for each test"""
    linear = {r["test"]: r["linear_gap_percent"] for r in table(ROOT / "results/passport.csv")}
    minute = defaultdict(float)
    for r in table(ROOT / "results/open_programs.csv"):
        if r["program"] in ("highs", "scip", "cbc", "glpk", "cpsat") and r["lower_bound"] != "":
            minute[r["test"]] = max(minute[r["test"]], r["lower_bound"])
    for r in table(ROOT / "results/passport.csv"):                         # the tests of version 0.8 had one general solver, HiGHS, for one minute
        if r["lower_bound_one_minute"] != "":
            minute[r["test"]] = max(minute[r["test"]], r["lower_bound_one_minute"])
    rows = []
    for question, _, mine in pages.families(catalog["tests"]):
        dots = []
        for c in mine:
            low = pages.floor_of(c)
            if c["best"] and low is not None:
                lp = linear.get(c["name"], "")
                fit = c["judge"] != "crew_days"                           # the model file of crews holds only some of the days, so a solver cannot prove anything for all of them
                dots.append((100 * low / c["best"], min(100, 100 * minute[c["name"]] / c["best"]) if fit and c["name"] in minute else None, 100 - lp if fit and lp != "" else None))
        if dots:
            rows.append((question, dots, len(mine), sum(c["status"].startswith("solved") for c in mine)))
    rows.sort(key=lambda r: (-min(d[0] for d in r[1]), -sum(d[0] for d in r[1]) / len(r[1]), -min((d[1] if d[1] is not None else 100) for d in r[1])))
    fig, ax = plt.subplots(figsize=(12.6, 8.4), layout="constrained")
    for y, (question, dots, n, closed) in enumerate(rows):
        worst = min(d[0] for d in dots)
        ax.plot([0, 100], [y, y], color="#cce3fd", lw=9, solid_capstyle="butt", zorder=1)
        if worst < 99.95:
            ax.plot([worst, 100], [y, y], color="#f9c5a8", lw=9, solid_capstyle="butt", zorder=2)
        for best, one, lp in dots:
            if lp is not None:
                ax.scatter(lp, y, s=80, marker="D", facecolor="white", edgecolor="#5c6570", lw=1.5, zorder=4)
        for best, one, lp in dots:
            if one is not None:
                ax.scatter(one, y, s=80, color="#84b9f3", edgecolor="white", lw=1, zorder=5)
        for best, one, lp in dots:
            ax.scatter(best, y, s=300, marker="|", color="#0e3d7e", lw=2.6, zorder=6)
        ax.text(103, y, f"{closed} of {n} closed" if n > 1 else "closed" if closed else f"gap {100 - worst:.1f}%", va="center", fontsize=14, color=SOFT if closed == n else INK)
    ax.set_yticks(range(len(rows)), [r[0].rstrip("?") for r in rows], color=INK, fontsize=14)
    ax.set_ylim(len(rows) - .4, -.7)
    ax.set_xlim(-1.5, 122)
    ax.set_xticks([0, 25, 50, 75, 100], ["0", "25%", "50%", "75%", "the best plan"])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("lower bound, as a share of the best known plan")
    ax.scatter([], [], s=90, marker="D", facecolor="white", edgecolor="#5c6570", lw=1.6, label="linear program")
    ax.scatter([], [], s=90, color="#84b9f3", label="general solvers, one minute")
    ax.scatter([], [], s=300, marker="|", color="#0e3d7e", lw=2.6, label="best effort so far")
    fig.legend(frameon=False, loc="outside upper center", ncols=3, fontsize=15, columnspacing=2)
    save(fig, "bounds")


def corners(digits):
    """corners of an S2 square, given by its digits: first the side of the globe, then 0 to 3 for each level"""
    side, turn, i, j = int(digits[0]), int(digits[0]) & 1, 0, 0
    for d in map(int, digits[1:]):
        step = ((0, 1, 3, 2), (0, 3, 1, 2), (2, 3, 1, 0), (2, 1, 3, 0))[turn].index(d)
        i, j = i << 1 | step >> 1, j << 1 | step & 1
        turn ^= (1, 0, 0, 3)[d]
    n = 1 << len(digits) - 1
    out = []
    for (a, b), (c, d) in zip(((0, 0), (1, 0), (1, 1), (0, 1)), ((1, 0), (1, 1), (0, 1), (0, 0))):
        for k in range(24):
            s_, t_ = (i + a + (c - a) * k / 24) / n, (j + b + (d - b) * k / 24) / n
            u, v = (((4 * w * w - 1) / 3 if w >= .5 else (1 - 4 * (1 - w) ** 2) / 3) for w in (s_, t_))
            x, y, z = ((1, u, v), (-u, 1, v), (-u, -v, 1), (-1, -v, -u), (v, -1, -u), (v, u, -1))[side]
            out.append((math.degrees(math.atan2(y, x)), math.degrees(math.atan2(z, math.hypot(x, y)))))
    return out


def names():
    """the address of a test: S2 squares inside each other, then mode, decision and width"""
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.2, 6.3), layout="constrained", width_ratios=[1.12, 1])
    for ring in json.loads((ROOT / "tools/maps/land.json").read_text()):
        if not any(abs(p[0] - q[0]) > 180 for p, q in zip(ring, ring[1:])):
            a.add_patch(Polygon(ring, facecolor="#eff1f3", edgecolor="none"))
    for ring in json.loads((ROOT / "tools/maps/states.json").read_text()):
        a.add_patch(Polygon(ring, facecolor="none", edgecolor="#d8dde2", lw=.7))
    for k, (digits, (x, y)) in enumerate({"40": (-91.5, 43.6), "400": (-113.6, 23.5), "4001": (-123.4, 32.4), "40010": (-139, 45.6), "4001013": (-139, 41.2)}.items()):
        a.add_patch(Polygon(corners(digits), facecolor=BLUE, alpha=.06 + .06 * k, edgecolor="none", zorder=2))
        a.add_patch(Polygon(corners(digits), facecolor="none", edgecolor="#0e3d7e", lw=(2.4, 2.1, 1.8, 1.5, 1.8)[k], zorder=3))
        a.text(x, y, digits, fontsize=16, fontweight="bold", color="#0e3d7e", ha="left" if k > 1 else "right", va="center", zorder=6)
    a.plot([-130.6, -121.2], [45.2, 40.6], color="#0e3d7e", lw=1, zorder=5)
    a.plot([-127.6, -122.6], [40.8, 37.9], color="#0e3d7e", lw=1, zorder=5)
    for digits, (x, y), name in (("4032111", (-110.2, 31.2), "4032111 Tempe"), ("410330", (-69.3, 45.6), "410330 Boston")):
        a.add_patch(Polygon(corners(digits), facecolor=ORANGE, alpha=.35, edgecolor="#c2540f", lw=1.6, zorder=4))
        a.text(x, y, name, fontsize=13, color="#8f3a06", ha="right" if "Boston" in name else "left", va="center", fontweight="bold", zorder=6)
    a.set_xlim(-140, -64)
    a.set_ylim(16, 60)
    a.set_aspect(1.28)
    a.axis("off")
    b.axis("off")
    b.set_xlim(0, 100)
    b.set_ylim(0, 100)
    parts = [("4001013", 0, BLUE, "place, by Google's S2 squares", "San Francisco. Every further digit is\none quarter of the square before."), ("T05", 38, GREEN, "mode and decision", "city transit, timetable at one place"), ("5", 62, VIOLET, "size", "ten thousands of columns"), ("01", 76, "#b8460b", "count", "the first of its kind here")]
    for text, x, hue, _, _ in parts:
        b.text(x, 93, text, fontsize=31, fontweight="bold", color=hue, va="center")
    for x in (34, 58.5, 71.5):
        b.text(x, 93, "-", fontsize=31, color=SOFT, va="center")
    for k, (text, _, hue, head, says) in enumerate(parts):
        y = (78, 60, 46, 34)[k]
        b.add_patch(Rectangle((0, y - 3), 1.2, 7 + 3 * (k == 0), color=hue, lw=0))
        b.text(4, y + 3, head, fontsize=17, fontweight="bold", va="center")
        b.text(4, y - 2.2 - 1.6 * (k == 0), says, fontsize=14.5, color=SOFT, va="center", linespacing=1.25)
    b.text(0, 21, "T  city transit    R  passenger rail    F  freight rail    A  air    C  road\nD  on demand    L  trucks    S  sea    E  robots    X  between modes", fontsize=13, color=INK, va="center", linespacing=1.6)
    b.text(0, 7, "who goes where,  timetable,  track or gate,  vehicles,  control,  crews\neach at one place, on a line, in a network, or in a region", fontsize=13, color=INK, va="center", linespacing=1.6)
    save(fig, "names")


GRID_COLUMNS = ["who goes where", "timetable", "track or gate", "vehicles", "control", "drivers and crews"]
GRID_OTHERS = {("city transit", "timetable"): "TimPassLib", ("on demand", "vehicles"): "Cordeau and\nLaporte", ("passenger rail", "timetable"): "PESPlib,\nTimPassLib", ("passenger rail", "track or gate"): "ROADEF 2014",
               ("passenger rail", "control"): "DISPLIB,\nFlatland", ("passenger rail", "drivers and crews"): "van Rossum", ("freight rail", "control"): "RAS 2012", ("freight rail", "who goes where"): "RAS 2026",
               ("trucks", "vehicles"): "Solomon,\nCVRPLIB", ("air", "vehicles"): "US flights", ("air", "control"): "Beasley,\nlandings", ("air", "drivers and crews"): "Kasirzadeh", ("sea", "who goes where"): "Brouer, liners",
               ("robots", "control"): "Stern,\nmany paths"}
GRID_MODES = [("T", "city transit"), ("D", "on demand"), ("R", "passenger rail"), ("F", "freight rail"), ("L", "trucks"), ("A", "air"), ("S", "sea"), ("E", "robots"), ("C", "road")]


def grid():
    here = defaultdict(int)
    decision = [(1, 4), (5, 8), (9, 12), (13, 16), (17, 20), (21, 24)]
    for n in (ROOT / "tests").iterdir():
        about = json.loads((n / "test.json").read_text(encoding="utf-8"))
        number = int(about["cell"][1:])
        here[dict(GRID_MODES)[about["cell"][0]], GRID_COLUMNS[next(i for i, (a, z) in enumerate(decision) if a <= number <= z)]] += 1
    fig, ax = plt.subplots(figsize=(12, 6.9), layout="constrained")
    for y, (_, mode) in enumerate(GRID_MODES):
        ax.text(-.06, y + .5, mode, ha="right", va="center", color=INK, fontsize=16)
        for x, col in enumerate(GRID_COLUMNS):
            n, other = here.get((mode, col), 0), GRID_OTHERS.get((mode, col))
            ax.add_patch(Rectangle((x + .03, y + .05), .94, .9, facecolor=BLUE if n else "#cce3fd" if other else "#f6f7f8", edgecolor="#cfd5dc" if not (n or other) else "none", lw=1, ls=(0, (3, 3)) if not (n or other) else "-"))
            if n:
                ax.text(x + .5, y + (.3 if other else .5), f"{n} test{'s' * (n > 1)} here", ha="center", va="center", color="white", fontsize=15, fontweight="bold")
            if other:
                ax.text(x + .5, y + (.69 if n else .5), other, ha="center", va="center", color="white" if n else "#0e3d7e", fontsize=11 if n else 13, linespacing=1.15)
    for x, col in enumerate(GRID_COLUMNS):
        ax.text(x + .5, -.14, col, ha="center", va="bottom", fontsize=15, fontweight="bold")
    ax.set_xlim(-1.25, len(GRID_COLUMNS))
    ax.set_ylim(len(GRID_MODES) + .55, -.5)
    ax.axis("off")
    for x, (hue, text) in enumerate([(BLUE, "tests here"), ("#cce3fd", "open data of others, linked"), ("#f6f7f8", "open: a test is welcome")]):
        ax.add_patch(Rectangle((x * 1.9 + .03, len(GRID_MODES) + .2), .22, .28, facecolor=hue, edgecolor="#cfd5dc" if x == 2 else "none", lw=1))
        ax.text(x * 1.9 + .32, len(GRID_MODES) + .34, text, va="center", fontsize=14)
    save(fig, "grid")


def cities():
    rows = table(ROOT / "results/cities.csv")
    fig, ax = plt.subplots(figsize=(11.5, 6.4), layout="constrained")
    group = {"bus": BLUE, "trolleybus": BLUE, "ferry": AQUA}
    for r in rows:
        ax.scatter(r["trips"], r["vehicles"], s=74, color=group.get(r["kind"], ORANGE), edgecolor="white", lw=.9, zorder=3, alpha=.95)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([10, 100, 1000, 10000], ["10", "100", "1,000", "10,000"])
    ax.set_yticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    ax.minorticks_off()
    ax.grid(color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_xlabel("trips in the timetable of one Wednesday")
    ax.set_ylabel("fewest vehicles, proven")
    for place, shift, ha in (("Tokyo", (-9, 6), "right"), ("Barcelona", (9, -9), "left"), ("Honolulu", (9, -10), "left"), ("Wellington", (-9, 6), "right")):
        big = max((r for r in rows if r["city"] == place and r["kind"] == "bus"), key=lambda r: r["trips"], default=None)
        if big:
            ax.annotate(place, (big["trips"], big["vehicles"]), xytext=shift, textcoords="offset points", ha=ha, va="center", fontsize=14, color=INK, zorder=5)
    for hue, text in ((BLUE, "buses"), (ORANGE, "trains and trams"), (AQUA, "ferries")):
        ax.scatter([], [], s=90, color=hue, label=text)
    ax.legend(frameon=False, loc="upper left")
    save(fig, "cities")


def banner():
    """four real plans side by side, without axes"""
    fig, (a, b, c, d) = plt.subplots(1, 4, figsize=(16, 3.9), width_ratios=[1, 1, 1, 1.25])
    fig.subplots_adjust(.008, .02, .992, .87, .045)
    name = "freight-06-time-clovis"
    places, blocks = {r["place"]: r["mile"] for r in t(name, "place.csv")}, t(name, "block.csv")
    run = {(r["block"], r["speed"]): r["minutes"] for r in t(name, "minutes.csv")}
    enter = {(r["train"], r["block"]): r["minute"] for r in plan(name, "train-runs")}
    for tr in t(name, "train.csv"):
        out, now, xs, ys = tr["direction"] == "out", tr["ready_minute"], [], []
        for k in blocks if out else blocks[::-1]:
            p, q = (k["from_place"], k["to_place"]) if out else (k["to_place"], k["from_place"])
            start = enter[tr["train"], k["block"]]
            if start > now:
                a.plot([now, start], [places[p]] * 2, color=ORANGE, lw=4.5, solid_capstyle="round", zorder=4)
            now = start + run[k["block"], tr["speed"]]
            xs += [start, now]
            ys += [places[p], places[q]]
        a.plot(xs, ys, color=BLUE, lw=1.5)
    a.set_xlim(60, 760); a.set_ylim(0, max(places.values()))

    name = "rail-23-crew-boston"
    runs, rows, seen = {r["trip_id"]: r for r in t(name, "run.csv")}, defaultdict(list), set()
    for r in plan(name, "whole-days"):
        x = runs[r["trip_id"]]
        rows[r["crew"]].append((x["departure_min"], x["arrival_min"], r["trip_id"] in seen))
        seen.add(r["trip_id"])
    rows = sorted((sorted(v) for v in rows.values()), key=lambda v: (v[0][0], v[-1][1]))
    for y, row in enumerate(rows):
        for m, z, rides in row:
            b.add_patch(Rectangle((m, y + .1), z - m, .8, color="#c2c2c2" if rides else BLUE, lw=0))
    b.set_xlim(min(v[0][0] for v in rows), max(v[-1][1] for v in rows)); b.set_ylim(len(rows), 0)

    from core import Test
    from kinds import signal_rules
    name = "road-17-control-rural-southern"
    test = Test(ROOT / "tests" / name)
    for r, n in zip(plan(name, "phase-time-walk"), plan(name, "phase-time-walk")[1:] + [None]):
        c.plot([r["green_from"], r["green_until"]], [r["phase"]] * 2, color=GREEN, lw=8, solid_capstyle="butt", zorder=3)
        if n:
            c.plot([r["green_until"], n["green_from"]], [r["phase"], n["phase"]], color="#9aa3ad", lw=1.3)
    c.set_xlim(0, 620); c.set_ylim(8.6, .4)

    name = "freight-03-blocks-ras2026-large"
    yards, groups, flow, k = {r["yard_id"]: r for r in t(name, "yard.csv")}, {r["group_id"]: r for r in t(name, "group.csv")}, defaultdict(int), math.cos(math.radians(38))
    for r in plan(name, "highs"):
        flow[r["from_yard"], r["to_yard"]] += groups[r["group_id"]]["cars"]
    for ring in json.loads((ROOT / "tools/maps/states.json").read_text()):
        d.add_patch(Polygon([(x * k, y) for x, y in ring], facecolor="#f4f5f6", edgecolor="#dfe3e7", lw=.6))
    most = max(flow.values())
    for (i, j), cars in flow.items():
        x1, y1, x2, y2 = yards[i]["lon"] * k, yards[i]["lat"], yards[j]["lon"] * k, yards[j]["lat"]
        cx, cy = (x1 + x2) / 2 - (y2 - y1) * .16, (y1 + y2) / 2 + (x2 - x1) * .16
        d.plot(*zip(*[((1 - q) ** 2 * x1 + 2 * q * (1 - q) * cx + q * q * x2, (1 - q) ** 2 * y1 + 2 * q * (1 - q) * cy + q * q * y2) for q in [v / 24 for v in range(25)]]), color=BLUE, lw=.6 + 5 * cars / most, alpha=.6)
    d.scatter([r["lon"] * k for r in yards.values()], [r["lat"] for r in yards.values()], s=26, color=ORANGE, edgecolor="white", lw=.6, zorder=5)
    d.set_xlim(-99, -62); d.set_ylim(27.5, 50.5); d.set_aspect("equal", adjustable="datalim")
    for ax, text in ((a, "trains on one line"), (b, "crews and their day"), (c, "a traffic light"), (d, "freight cars through the yards")):
        ax.axis("off")
        ax.set_title(text, fontsize=19, pad=9)
    save(fig, "banner")


def halves(name="freight-06-time-pittsburg"):
    """one line twice: the trains of the linear program, which are cut in pieces, and the trains of the best plan"""
    import highspy
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.readModel(str(ROOT / "models" / f"{name}.mps.gz"))
    lp = h.getLp()
    lp.integrality_ = [highspy.HighsVarType.kContinuous] * lp.num_col_
    h.passModel(lp)
    h.run()
    value, level = h.getInfo().objective_function_value, defaultdict(list)   # z_i_s_k: share of train i that waited more than k minutes when it leaves into section s
    for col, x in zip(lp.col_names_, h.getSolution().col_value):
        if x > 1e-6:
            level[tuple(map(int, col.split("_")[1:3]))].append(x)
    places, blocks = {r["place"]: r for r in t(name, "place.csv")}, t(name, "block.csv")
    run = {(r["block"], r["speed"]): r["minutes"] for r in t(name, "minutes.csv")}
    enter = {(r["train"], r["block"]): r["minute"] for r in best(name)}
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.4), sharey=True, layout="constrained")
    waited = 0
    for i, tr in enumerate(t(name, "train.csv"), 1):
        out = tr["direction"] == "out"
        way = blocks if out else blocks[::-1]
        cuts = sorted({round(x, 4) for (j, _), xs in level.items() if j == i for x in xs} | {1.0})
        pieces = [(hi - lo, (hi + lo) / 2) for lo, hi in zip([0] + cuts, cuts)]   # a piece of the train for each step of the staircase
        for ax, parts in ((axes[0], pieces), (axes[1], [(1.0, None)])):
            for share, mark in parts:
                xs, ys, now, section, before = [], [], tr["ready_minute"], 1, 0
                for n, b in enumerate(way):
                    a, z = (b["from_place"], b["to_place"]) if out else (b["to_place"], b["from_place"])
                    if mark is None:
                        start = enter[tr["train"], b["block"]]
                    else:
                        section += n > 0 and places[a]["trains_can_wait"] == 1
                        wait = sum(x > mark for x in level[i, section])
                        start, before = now + wait - before, wait
                    if start > now:
                        ax.plot([now, start], [places[a]["mile"]] * 2, color=ORANGE, lw=5, alpha=.45 if share < 1 else 1, solid_capstyle="round", zorder=4, clip_on=False)
                        waited += (start - now) * share if mark is not None else 0
                    now = start + run[b["block"], tr["speed"]]
                    xs += [start, now]
                    ys += [places[a]["mile"], places[z]["mile"]]
                ax.plot(xs, ys, color="#84b9f3" if share < 1 else "#0e3d7e", lw=1.5 if share < 1 else 2, ls=(0, (4, 1.6)) if share < 1 else "-", zorder=3)
    assert abs(waited - value) < .01                                      # the picture waits as long as the linear program says
    whole = min(json.loads(p.read_text(encoding="utf-8"))["value"] for p in (ROOT / "results").glob(f"{name}--*.json"))
    for ax, title in zip(axes, (f"Linear program: half trains, {value:g} minutes", f"Whole trains: {whole:g} minutes")):
        for b in blocks:
            if b["tracks"] == 1:
                ax.axhspan(places[b["from_place"]]["mile"], places[b["to_place"]]["mile"], color=FAINT, lw=0)
        ax.set_xlim(0, 960)
        ax.set_ylim(0, max(p["mile"] for p in places.values()))
        ax.set_xticks(range(0, 961, 120), [f"{h} h" for h in range(0, 17, 2)])
        ax.set_title(title)
    axes[0].set_ylabel("mile")
    axes[0].plot([], [], color="#84b9f3", lw=1.8, ls=(0, (4, 1.6)), label="half a train")
    axes[0].plot([], [], color="#0e3d7e", lw=2, label="a whole train")
    axes[0].plot([], [], color=ORANGE, lw=5, label="waits")
    fig.legend(frameon=False, loc="outside upper center", ncols=3, fontsize=15, columnspacing=2)
    save(fig, "halves")


def lines():
    """the lines with trains, one row for each: linear program, lower bound, best plan"""
    linear = {r["test"]: r["linear_program"] for r in table(ROOT / "results/passport.csv")}
    rows = []
    for c in catalog["tests"]:
        if c["name"].startswith("freight-06-time-"):
            blocks = t(c["name"], "block.csv")
            single = sum(b["miles"] for b in blocks if b["tracks"] == 1) / sum(b["miles"] for b in blocks)
            rows.append((c, single, linear.get(c["name"], ""), pages.floor_of(c), len(t(c["name"], "train.csv"))))
    rows.sort(key=lambda r: ((r[2] or r[3] * .999) / r[0]["best"]))
    fig, ax = plt.subplots(figsize=(13.2, 6.9), layout="constrained")
    for y, (c, single, lp, low, n) in enumerate(rows):
        ax.barh(y, 100, height=.56, color="#f9c5a8", zorder=1)
        ax.barh(y, 100 * low / c["best"], height=.56, color="#cce3fd", zorder=2)
        if lp != "":
            ax.barh(y, 100 * lp / c["best"], height=.56, color=BLUE, zorder=3)
            ax.text(100 * lp / c["best"] - 1, y, f"{lp:g}" if lp % 1 == 0 else f"{lp:.1f}", ha="right", va="center", color="white", fontsize=13, zorder=4)
        ax.text(101.5, y, f"{c['best']:,.0f}", va="center", fontsize=14)
        ax.text(112, y, f"{n}", va="center", ha="center", fontsize=14, color=SOFT)
        ax.text(121, y, f"{100 * single:.0f}%", va="center", ha="center", fontsize=14, color=SOFT)
    for x, text, side in ((101.5, "best\nplan", "left"), (112, "trains", "center"), (121, "single\ntrack", "center")):
        ax.text(x, -.75, text, fontsize=13, color=SOFT, ha=side, va="bottom")
    ax.set_yticks(range(len(rows)), [PLACES[r[0]["name"].split("-", 3)[3]] for r in rows], color=INK, fontsize=14)
    ax.set_ylim(len(rows) - .5, -1.6)
    ax.set_xlim(0, 126)
    ax.set_xticks([0, 25, 50, 75, 100], ["0", "25%", "50%", "75%", "100%"])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("minutes that all trains wait, as a share of the best plan", loc="left")
    for color, text in ((BLUE, "linear program"), ("#cce3fd", "proven with whole trains"), ("#f9c5a8", "open")):
        ax.barh([0], [0], color=color, label=text)
    fig.legend(frameon=False, loc="outside upper center", ncols=3, fontsize=15, columnspacing=2)
    save(fig, "lines")


PLACES = {"moffat": "Denver, Glenwood Springs", "gulf": "Temple, Galveston", "champaign": "Champaign, Centralia", "havre": "Havre, Wolf Point", "pittsburg": "Pittsburg, Heavener",
          "texas": "Hearne, San Antonio", "columbia": "Spokane, Pasco", "crescent": "Knoxville, Birmingham", "clovis-day": "Belen, Clovis, whole day", "clovis": "Belen, Clovis", "waynoka": "Amarillo, Waynoka", "bluefield": "Portsmouth, Bluefield"}

PARTS = {"banner": banner, "world": world, "structure": structure, "apart": apart, "bounds": bounds, "halves": halves, "lines": lines, "names": names, "grid": grid, "cities": cities}

if __name__ == "__main__":
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
