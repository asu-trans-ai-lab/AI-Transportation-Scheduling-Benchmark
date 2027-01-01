"""The pictures that show the whole set: banner, world map, structure, gaps, decisions by mode, cities. All of them are drawn from the files here.

    python tools/overview.py            all of them, into the folder pictures
    python tools/overview.py world      one of them

Needs matplotlib and Pillow.
"""
import csv, gzip, json, re, sys
from collections import defaultdict

from pictures import *                                                    # the same colors, fonts and readers
from pictures import ROOT

catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
SHORT = {"airport-gates-san-francisco": "gates, San Francisco", "bus-15-vehicle-phoenix": "buses, Phoenix", "freight-03-blocks-ras2026": "freight cars, 23 yards", "freight-03-blocks-ras2026-large": "freight cars, 41 yards",
         "freight-06-time-bluefield": "trains, Bluefield line", "freight-06-time-clovis": "trains, Clovis line", "freight-06-time-waynoka": "trains, Waynoka line", "metro-05-time-station": "tunnel, Bay Area",
         "metro-06-time-line": "crowded line, Bay Area", "metro-09-track-yard": "yards, Bay Area", "metro-13-vehicle-station": "vans, Dublin", "metro-17-control-station": "holding, Pittsburg", "metro-21-driver-station": "drivers at stations",
         "metro-23-driver-network": "whole days of drivers", "rail-23-crew-boston": "crews, Boston", "road-17-control-mill-us60": "light, Mill and US 60", "road-17-control-rural-southern": "light, Rural and Southern", "road-17-control-rural-us60": "light, Rural and US 60"}


def scores():
    """test -> simple, best, bound, from the table in README or GUIDE that grade.py writes"""
    out = {}
    for file in ("README.md", "TESTS.md"):
        if (ROOT / file).is_file():
            for m in re.finditer(r"^\|[^|]*\| \[([a-z0-9-]+)\]\([^)]*\) \|[^|]*\|[^|]*\| ([\d,.]+) \| ([\d,.]+|-) \| ([\d,.]+) \|", (ROOT / file).read_text(encoding="utf-8"), re.M):
                if m[3] != "-":
                    out[m[1]] = [float(x.replace(",", "")) for x in m.groups()[1:]]
    return out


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
    ax.scatter(*zip(*tests), s=95, marker="D", color=ORANGE, edgecolor="white", lw=1.2, zorder=6)
    ax.set_xlim(-170, 180)
    ax.set_ylim(-57, 78)
    ax.set_aspect(1.25)
    ax.axis("off")
    ax.scatter([], [], s=110, marker="D", color=ORANGE, label="a test of this set")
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


def gaps():
    found = scores()
    names = sorted(found, key=lambda n: (found[n][1] - found[n][2], found[n][0] / found[n][1]))
    fig, ax = plt.subplots(figsize=(11.5, 7.4), layout="constrained")
    for y, n in enumerate(names):
        simple, best, low = found[n]
        ax.plot([100 * low / best, 100 * simple / best], [y, y], color="#dfe3e8", lw=5, solid_capstyle="round", zorder=1)
        ax.scatter(100 * simple / best, y, s=95, facecolor="white", edgecolor=SOFT, lw=2, zorder=3)
        if low < best:
            ax.plot([100 * low / best, 100], [y, y], color=ORANGE, lw=5, zorder=2)
            ax.scatter(100 * low / best, y, s=110, marker="|", color=ORANGE, lw=4, zorder=4)
            ax.text(100 * (low / best) ** .5, y - .3, f"gap {100 * (best - low) / best:.1f}%", ha="center", va="bottom", color=INK, fontsize=14)
        ax.scatter(100, y, s=125, color=BLUE, zorder=5)
        ax.text(100 * simple / best * 1.06, y, f"+{100 * (simple - best) / best:,.0f}%" if simple / best > 1.005 else "+<1%", va="center", color=SOFT, fontsize=13)
    ax.set_xscale("log")
    ax.set_xticks([50, 100, 200, 500, 1000], ["50", "100", "200", "500", "1000"])
    ax.minorticks_off()
    ax.set_xlim(44, 2100)
    ax.set_yticks(range(len(names)), [SHORT[n] for n in names], color=INK)
    ax.set_ylim(len(names) - .4, -1.1)
    ax.axvline(100, color="#cce3fd", lw=2, zorder=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("value of the plan, best known plan = 100 (each step to the right doubles)")
    ax.scatter([], [], s=125, color=BLUE, label="best known plan")
    ax.scatter([], [], s=95, facecolor="white", edgecolor=SOFT, lw=2, label="simple plan to start from")
    ax.plot([], [], color=ORANGE, lw=5, label="still open: lower bound to best plan")
    ax.legend(frameon=False, loc="upper right", fontsize=14)
    save(fig, "gaps")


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
    big = sorted((r for r in rows if r["kind"] == "bus"), key=lambda r: -r["trips"])
    seen = set()
    for r in big:
        if r["city"] not in seen and len(seen) < 9:
            seen.add(r["city"])
            up = len(seen) % 2
            ax.annotate(r["city"], (r["trips"], r["vehicles"]), xytext=(-9, 7) if up else (9, -5), textcoords="offset points", ha="right" if up else "left", va="bottom" if up else "top", fontsize=12.5, color=INK, zorder=5)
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


PARTS = {"banner": banner, "world": world, "structure": structure, "gaps": gaps, "grid": grid, "cities": cities}

if __name__ == "__main__":
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
