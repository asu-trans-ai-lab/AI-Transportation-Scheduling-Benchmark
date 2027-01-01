"""S2 cells: the address of a place on the globe, https://s2geometry.io. Python only; `s2sphere` and `s2cell` give the same.

A cell of level 13 is about 1 km wide. Its parents (level 12, 11 ... 9) are larger cells that hold it, so tests, streets and other data of one area
can be joined by one number. The token is the short form of the number.
"""
import math

LEVEL = 13


def _st(u):
    return .5 * math.sqrt(1 + 3 * u) if u >= 0 else 1 - .5 * math.sqrt(1 - 3 * u)


def cell(lat, lon, level=LEVEL):
    """latitude and longitude in degrees -> number of the cell"""
    a, b = math.radians(lat), math.radians(lon)
    p = (math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))
    face = max(range(3), key=lambda k: abs(p[k]))
    x, y, z = p
    if p[face] < 0:
        face += 3
    a, b, c = ((y, z, x), (-x, z, y), (-x, -y, z), (z, y, x), (z, -x, y), (-y, -x, z))[face]       # c is not 0: it is the largest of the three
    u, v = a / c, b / c
    i, j = (max(0, min((1 << 30) - 1, int(math.floor(_st(w) * (1 << 30))))) for w in (u, v))
    turn, number = face & 1, face                                       # walk down the Hilbert curve
    for k in range(29, -1, -1):
        step = (i >> k & 1) << 1 | (j >> k & 1)
        place = ((0, 1, 3, 2), (0, 3, 1, 2), (2, 3, 1, 0), (2, 1, 3, 0))[turn][step]
        number = number << 2 | place
        turn ^= (1, 0, 0, 3)[place]
    return parent(number << 1 | 1, level)


def parent(number, level):
    """the cell of this level that holds the cell"""
    low = 1 << 2 * (30 - level)
    return number & -low | low


def token(number):
    return f"{number:016x}".rstrip("0") or "X"


def from_token(text):
    return int(text.ljust(16, "0"), 16)


def path(number):
    """the way down to the cell: 1 digit for the side of the globe (0 to 5), then 1 digit (0 to 3) for each level"""
    level = 30 - ((number & -number).bit_length() - 1) // 2
    return str(number >> 61) + "".join(str(number >> 2 * (30 - k) + 1 & 3) for k in range(1, level + 1))
