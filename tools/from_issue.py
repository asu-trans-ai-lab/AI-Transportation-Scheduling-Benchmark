"""Grades a plan that somebody pasted into the form "Hand in a plan" and writes the answer. Python only.

    python tools/from_issue.py EVENT.json ANSWER.md

EVENT.json is what GitHub hands to a workflow. The text of the issue is read as data and nothing else.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / x) for x in ("judge", "models", "tools")]
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import late                                                                                            # noqa: E402
import pages                                                                                           # noqa: E402

FIELDS = {"Test": "test", "Plan": "plan", "Name and place": "by", "What made the plan": "kind", "Method": "method", "Program and version": "program", "Seconds": "seconds", "Code": "code", "Lower bound": "lower_bound"}


def fields(body):
    """the text of the form -> {field: value}; an empty field is left out"""
    out, now = {}, None
    for line in body.replace("\r\n", "\n").split("\n"):
        if line.startswith("### ") and line[4:].strip() in FIELDS:
            now = FIELDS[line[4:].strip()]
            out[now] = []
        elif now:
            out[now].append(line)
    out = {k: re.sub(r"^```\w*\n|\n?```$", "", "\n".join(v).strip()).strip() for k, v in out.items()}
    return {k: v for k, v in out.items() if v and v != "_No response_"}


def quiet(text, most=300):
    """words of others, shown as code: no links, no names that ring, no markup"""
    return "`" + re.sub(r"[`\r\n]+", " ", str(text))[:most] + "`"


def answer(body):
    f = fields(body)
    tests = core.tests()
    name = f.get("test", "")
    if name not in tests:
        return f"There is no test {quiet(name, 80)}. These are the tests: {', '.join(tests)}.\n\nPlease edit the issue; it is graded again."
    t = tests[name]
    with tempfile.TemporaryDirectory() as d:
        file = Path(d) / "answer.csv"
        file.write_text(f.get("plan", "") + "\n", encoding="utf-8")
        g = kinds.grade(t, file)
        slack = late.late(t, file, nights="200") if g["legal"] and t.about["judge"] in late.LATE else {}
    if not g["legal"]:
        return f"**Not legal.** {quiet(g['reason'])}\n\nThe rules are on [the page of the test](../blob/main/tests/{name}). Please edit the issue; it is graded again."
    c = next((x for x in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"] if x["name"] == name), {})
    v, best, simple = g["value"], c.get("best"), c.get("simple")
    out = [f"**Legal. Value {pages.num(v)}**" + (f" ({', '.join(f'{k} {pages.num(x)}' for k, x in g['parts'].items())})" if g["parts"] else "") + ".", ""]
    if best is not None and v < best - 1e-6 * abs(best):
        out.append(f"**This is better than the best known plan ({pages.num(best)}).** Congratulations.")
    elif best is not None:
        out.append(f"The best known plan has {pages.num(best)}: yours is {(v - best) / abs(best) if best else 0:.2%} above it." if v > best + 1e-6 * abs(best) else "It equals the best known plan.")
    out.append(f"The example answer has {pages.num(simple)}.")
    floors = [x for x in (c.get("lower_bound_checked"), c.get("lower_bound_reported")) if x is not None]
    if floors:
        out.append(f"No plan can go below {pages.num(max(floors))}.")
    if slack:
        out += ["", "On a bad day, when trains, buses or planes are late: " + "; ".join(f"{k}: {v}" for k, v in slack.items()) + ". This is not part of the value."]
    missing = [k for k, w in FIELDS.items() if w in ("by", "kind", "method") and w not in f]
    out += ["", "To put it on the results page, somebody of the team copies it into `results/` and names you" + (f" as {quiet(f['by'], 80)}" if "by" in f else "") + "." + (f" Still missing: {', '.join(missing)}." if missing else ""), "", "*A program wrote this. It is the same judge that you can run yourself: `python grade.py " + name + " answer.csv`.*"]
    return "\n".join(out)


if __name__ == "__main__":
    event = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_text(answer(event["issue"].get("body") or "") + "\n", encoding="utf-8")
