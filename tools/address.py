"""The number of a test, and the scheduling map.

    4013031-T05-4-01
    |       |   | |
    |       |   | the first test of this kind at this place
    |       |   size: digits in the number of columns of its model (4 = thousands), 0 without a model
    |       category: mode of transport and question, one square of the map
    place: the smallest S2 square, 140 km wide or larger, that holds all of it

The place works like the tile numbers of a web map. The first digit is one of the 6 sides of the globe, every further digit one of 4 quarters. So
two numbers that begin alike are near each other, and a longer common beginning means nearer. 9 is a test on more than one side of the globe.
The other way round it can fail: two neighbors on both sides of an edge have different numbers. `find` therefore looks at every place of a test.

A number is given once and never changes, also if a new version of the test has a larger model. A second category is named only if the answer of the test
decides that question too.

    python grade.py find 401                everything in this part of the world
    python grade.py find T05                one square of the map, main or second category
    python grade.py find F                  everything about freight rail
    python grade.py find "choose columns"   every test with this kind of model
"""
import s2

MODES = dict(T="city transit", D="on demand", R="passenger rail", F="freight rail", L="trucks", A="air", S="sea", X="between modes", E="robots", C="road")
ASKS = ("who travels", "timetable", "track or gate", "vehicles", "control", "drivers and crews")
WIDE = ("place", "line", "network", "region")
FORMS = {"queue": "a queue that is worked out minute by minute", "path": "a shortest path through time and space", "time steps": "one column for every start in every minute", "assignment": "each thing gets one place, some pairs exclude each other",
         "choose columns": "set partitioning: each column is a whole tour or duty", "matching": "pairs of a run before and a run after", "intervals": "stays on a time axis that share gates", "network design": "open a link for a fixed cost, then send flow through it"}
LEVEL = 6


def place(cells):
    """S2 tokens -> digits of the smallest square of level 6 or larger that holds all of them"""
    ways = [s2.path(s2.parent(s2.from_token(c), LEVEL)) for c in cells]
    same = ways[0]
    for w in ways:
        while not w.startswith(same):
            same = same[:-1]
    return same or "9"


def begin(about, columns):
    """the number without its last part"""
    return f"{place([q['s2'] for q in about['places']])}-{about['cell']}-{len(str(columns)) if columns else 0}-"


def fits(about, words):
    """does the test answer to these words of `find`? A place counts if one of the places of the test lies in that square"""
    cells = [about["cell"], *about.get("also", [])]
    def one(w):
        if w.isdigit():
            return about["number"].startswith(w) or any(s2.path(s2.from_token(q["s2"])).startswith(w) for q in about["places"])
        return any(c.startswith(w.upper()) for c in cells) or about["number"].startswith(w) or w.lower() == about.get("form", "")
    return all(map(one, words))


def draw(tests):
    """the map as a picture: 10 modes, 6 questions, 4 sizes"""
    a, x0, y0, s = [], 150, 86, 26
    X = lambda k: x0 + (k - 1) * s + (k - 1) // 4 * 14
    end = X(24) + s
    text = lambda x, y, t, size=13, more="": a.append(f'<text x="{x}" y="{y}" font-size="{size}" {more}>{t}</text>')
    main, second = {}, {}
    for t in tests:
        main.setdefault(t["cell"], []).append(t)
        for c in t.get("also") or []:
            second.setdefault(c, []).append(t)
    text(0, 22, "Scheduling map: which question, for which mode", 17, 'font-weight="600"')
    for q, ask in enumerate(ASKS):
        text(X(q * 4 + 1), 52, ask, 12, 'font-weight="600"')
        for w, wide in enumerate("PLNR"):
            text(X(q * 4 + 1 + w) + s / 2, 74, wide, 11, 'text-anchor="middle" fill="#5a6270"')
    for m, (letter, mode) in enumerate(MODES.items()):
        y = y0 + m * (s + 4)
        text(0, y + 18, f"{letter}  {mode}")
        for k in range(1, 25):
            c = f"{letter}{k:02d}"
            full, ring = main.get(c), second.get(c)
            style = 'fill="#1f5fa8" stroke="#1f5fa8"' if full else 'fill="#dbe8f6" stroke="#1f5fa8" stroke-dasharray="3 2"' if ring else 'fill="#f3f4f6" stroke="#d3d7dd"'
            what = ", ".join(t["name"] for t in (full or [])) or ("also: " + ", ".join(t["name"] for t in ring) if ring else "open")
            a.append(f'<rect x="{X(k)}" y="{y}" width="{s - 3}" height="{s - 3}" rx="3" {style}><title>{c}: {what}</title></rect>')
            if full or ring:
                text(X(k) + (s - 3) / 2, y + 16, (f"{len(full)}+{len(ring)}" if ring else len(full)) if full else len(ring), 12, f'text-anchor="middle" fill="{"#ffffff" if full else "#1f5fa8"}" font-weight="600"')
    y = y0 + 10 * (s + 4) + 18
    for x, style, words in ((0, 'fill="#1f5fa8" stroke="#1f5fa8"', "main category, with the number of tests"), (290, 'fill="#dbe8f6" stroke="#1f5fa8" stroke-dasharray="3 2"', "second category of a test"), (490, 'fill="#f3f4f6" stroke="#d3d7dd"', "open")):
        a.append(f'<rect x="{x}" y="{y - 12}" width="15" height="15" rx="2" {style}/>')
        text(x + 22, y, words, 12)
    text(560, y, "P place, L line, N network, R region", 12)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -4 {end + 24} {y + 16}" font-family="Helvetica, Arial, sans-serif" fill="#1d232b">\n<rect x="-12" y="-4" width="{end + 24}" height="{y + 16}" fill="#ffffff"/>\n' + "\n".join(a) + "\n</svg>\n"
