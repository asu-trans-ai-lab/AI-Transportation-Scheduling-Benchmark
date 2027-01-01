"""New days of a test. A method that learns needs many days to learn from and new ones to be tested on.

`days` in test.json says by which rule a day is made. The seed gives the day: the same seed gives the same day on every computer.
Seeds from 1 on are for training and are open to all. The seeds of a closed test are known only to the people who run it, until it is over.
"""
import csv
import json
import random
import shutil
from pathlib import Path

from core import Test, need


def new_day(test, seed, folder):
    """writes a copy of the test with the trains late in another way -> the new test"""
    rule = test.about.get("days")
    need(rule, f"{test.name} has no rule for new days")
    folder = Path(folder)
    shutil.copytree(test.folder, folder, ignore=shutil.ignore_patterns("simple.csv", "README.md", "index.html"))
    dice = random.Random(seed)
    with open(folder / rule["table"], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        late = 1 + int(dice.random() * rule["latest_minutes"]) if dice.random() < rule["share_late"] else 0
        r["ready_minute"] = int(r["planned_minute"]) + late
    with open(folder / rule["table"], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    about = json.loads((folder / "test.json").read_text(encoding="utf-8"))
    about["title"] += f", day {seed}"
    (folder / "test.json").write_text(json.dumps(about, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return Test(folder)
