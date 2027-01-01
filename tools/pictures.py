"""One picture for every test, drawn from its tables and its best stored plan. Nothing is drawn by hand.

    python tools/pictures.py                     all pictures, into the folder pictures
    python tools/pictures.py metro-06-time-line  one of them

Needs matplotlib and Pillow.
"""
import csv, json, math, sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Polygon, Rectangle

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "judge"), str(ROOT / "models"), str(ROOT / "tools")]
OUT = ROOT / "pictures"
INK, SOFT, GRID, FAINT = "#191919", "#666666", "#e7e7e7", "#f1f3f5"
BLUE, ORANGE, AQUA, YELLOW, GREEN, RED, VIOLET = "#257de0", "#f47230", "#00b894", "#f2a600", "#008a17", "#ec4647", "#6a4ce2"
BLUES = LinearSegmentedColormap.from_list("blues", ["#f4f8fe", "#cce3fd", "#84b9f3", "#257de0", "#0e3d7e", "#08244c"])
LINE = {"Yellow": "#f2c200", "Orange": ORANGE, "Green": "#3aa655", "Red": RED, "Blue": BLUE, "Beige": "#b9a77c", "Grey": "#9c9c9c"}

font = "Inter" if any(f.name == "Inter" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({"font.family": font, "font.size": 15, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#c2c2c2",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 1, "xtick.major.size": 0, "ytick.major.size": 0, "axes.titlesize": 19, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.titlepad": 14, "figure.facecolor": "white"})


def table(path):
    def cell(x):
        try:
            return int(x)
        except ValueError:
            try:
                return float(x)
            except ValueError:
                return x
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: cell(v) for k, v in r.items()} for r in csv.DictReader(f)]


def t(name, file):
    return table(ROOT / "tests" / name / file)


def plan(name, method=None):
    return t(name, "simple.csv") if method is None else table(ROOT / "results" / "answers" / f"{name}--{method}.csv")


def about(name):
    return json.loads((ROOT / "tests" / name / "test.json").read_text(encoding="utf-8"))


def best(name):
    """the answer with the best value that is stored for a test"""
    rs = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "results").glob(f"{name}--*.json")]
    rs = [r for r in rs if r["test"] == name]
    return table(ROOT / "results" / min(rs, key=lambda r: r["value"])["answer"]) if rs else t(name, "simple.csv")


def city_of(name):
    return about(name)["place"].split(",")[0]


def numbers(name):
    return {k: v["value"] for k, v in json.loads((ROOT / "tests" / name / "test.json").read_text(encoding="utf-8"))["numbers"].items()}


def canvas(w=10, h=5.625):
    return plt.subplots(figsize=(w, h), layout="constrained")


def save(fig, name, colors=128, dpi=None):
    from PIL import Image
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=dpi or (160 if name in TESTS or not (ROOT / "tests" / name).exists() else 100))
    plt.close(fig)
    image = Image.open(path).convert("RGB").quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    image.save(path, optimize=True)
    print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


def clock(ax, lo, hi, step=120, which="x"):
    first = math.ceil(lo / step) * step
    ticks = list(range(first, int(hi) + 1, step))
    names = [f"{(m // 60) % 24}:{m % 60:02d}" for m in ticks]
    (ax.set_xticks if which == "x" else ax.set_yticks)(ticks, names)


# ---- rail lines: every train is one line through space and time

