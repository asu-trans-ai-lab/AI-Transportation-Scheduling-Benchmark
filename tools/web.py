"""Writes index.html, the web page of this set: the template tools/web/page.html with the numbers of catalog.json, a plan to replay, and the cities.

    python tools/web.py

Python only. The page needs the folder pictures next to it, nothing from other places.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUP = {"T": "City transit", "D": "City transit", "X": "City transit", "R": "Railways", "F": "Railways", "A": "Airport", "C": "Traffic lights", "S": "Ferries"}
LINE = "freight-06-time-clovis"


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def line():
    """the trains of one test with the simple and the best plan: where each train is at which minute, and where it waits"""
    folder = ROOT / "tests" / LINE
    place = {r["place"]: r for r in rows(folder / "place.csv")}
    blocks, run = rows(folder / "block.csv"), {(r["block"], r["speed"]): int(r["minutes"]) for r in rows(folder / "minutes.csv")}
    plans, total = {}, {}
    for kind, path in (("simple", ROOT / "results" / "answers" / f"{LINE}--example-heuristic.csv"), ("best", ROOT / "results" / "answers" / f"{LINE}--train-runs.csv")):
        enter, plans[kind], total[kind] = {(r["train"], r["block"]): int(r["minute"]) for r in rows(path)}, [], 0
        for tr in rows(folder / "train.csv"):
            out, now = tr["direction"] == "out", int(tr["ready_minute"])
            way, waits = [], []
            for b in blocks if out else blocks[::-1]:
                p, q = (b["from_place"], b["to_place"]) if out else (b["to_place"], b["from_place"])
                start, at = enter[tr["train"], b["block"]], round(float(place[p]["mile"]), 1)
                if not way or start > now:
                    way.append([now, at])
                if start > now:
                    waits.append([now, start, at])
                    way.append([start, at])
                    total[kind] += start - now
                now = start + run[b["block"], tr["speed"]]
                way.append([now, round(float(place[q]["mile"]), 1)])
            plans[kind].append({"o": int(out), "p": way, "w": waits})
    return {"miles": max(float(p["mile"]) for p in place.values()), "pass": [float(p["mile"]) for p in place.values() if p["trains_can_wait"] == "1"], "plans": plans, "total": total}


def tests():
    import pages
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"]
    out = []
    for kind, face, c in [(q, face, c) for q, face, mine in pages.families(cat) for c in mine]:
        low = max((x for x in (c["lower_bound_checked"], c["lower_bound_reported"]) if x is not None), default=None)
        word = "open" if c["status"] == "open" else "waits for answers" if c["best"] is None else "solved"
        out.append({"kind": kind, "front": pages.FRONT.index(c["name"]) if c["name"] in pages.FRONT else -1, "name": c["name"], "number": c["number"], "question": c["question"], "place": c["place"], "size": c["size"], "group": GROUP[c["cell"][0]], "simple": c["simple"], "best": c["best"], "low": low, "value": c["value"], "status": c["status"], "word": word, "open": word != "solved"})
    return out


def cities():
    path = ROOT / "results" / "cities.csv"
    return [{k: int(r[k]) if k in ("trips", "simple", "vehicles") else r[k] for k in ("city", "operator", "kind", "day", "trips", "simple", "vehicles")} for r in rows(path)] if path.exists() else []


def build():
    text = (ROOT / "tools/web/page.html").read_text(encoding="utf-8")
    data = json.dumps({"line": line(), "tests": tests(), "cities": cities()}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (ROOT / "index.html").write_text(text.replace("/*DATA*/", data), encoding="utf-8")
    print(f"index.html  {(ROOT / 'index.html').stat().st_size // 1024} KB")


if __name__ == "__main__":
    import sys
    sys.path[:0] = [str(ROOT / "judge"), str(ROOT / "models"), str(ROOT / "tools")]
    build()
