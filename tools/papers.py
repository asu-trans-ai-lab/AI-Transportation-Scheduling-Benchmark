"""The papers behind the tests: what does each one ask of a good plan, and do our tests ask it too?

    python grade.py paper 10.1287/trsc.23.1.1 who="Desrochers, Soumis" year=1989 title="..." journal="Transportation Science" squares=T23 \\
           asks="one sentence in your own words" read=abstract tests=metro-23-driver-network missing="what the test leaves out" added_by="Your name"

A paper that is in the list already gets the new entries, so you can also fill in only one: `python grade.py paper DOI asks="..." read=whole added_by="..."`.
`squares`, `tests` and `added_by` take several, with commas. The list is papers.json, the page PAPERS.md is written from it.
"""
import json
import re
import sys

import address
import core

FILE = core.ROOT / "papers.json"
READ = {"title": "only the title: who reads it?", "abstract": "abstract", "whole": "whole paper"}
MUST = ("doi", "who", "year", "title", "journal", "squares", "read", "asks", "tests", "missing", "added_by")


def load():
    return json.loads(FILE.read_text(encoding="utf-8"))["papers"]


def link(p):
    return f"[{p['who']} ({p['year']})](https://doi.org/{p['doi'].replace('(', '%28').replace(')', '%29')})"


def order(p):
    c = p["squares"][0]
    return list(address.MODES).index(c[0]), (int(c[1:]) - 1) // 4, p["year"], p["who"]


def write(papers):
    lines = ",\n".join("  " + json.dumps({k: p[k] for k in MUST}, ensure_ascii=False) for p in sorted(papers, key=order))
    FILE.write_text('{\n "says": "' + "one line for each paper; squares of the scheduling map as in python grade.py find T23; read: title, abstract or whole" + '",\n "papers": [\n' + lines + "\n ]\n}\n", encoding="utf-8")


def add(doi, more):
    papers, doi = load(), re.sub(r"^https?://(dx\.)?doi\.org/", "", doi).lower()
    before = set(problems(papers))                                      # if another paper is still missing, this one can go in all the same
    p = next((p for p in papers if p["doi"] == doi), None)
    if p is None:
        p = dict(doi=doi, who="", year=0, title="", journal="", squares=[], read="abstract", asks="", tests=[], missing="", added_by=[])
        papers.append(p)
    for k, v in more.items():
        if k not in MUST or k == "doi":
            sys.exit(f"{k} is not known; there are {', '.join(MUST[1:])}")
        if k == "added_by":
            p[k] += [x.strip() for x in v.split(";") if x.strip() and x.strip() not in p[k]]
        else:
            p[k] = [x.strip() for x in v.split(",") if x.strip()] if k in ("squares", "tests") else int(v) if k == "year" and v.isdigit() else v.strip()
    after = problems(papers)
    wrong = [x for x in after if x not in before]
    if wrong:
        sys.exit("\n".join(wrong))
    write(papers)
    print(f"papers.json: {len(papers)} papers")
    print("\n".join(["still to do:", *after]) if after else "")


def problems(papers):
    """-> list of sentences"""
    out, seen, tests = [], set(), core.tests()
    for p in papers:
        at = f"papers.json, {p.get('doi')}"
        if set(p) != set(MUST):
            out.append(f"{at}: it needs exactly {', '.join(MUST)}")
            continue
        if not re.fullmatch(r"10\.[0-9]{4,9}/[^ ]+", p["doi"]) or p["doi"] != p["doi"].lower() or p["doi"] in seen:
            out.append(f"{at}: this is no DOI in small letters, or it is there twice")
        seen.add(p["doi"])
        out += [f"{at}: {k} is empty" for k in ("who", "year", "title", "journal", "squares", "asks", "added_by") if not p[k]]
        out += [f"{at}: {c} is no square of the map" for c in p["squares"] if not re.fullmatch(f"[{''.join(address.MODES)}]([1-9]|0[1-9]|1[0-9]|2[0-4])", c)]
        out += [f"{at}: there is no test {t}" for t in p["tests"] if t not in tests]
        if p["read"] not in READ:
            out.append(f"{at}: read is title, abstract or whole")
    cited = {x["doi"].lower(): t for t in tests.values() for x in t.about.get("papers", [])}
    out += [f"papers.json: {doi}, which {t.name} cites, is missing" for doi, t in cited.items() if doi not in seen]
    return out


def page(papers):
    n, there = len(papers), sum(bool(p["tests"]) for p in papers)
    out = [f"""# The papers behind the tests

A test is only worth something if it asks what the field asks. This list says for {n} papers what they ask of a good plan, which test asks it here, and what is still missing. {there} of them have a test; the others are work to do.

**Everybody can add to it**: [fill in the form](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=4-paper.yml), or `python grade.py paper DOI ...` and a pull request. Yours or somebody else's, old or new. If we got your paper wrong, tell us; you know it best.

How to read it: *Asks* is one sentence in our own words, never a quote. *Read* says how far whoever wrote it had read. The order is that of the [scheduling map](map.svg); it is no ranking, and a paper that is not here is only not here yet. `T23` is a square: city transit, drivers, network.
"""]
    here = None
    for p in sorted(papers, key=order):
        c = p["squares"][0]
        if (now := (c[0], (int(c[1:]) - 1) // 4)) != here:
            here = now
            out.append(f"\n## {address.MODES[c[0]][0].upper() + address.MODES[c[0]][1:]}: {address.ASKS[now[1]]}\n\n| Paper | Squares | Asks | Here | Still missing | Read |\n| --- | --- | --- | --- | --- | --- |\n")
        cells = (f"{link(p)}, {p['title']}, *{p['journal']}*", ", ".join(p["squares"]), p["asks"], ", ".join(f"[{t}](tests/{t})" for t in p["tests"]) or "no test yet", p["missing"] or "-", READ[p["read"]])
        out.append("| " + " | ".join(x.replace("|", "\\|") for x in cells) + " |\n")
    empty = [f"{m}: {', '.join(a for q, a in enumerate(address.ASKS) if not any(c[0] == k and (int(c[1:]) - 1) // 4 == q for p in papers for c in p['squares']))}" for k, m in address.MODES.items()]
    out.append("\n## Questions without a paper in this list\n\n" + "".join(f"- {x}\n" for x in empty if not x.endswith(": ")) + "\nThere are papers on many of these. Nobody has added them yet.\n\nThis page is written from [papers.json](papers.json).\n")
    return "".join(out)
