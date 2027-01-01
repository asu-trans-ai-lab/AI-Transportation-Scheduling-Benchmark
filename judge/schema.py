"""The part of JSON Schema that the two schemas of this benchmark use, so that the check needs no package. `jsonschema` gives the same verdicts."""
import re

TYPES = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}


def problems(x, s, at="the file"):
    """-> list of sentences, empty if x fits the schema s"""
    out, kinds = [], s.get("type", [])
    kinds = [kinds] if isinstance(kinds, str) else kinds
    if kinds and not any(isinstance(x, TYPES[k]) and not (isinstance(x, bool) and k in ("integer", "number")) for k in kinds):
        return [f"{at} should be {' or '.join(kinds)}"]
    if "enum" in s and x not in s["enum"]:
        out.append(f"{at} is {x!r}, allowed are {', '.join(map(str, s['enum']))}")
    if isinstance(x, str):
        if "pattern" in s and not re.search(s["pattern"], x):
            out.append(f"{at} is {x!r} and does not fit {s['pattern']}")
        if len(x) < s.get("minLength", 0):
            out.append(f"{at} is empty")
    if isinstance(x, (int, float)) and not isinstance(x, bool) and x < s.get("minimum", x):
        out.append(f"{at} is smaller than {s['minimum']}")
    if isinstance(x, list):
        if len(x) < s.get("minItems", 0):
            out.append(f"{at} needs at least {s['minItems']} entries")
        for n, y in enumerate(x, 1):
            out += problems(y, s.get("items", {}), f"{at}, entry {n}")
    if isinstance(x, dict):
        known = s.get("properties", {})
        out += [f"{at}: {k} is missing" for k in s.get("required", []) if k not in x]
        for k, y in x.items():
            if k in known:
                out += problems(y, known[k], f"{at}: {k}")
            elif s.get("additionalProperties") is False:
                out.append(f"{at}: {k} is not known")
            elif isinstance(s.get("additionalProperties"), dict):
                out += problems(y, s["additionalProperties"], f"{at}: {k}")
    return out
