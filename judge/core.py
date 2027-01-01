"""What every judge shares: a strict reader, exact numbers, and one message for each broken rule. Python only, no packages.

Every table and every answer is read by the column types that `test.json` gives. A cell that is not a number where a number is asked
("nan", "inf", "abc", empty) is refused with its line and column. Numbers are kept as fractions, so there is no rounding and no tolerance
except where a rule of the test gives one.
"""
import csv
import json
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"[+-]?\d{1,15}(\.\d{0,15})?([eE][+-]?\d{1,2})?", re.ASCII)
LARGEST_FILE = 50_000_000


class Broken(Exception):
    """An answer that breaks a rule, or a file that cannot be read. The text says which rule or which cell."""


def need(ok, text):
    if not ok:
        raise Broken(text)


def cell(text, column, line):
    """one cell -> int, Fraction, str or None (empty where that is allowed)"""
    name, kind, text = column["name"], column["type"], (text or "").strip()
    if text == "":
        need(column.get("empty"), f"line {line}: column {name} is empty")
        return None
    if kind == "text":
        return text
    need(NUMBER.fullmatch(text), f"line {line}: column {name} is {text[:30]!r}, which is not a number")
    x = Fraction(text)
    if kind == "number":
        return x
    need(x.denominator == 1, f"line {line}: column {name} is {text[:30]!r}, which is not a whole number")
    return int(x)


def table(path, columns):
    """a CSV file -> list of dicts; columns that the test does not know are left out"""
    path = Path(path)
    need(path.is_file(), f"there is no file {path.name}")
    need(path.stat().st_size <= LARGEST_FILE, f"{path.name} is larger than {LARGEST_FILE // 10 ** 6} MB")
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            head = [h.strip() for h in next(reader, [])]
            for c in columns:
                need(head.count(c["name"]) == 1, f"column {c['name']} is {'there twice' if c['name'] in head else 'missing'}; the header must be " + ",".join(c["name"] for c in columns))
            at, out = [head.index(c["name"]) for c in columns], []
            for row in reader:
                if not any(x.strip() for x in row):
                    continue
                need(len(row) == len(head), f"line {reader.line_num} has {len(row)} cells and the header has {len(head)}")
                out.append({c["name"]: cell(row[k], c, reader.line_num) for c, k in zip(columns, at)})
            return out
    except (UnicodeDecodeError, csv.Error) as e:
        raise Broken(f"{path.name} is not a CSV text file: {e}")


def save(path, head, rows):
    """rows -> a CSV file"""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def once(items, what):
    """every item once -> the set of items"""
    seen = set()
    for x in items:
        need(x not in seen, f"{what} {x} is listed twice")
        seen.add(x)
    return seen


def all_of(items, wanted, what):
    """exactly the wanted items, each once"""
    got = once(items, what)
    need(not got - wanted, f"there is no {what} {next(iter(sorted(got - wanted, key=str)), '')}")
    need(not wanted - got, f"{what} {next(iter(sorted(wanted - got, key=str)), '')} is missing")


class Test:
    """One test folder: its description, its numbers and its tables."""

    def __init__(self, folder):
        self.folder = Path(folder)
        need((self.folder / "test.json").is_file(), f"there is no test {self.folder.name}")
        self.about = json.loads((self.folder / "test.json").read_text(encoding="utf-8"))
        self.name = self.about["name"]
        self.numbers = {k: Fraction(str(v["value"])) for k, v in self.about["numbers"].items()}
        self.numbers = {k: int(v) if v.denominator == 1 else v for k, v in self.numbers.items()}

    def table(self, file):
        spec = next(t for t in self.about["tables"] if t["file"] == file)
        return table(self.folder / file, spec["columns"])

    def answer(self, path):
        return table(path, self.about["answer"]["columns"])


def tests():
    return {p.parent.name: Test(p.parent) for p in sorted((ROOT / "tests").glob("*/test.json"))}


def plain(x):
    """a fraction as int, or as float with 6 decimals"""
    x = Fraction(x)
    return int(x) if x.denominator == 1 else round(float(x), 6)
