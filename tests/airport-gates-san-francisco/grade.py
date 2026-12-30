"""python grade.py answer.csv    judge: checks every rule and counts again. Python only."""
import csv, json, os, sys
d = os.path.dirname(os.path.abspath(__file__))
def rd(p): return list(csv.DictReader(open(p, encoding="utf-8-sig")))
def grade(path):
    R = json.load(open(d + "/rules.json")); a = rd(path)
    S = {x["stay"]: x for x in rd(d + "/stay.csv")}
    if sorted(x["stay"] for x in a) != sorted(S): return None, "every stay exactly once"
    V = {}; moved = 0
    for x in a:
        s = S[x["stay"]]; p = int(x["arrival_shift"]); q = int(x["departure_shift"])
        if max(abs(p), abs(q)) > R["most_shift"]: return None, "stay %s is moved too far" % x["stay"]
        if s["arrival_minute"] == "" and p or s["departure_minute"] == "" and q: return None, "stay %s moves a flight that it does not have" % x["stay"]
        b = int(s["arrival_minute"]) + p if s["arrival_minute"] else int(s["departure_minute"]) + q - R["minutes_at_gate_before_departure"]
        e = int(s["departure_minute"]) + q if s["departure_minute"] else int(s["arrival_minute"]) + p + R["minutes_at_gate_after_landing"]
        if s["arrival_minute"] and s["departure_minute"]:
            today = int(s["departure_minute"]) - int(s["arrival_minute"])
            if e - b < min(today, R["shortest_turn"]): return None, "turn too short at stay %s" % x["stay"]
        moved += abs(p) + abs(q); V.setdefault(x["gate"], []).append((b, e))
    for g, L in V.items():
        L.sort()
        if any(n[0] < m[1] + R["minutes_between_planes"] for m, n in zip(L, L[1:])): return None, "2 planes at gate %s" % g
    return R["cost_of_a_gate"] * len(V) + moved, "legal: %d gates, %d minutes moved" % (len(V), moved)
if __name__ == "__main__": print(*grade(sys.argv[1]))