def line(name, title, until=None):
    places, blocks = {r["place"]: r for r in t(name, "place.csv")}, t(name, "block.csv")
    run = {(r["block"], r["speed"]): r["minutes"] for r in t(name, "minutes.csv")}
    enter = {(r["train"], r["block"]): r["minute"] for r in best(name)}
    fig, ax = canvas()
    for b in blocks:                                                     # single track is shaded
        if b["tracks"] == 1:
            ax.axhspan(places[b["from_place"]]["mile"], places[b["to_place"]]["mile"], color=FAINT, lw=0)
    ends = [0]
    for tr in t(name, "train.csv"):
        out, xs, ys, now = tr["direction"] == "out", [], [], tr["ready_minute"]
        for n, b in enumerate(blocks if out else blocks[::-1]):
            a, z = (b["from_place"], b["to_place"]) if out else (b["to_place"], b["from_place"])
            start = enter[tr["train"], b["block"]]
            if start > now and n:
                ax.plot([now, start], [places[a]["mile"]] * 2, color=ORANGE, lw=5, solid_capstyle="round", zorder=4)
            if start > now and not n:
                ax.plot([now, start], [places[a]["mile"]] * 2, color=ORANGE, lw=5, solid_capstyle="round", zorder=4, clip_on=False)
            end = start + run[b["block"], tr["speed"]]
            xs += [start, end]
            ys += [places[a]["mile"], places[z]["mile"]]
            now = end
        ends.append(now)
        ax.plot(xs, ys, color=BLUE if out else "#0e3d7e", lw=1.7, zorder=3)
    ax.set_xlim(0, max(ends))
    ax.set_ylim(0, max(p["mile"] for p in places.values()))
    ax.set_xticks(range(0, int(max(ends)) + 1, 120), [f"{h} h" for h in range(0, int(max(ends)) // 60 + 1, 2)])
    ax.set_ylabel("mile")
    ax.set_title(title)
    save(fig, name)


# ---- days of work: one row for every vehicle, driver, crew or gate

def days(name, title, rows, color, xlim, height=.82, step=180):
    fig, ax = canvas()
    boxes = defaultdict(list)
    for y, row in enumerate(rows):
        for a, z, kind in row:
            boxes[kind].append(Rectangle((a, y + (1 - height) / 2), max(z - a, .5), height))
    for kind, b in boxes.items():
        ax.add_collection(PatchCollection(b, facecolor=color[kind], edgecolor="none"))
    ax.set_xlim(*xlim)
    ax.set_ylim(len(rows), 0)
    clock(ax, *xlim, step)
    ax.set_title(title)
    return fig, ax


def buses(name="bus-15-vehicle-phoenix"):
    trips, rows = {r["trip_id"]: r for r in t(name, "trip.csv")}, defaultdict(list)
    for r in best(name):
        x = trips[r["trip_id"]]
        rows[r["vehicle"]].append((x["start_minute"], x["end_minute"], "trip"))
    rows = sorted((sorted(v) for v in rows.values()), key=lambda v: (v[0][0], v[-1][1]))
    many, one = {"ferry": ("ships", "ship"), "rail": ("train sets", "train set")}.get(name.split("-")[0], ("buses", "bus"))
    fig, ax = days(name, f"{len(rows)} {many}, {len(trips):,} trips, one day in {city_of(name).replace(' metropolitan area', '')}", rows, {"trip": BLUE}, (min(v[0][0] for v in rows), max(v[-1][1] for v in rows)), 1 if len(rows) > 300 else .84)
    ax.set_ylabel(f"one row for each {one}")
    ax.set_yticks([])
    save(fig, name)


def drivers():
    name = "metro-23-driver-network"
    runs, rows = {r["trip_id"]: r for r in t(name, "run.csv")}, defaultdict(list)
    for r in plan(name, "whole-days"):
        x = runs[r["trip_id"]]
        rows[r["driver"]].append((x["departure_min"], x["arrival_min"], x["line"]))
    rows = sorted((sorted(v) for v in rows.values()), key=lambda v: (v[0][0], v[-1][1]))
    fig, ax = days(name, f"{len(rows)} drivers, {len(runs)} runs, nobody longer than ten hours", rows, LINE, (min(v[0][0] for v in rows), max(v[-1][1] for v in rows)))
    ax.set_ylabel("one row for each driver")
    ax.set_yticks([])
    save(fig, name)


def chains():
    name = "metro-21-driver-station"
    runs = {r["trip_id"]: r for r in t(name, "run.csv")}
    after = {r["arrival_trip"]: r["departure_trip"] for r in plan(name, "highs")}
    rows = []
    for first in set(runs) - set(after.values()):
        row, x = [], first
        while x is not None:
            row.append((runs[x]["departure_min"], runs[x]["arrival_min"], runs[x]["line"]))
            x = after.get(x)
        rows.append(row)
    rows.sort(key=lambda v: (v[0][0], v[-1][1]))
    fig, ax = days(name, f"Every run finds the next one: only {len(rows)} fresh starts", rows, LINE, (min(v[0][0] for v in rows), max(v[-1][1] for v in rows)))
    ax.set_ylabel("one row for each chain")
    ax.set_yticks([])
    save(fig, name)


def crews(name="rail-23-crew-boston"):
    runs, rows, seen = {r["trip_id"]: r for r in t(name, "run.csv")}, defaultdict(list), set()
    for r in best(name):
        x = runs[r["trip_id"]]
        rows[r["crew"]].append((x["departure_min"], x["arrival_min"], "ride" if r["trip_id"] in seen else "work"))
        seen.add(r["trip_id"])
    rows = sorted((sorted(v) for v in rows.values()), key=lambda v: (v[0][0], v[-1][1]))
    fig, ax = days(name, f"{len(rows)} {'crews' if name.startswith('rail') else 'drivers'}, {len(runs):,} {'trains' if name.startswith('rail') else 'trips'}, {city_of(name).replace('Greater ', '')}", rows, {"work": BLUE, "ride": "#c2c2c2"}, (min(v[0][0] for v in rows), max(v[-1][1] for v in rows)))
    ax.set_ylabel(f"one row for each {'crew' if name.startswith('rail') else 'driver'}")
    ax.set_yticks([])
    ax.scatter([], [], marker="s", s=120, color=BLUE, label="works")
    ax.scatter([], [], marker="s", s=120, color="#c2c2c2", label="rides along")
    ax.legend(loc="lower left", frameon=False)
    save(fig, name)


def gates(name="airport-gates-san-francisco"):
    stays, rows = {r["stay"]: r for r in t(name, "stay.csv")}, defaultdict(list)
    for r in best(name):
        x = stays[r["stay"]]
        a = x["arrival_minute"] if x["arrival_minute"] != "" else 0
        z = x["departure_minute"] if x["departure_minute"] != "" else 1440
        rows[r["gate"]].append((a + r["arrival_shift"], z + r["departure_shift"], "night" if "" in (x["arrival_minute"], x["departure_minute"]) else "day"))
    rows = sorted((sorted(v) for v in rows.values()), key=lambda v: v[0])
    fig, ax = days(name, f"{len(stays)} stays on {len(rows)} gates, {city_of(name).replace(' International Airport', '').replace(' airport', '')}", rows, {"day": BLUE, "night": "#9dc8f7"}, (0, 1440), .78, 240)
    ax.set_ylabel("one row for each gate")
    ax.set_yticks([])
    save(fig, name)


def yards():
    name = "metro-09-track-yard"
    arrive, leave, rows = {r["arrival_id"]: r for r in t(name, "arrival.csv")}, {r["departure_id"]: r for r in t(name, "departure.csv")}, defaultdict(list)
    for r in plan(name, "highs"):
        if r["track"] != "":
            a, z = arrive[r["arrival_id"]], leave[r["departure_id"]]
            rows[a["yard"], r["track"]].append((a["minute"], z["minute"] + 1440, a["line"]))
    order = sorted(rows, key=lambda k: (k[0], min(rows[k])))
    lo, hi = min(x[0] for v in rows.values() for x in v), max(x[1] for v in rows.values() for x in v)
    fig, ax = days(name, f"{sum(map(len, rows.values()))} of {len(arrive)} trains sleep on {len(rows)} tracks of 4 yards", [], LINE, (lo, hi))
    y, last = 0, None
    for k in order:                                                      # two trains on one dead-end track share the row
        if last not in (None, k[0]):
            y += .8
        if last != k[0]:
            ax.text(lo - 8, y + .5 * sum(q[0] == k[0] for q in order), k[0], ha="right", va="center", color=SOFT)
        n = len(rows[k])
        for i, (a, z, c) in enumerate(sorted(rows[k])):
            ax.add_patch(Rectangle((a, y + .08 + i * .84 / n), z - a, .84 / n - (.06 if n > 1 else 0), color=LINE[c], lw=0))
        y, last = y + 1, k[0]
    ax.set_ylim(y, 0)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    save(fig, name)


def vans():
    name = "metro-13-vehicle-station"
    c, minutes, tours = numbers(name), {(r["train"], r["from_rider"], r["to_rider"]): r["minutes"] for r in t(name, "minutes.csv")}, defaultdict(list)
    for r in plan(name, "cuts-and-cases"):
        tours[r["train"], r["tour"]].append((r["position"], r["rider"]))
    fig, ax = canvas()
    y, hues = 0, [BLUE, ORANGE, AQUA]
    trains = sorted({k[0] for k in tours})
    for n, train in enumerate(trains):
        mine, start = [], y
        for k, stops in tours.items():
            if k[0] == train:
                way = [i for _, i in sorted(stops)]
                clock_back, at = 0, []
                for a, b in reversed(list(zip(way, way[1:] + [0]))):
                    clock_back -= minutes[train, a, b] + c["stop_min"]
                    at.append(clock_back)
                mine.append((at[-1] - minutes[train, 0, way[0]], at))
        for begin, at in sorted(mine):
            ax.plot([begin, 0], [y, y], color=hues[n], lw=2.2, alpha=.45)
            ax.scatter(at, [y] * len(at), color=hues[n], s=42, zorder=3, edgecolor="white", lw=.8)
            y += 1
        ax.text(1.2, (start + y - 1) / 2, f"train\n{train}", va="center", color=INK)
        y += 1.2
    ax.axvline(0, color=INK, lw=1.5)
    ax.set_ylim(y - .6, -1)
    ax.set_xlim(None, 6)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("minutes before the van reaches the station")
    ax.set_title(f"{len(tours)} van tours bring 108 riders to three trains")
    save(fig, name)


def tunnel():
    name = "metro-05-time-station"
    at, rows = {r["trip_id"]: r["minute"] for r in plan(name, "highs")}, t(name, "train.csv")
    lo, hi = 16 * 60, 18 * 60 + 30
    fig, ax = canvas()
    branches = sorted({r["branch"] for r in rows})
    for r in rows:
        a, z = r["ready_minute"], at[r["trip_id"]]
        if lo <= a < hi - 2:
            y = 1.25 + .32 * branches.index(r["branch"])
            late = z - a >= 1
            ax.plot([a, a, z], [y, 1, 0], color=ORANGE if late else BLUE, lw=2.4 if late else 1.7, alpha=.95, zorder=3 if late else 2, solid_joinstyle="round")
            ax.scatter([a], [y], s=26, color=ORANGE if late else BLUE, zorder=4)
            ax.scatter([z], [0], s=26, color=INK, zorder=5)
    for i, b in enumerate(branches):
        ax.text(lo - 3, 1.25 + .32 * i, f"from the {b}", ha="right", va="center", color=SOFT)
    ax.text(lo - 3, 0, "into the tunnel", ha="right", va="center", color=SOFT)
    ax.set_xlim(lo, hi)
    ax.set_ylim(-.12, 1.25 + .32 * len(branches) - .1)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    clock(ax, lo, hi, 30)
    ax.plot([], [], color=BLUE, lw=2.4, label="goes at once")
    ax.plot([], [], color=ORANGE, lw=2.4, label="waits for another train")
    ax.legend(loc="lower right", bbox_to_anchor=(1.01, .97), ncols=2, frameon=False, fontsize=13, handlelength=1.5, columnspacing=1.2)
    ax.set_title("Two branches, one tunnel")
    save(fig, name)


def crowded():
    name = "metro-06-time-line"
    c, ends = numbers(name), {r["direction"]: r for r in t(name, "end.csv")}
    go, come = defaultdict(list), defaultdict(dict)
    for r in plan(name, "minimum-cuts"):
        go[r["direction"]].append(r["minute"])
    for r in t(name, "riders.csv"):
        come[r["direction"]][r["minute"]] = r["riders"]
    fig, (ax, low) = plt.subplots(2, 1, figsize=(10, 5.625), layout="constrained", sharex=True, height_ratios=[2, 1.15])
    for d, hue in ((1, BLUE), (2, "#0e3d7e")):
        for m in go[d]:
            e = m + ends[d]["minutes_to_other_end"]
            ax.plot([m, e], [0, 1] if d == 1 else [1, 0], color=hue, lw=1.35)
    ax.set_yticks([0, 1], ["Antioch", "San Francisco"])
    ax.set_ylim(0, 1)
    ax.spines["left"].set_visible(False)
    for d, hue in ((1, BLUE), (2, "#0e3d7e")):
        queue, q, leaves = 0, [], set(go[d])
        for m in range(c["last_minute"] + 1):
            queue += come[d].get(m, 0)
            if m in leaves:
                queue = max(0, queue - c["places"])
            q.append(queue)
        low.fill_between(range(len(q)), q, color=hue, alpha=.75, lw=0, step="post")
    low.axhline(c["places"], color=ORANGE, lw=1.6)
    low.text(1440, c["places"] * 1.08, "one full train", color=INK, ha="right", va="bottom", fontsize=13)
    low.set_ylabel("riders waiting")
    low.set_xlim(230, 1440)
    low.set_ylim(0, None)
    clock(low, 230, 1440, 180)
    ax.set_title(f"19 trains, 76,501 riders, {len(go[1]) + len(go[2])} runs on one crowded day")
    save(fig, name)


def holding():
    name = "metro-17-control-station"
    c, held = numbers(name), {r["trip_id"]: r["hold_minutes"] for r in plan(name, "highs")}
    rows = t(name, "train.csv")
    before = [b["ready_minute"] - a["ready_minute"] for a, b in zip(rows, rows[1:])]
    out = [r["ready_minute"] + held[r["trip_id"]] for r in rows]
    after = [b - a for a, b in zip(out, out[1:])]
    fig, ax = canvas()
    x = [r["ready_minute"] for r in rows[1:]]
    ax.vlines(x, before, after, color="#d0d5db", lw=2)
    ax.scatter(x, before, s=52, facecolor="white", edgecolor=ORANGE, lw=1.8, zorder=3, label="as the trains come")
    ax.scatter(x, after, s=52, color=BLUE, zorder=4, label="after holding some of them")
    clock(ax, min(x), max(x), 180)
    ax.set_ylabel("minutes to the train before")
    ax.set_ylim(0, None)
    ax.legend(frameon=False, loc="upper center", ncols=2)
    ax.set_title("A short hold evens out the gaps")
    save(fig, name)


def riders():
    name = "metro-01-riders-station"
    rows = t(name, "riders_by_hour.csv")
    dates, hours = sorted({r["date"] for r in rows}), sorted({r["hour"] for r in rows})
    grid = [[0] * len(dates) for _ in hours]
    for r in rows:
        grid[hours.index(r["hour"])][dates.index(r["date"])] = r["riders"]
    fig, ax = canvas()
    im = ax.imshow(grid, aspect="auto", cmap=BLUES, interpolation="nearest")
    ax.set_yticks([i for i, h in enumerate(hours) if h % 3 == 0], [f"{h}:00" for h in hours if h % 3 == 0])
    firsts = [i for i, d in enumerate(dates) if i == 0 or d[:7] != dates[i - 1][:7]]
    names = dict(zip("01 02 03 04 05 06 07 08 09 10 11 12".split(), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()))
    ax.set_xticks(firsts, [f"{names[dates[i][5:7]]} {dates[i][:4]}" for i in firsts], ha="left")
    bar = fig.colorbar(im, ax=ax, pad=.015, shrink=.9)
    bar.outline.set_visible(False)
    bar.set_label("riders in the hour")
    ax.set_title(f"{len(dates)} days, hour by hour: when does the platform fill up?")
    save(fig, name)


# ---- freight cars on the map

def rail_map(name, title=None):
    yards = {r["yard_id"]: r for r in t(name, "yard.csv")}
    groups, flow, through = {r["group_id"]: r for r in t(name, "group.csv")}, defaultdict(int), defaultdict(int)
    title = title or f"{sum(g['cars'] for g in groups.values()):,} freight cars, {len(yards)} yards"
    for r in best(name):
        flow[r["from_yard"], r["to_yard"]] += groups[r["group_id"]]["cars"]
        if r["step"] > 1:
            through[r["from_yard"]] += groups[r["group_id"]]["cars"]
    k = math.cos(math.radians(38))
    fig, ax = canvas()
    for ring in json.loads((ROOT / "tools/maps/states.json").read_text()):
        ax.add_patch(Polygon([(x * k, y) for x, y in ring], facecolor="#f4f5f6", edgecolor="#d9dde1", lw=.8))
    most = max(flow.values())
    for (a, b), cars in sorted(flow.items(), key=lambda q: -q[1]):
        x1, y1, x2, y2 = yards[a]["lon"] * k, yards[a]["lat"], yards[b]["lon"] * k, yards[b]["lat"]
        mx, my, dx, dy = (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1
        cx, cy = mx - dy * .16, my + dx * .16
        pts = [((1 - s) ** 2 * x1 + 2 * s * (1 - s) * cx + s * s * x2, (1 - s) ** 2 * y1 + 2 * s * (1 - s) * cy + s * s * y2) for s in [i / 30 for i in range(31)]]
        ax.plot(*zip(*pts), color=BLUE, lw=.8 + 6.5 * (cars / most), alpha=.62, solid_capstyle="round", zorder=3)
    top = max(through.values(), default=1)
    for y, r in yards.items():
        n = through.get(y, 0)
        ax.scatter([r["lon"] * k], [r["lat"]], s=26 + 420 * n / top, color=ORANGE if n else INK, edgecolor="white", lw=1.1, zorder=5)
    lon, lat = [r["lon"] * k for r in yards.values()], [r["lat"] for r in yards.values()]
    ax.set_xlim(min(lon) - 2, max(lon) + 2)
    ax.set_ylim(min(lat) - 1.6, max(lat) + 1.6)
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    ax.scatter([], [], s=150, color=ORANGE, label="cars change trains here")
    ax.plot([], [], color=BLUE, lw=5, alpha=.62, label="a block of cars")
    ax.legend(frameon=False, loc="lower left")
    ax.set_title(title)
    save(fig, name)


# ---- traffic lights

def light(name, method=None, title=None):
    from core import Test
    from kinds import signal_rules
    test = Test(ROOT / "tests" / name)
    step = test.numbers["step_seconds"]
    T, phases, groups, clear, short = signal_rules(test)

    def waiting(rows):
        total, before = [0] * T, None
        lit = [[False] * T for _ in groups]
        for r in rows:
            a, b = r["green_from"] // step, r["green_until"] // step
            for g, on in zip(groups, lit):
                if r["phase"] in g["green_in"]:
                    for s in range(before[1] if before and before[0] in g["green_in"] else a, b):
                        on[s] = True
            before = r["phase"], b
        for g, on in zip(groups, lit):
            queue = 0
            for s in range(T):
                queue += g["come"][s]
                if on[s]:
                    queue -= min(queue, g["lanes"])
                total[s] += queue
        return total

    fig, (ax, low) = plt.subplots(2, 1, figsize=(10, 5.625), layout="constrained", sharex=True, height_ratios=[1.25, 1])
    good, simple = best(name), plan(name)
    title = title or about(name)["title"].split(": ")[-1]
    at = {p: i for i, p in enumerate(phases)}
    for p in phases:
        ax.axhline(at[p], color=GRID, lw=1, zorder=0)
    for r, n in zip(good, good[1:] + [None]):
        ax.plot([r["green_from"], r["green_until"]], [at[r["phase"]]] * 2, color=GREEN, lw=9 if len(phases) < 5 else 7, solid_capstyle="butt", zorder=3)
        if n:
            ax.plot([r["green_until"], n["green_from"]], [at[r["phase"]], at[n["phase"]]], color="#9aa3ad", lw=1.4, zorder=2)
    ax.set_yticks(range(len(phases)), [f"phase {p}" for p in phases])
    ax.set_ylim(len(phases) - .5, -.5)
    ax.spines["left"].set_visible(False)
    x = [s * step for s in range(T)]
    low.step(x, waiting(simple), color=ORANGE, lw=2, label="a rule: most waiting cars first")
    low.fill_between(x, waiting(good), color=BLUE, alpha=.28, lw=0, step="pre")
    low.step(x, waiting(good), color=BLUE, lw=2, label="best known plan")
    low.set_ylabel("cars waiting")
    low.set_ylim(0, None)
    low.set_xlim(0, T * step)
    gap = 60 if T * step <= 300 else 120
    low.set_xticks(range(0, T * step + 1, gap), [f"{s // 60} min" for s in range(0, T * step + 1, gap)])
    low.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, .93), ncols=2)
    low.set_ylim(0, max(max(waiting(simple)), max(waiting(good))) * 1.12)
    ax.set_title(title)
    save(fig, name)


TESTS = {
    "airport-gates-san-francisco": gates,
    "bus-15-vehicle-phoenix": buses,
    "freight-03-blocks-ras2026": lambda: rail_map("freight-03-blocks-ras2026", "64,580 freight cars, 23 yards"),
    "freight-03-blocks-ras2026-large": lambda: rail_map("freight-03-blocks-ras2026-large", "174,658 freight cars, 41 yards"),
    "freight-06-time-bluefield": lambda: line("freight-06-time-bluefield", "24 trains meet and pass, Bluefield line"),
    "freight-06-time-clovis": lambda: line("freight-06-time-clovis", "32 trains meet and pass, Clovis line"),
    "freight-06-time-waynoka": lambda: line("freight-06-time-waynoka", "32 trains meet and pass, Waynoka line"),
    "freight-06-time-moffat": lambda: line("freight-06-time-moffat", "10 trains meet and pass, Denver to Glenwood Springs"),
    "freight-06-time-gulf": lambda: line("freight-06-time-gulf", "12 trains meet and pass, Temple to Galveston"),
    "freight-06-time-champaign": lambda: line("freight-06-time-champaign", "20 trains meet and pass, Champaign to Centralia"),
    "freight-06-time-havre": lambda: line("freight-06-time-havre", "16 trains meet and pass, Havre to Wolf Point"),
    "freight-06-time-pittsburg": lambda: line("freight-06-time-pittsburg", "12 trains meet and pass, Pittsburg to Heavener"),
    "freight-06-time-texas": lambda: line("freight-06-time-texas", "24 trains meet and pass, Hearne to San Antonio"),
    "freight-06-time-columbia": lambda: line("freight-06-time-columbia", "24 trains meet and pass, Spokane to Pasco"),
    "freight-06-time-crescent": lambda: line("freight-06-time-crescent", "24 trains meet and pass, Knoxville to Birmingham"),
    "freight-06-time-clovis-day": lambda: line("freight-06-time-clovis-day", "88 trains meet and pass, a whole day, Belen to Clovis"),
    "metro-01-riders-station": riders,
    "metro-05-time-station": tunnel,
    "metro-06-time-line": crowded,
    "metro-09-track-yard": yards,
    "metro-13-vehicle-station": vans,
    "metro-17-control-station": holding,
    "metro-21-driver-station": chains,
    "metro-23-driver-network": drivers,
    "rail-23-crew-boston": crews,
    "road-17-control-mill-us60": lambda: light("road-17-control-mill-us60", "phase-time-walk", "Mill Avenue: a walk through phases and time"),
    "road-17-control-rural-southern": lambda: light("road-17-control-rural-southern", "phase-time-walk", "Rural Road at Southern Avenue: eight phases, still open"),
    "road-17-control-rural-us60": lambda: light("road-17-control-rural-us60", "phase-time-walk", "Rural Road: a walk through phases and time"),
}

KIND = {"fleet": buses, "crew_days": crews, "gates": gates, "blocks": rail_map, "signal": light}


def draw(name):
    TESTS[name]() if name in TESTS else KIND[about(name)["judge"]](name)


if __name__ == "__main__":
    for name in sys.argv[1:] or sorted(p.name for p in (ROOT / "tests").iterdir() if p.is_dir()):
        draw(name)
