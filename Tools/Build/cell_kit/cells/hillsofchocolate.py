"""More than a thousand hills all exactly the same shape.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillsofchocolate"
SEED = 3963
NAME = "We Counted Them Twice"
DESCRIPTION = "Rows of smooth round cone hills, all the same, brown in the dry season, with rice in the flat between."
ORIGIN = {
    "maker": "a sea that went away and left its floor behind",
    "today": "one thousand two hundred and sixty-eight hills. Or sixty-nine",
    "needs": "somebody to check",
}
G0 = 456.0
H = W.frame([0.96, 0.14, 0.24], [-0.16, 0.95, 0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


MANY = 44


def rise(d):
    return 462 + 3 * math.sin(6 * (d @ X) + 4 * (d @ Y))


def places():
    return [d for d in W.fibonacci(MANY)]


def hill(w, d, R, H, hues, odd=False):
    """The same as the last one."""
    x, y = W.tangent_pair(d)
    c = d * (rise(d) - 2)
    rows = 6
    for h in range(rows):
        t = (h + 0.5) / rows
        r = R * (1 - t ** 1.7) ** 0.72
        n = max(4, round(math.tau * r / 40))
        slope = H / rows
        t0, t1 = h / rows, (h + 1) / rows
        r0, r1 = R * (1 - t0 ** 1.7) ** 0.72, R * (1 - min(0.97, t1) ** 1.7) ** 0.72
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = x * math.cos(a) + y * math.sin(a)
            v = W.unit(d * slope - o * (r0 - r1))
            w.part = "odd" if odd else "hill"
            w.plate(c + o * (r0 + r1) / 2 + d * H * t, W.unit(np.cross(np.cross(d, o), v)) if False else W.unit(o * slope + d * (r0 - r1)), v, (math.tau * r / n * 0.95, 12, math.hypot(slope, r0 - r1) * 0.97), hues[h % len(hues)] if odd else (hues[0] if h < 4 else hues[1]))
    return c + d * H


def hills(w):
    for k, d in enumerate(places()):
        if k in (6, 20):
            continue
        hill(w, d, 86 + 6 * math.sin(3 * k), 132 + 44 * ((k * 0.618) % 1), (C, W.BLUE) if k % 4 else (C, C))


def wrong(w):
    """One of them has a door in it. They counted it, then they knocked, then they did not count it."""
    d = places()[6]
    top = hill(w, d, 92, 168, (B, A), True)
    x, y = W.tangent_pair(d)
    f = turned(d, X * 0.8 + Z * 0.4)
    c = d * rise(d)
    g = np.cross(d, f)
    w.part = "door"
    w.plate(c + f * 95 + d * 35, f, d, (42, 9, 62), A)
    for s in (-1, 1):
        w.plate(c + f * 78 + d * 88 + g * s * 34, W.unit(f + d * 0.5), d, (22, 9, 22), C)
    for h in range(3):
        w.part = "chimney"
        w.plate(top + g * 24 + d * (4 + 24 * h), g, d, (20, 20, 22), C if h % 2 else A)
    for k in range(5):
        w.part = "smoke"
        for j in range(5):
            o = x * math.cos(math.tau * j / 5 + k) + y * math.sin(math.tau * j / 5 + k)
            w.plate(top + g * (24 + 15 * k) + d * (92 + 37 * k) + o * (11 + 5 * k), o, d, (15 + 5 * k, 6, 22), W.BLUE)
    w.part = "people"
    person(w, c + f * 158 + g * 30, d, turned(d, -f), A, B, (0.4, 1.7), 0.8)


def giant(w):
    """And this one is still going up."""
    d = places()[20]
    top = hill(w, d, 118, 330, (C, W.BLUE, C), True)
    x, y = W.tangent_pair(d)
    for i in range(20):
        a = 2.5 * math.tau * i / 20
        t = i / 20 * 0.86
        r = 118 * (1 - t ** 1.7) ** 0.72 + 20
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "step"
        w.plate(d * (rise(d) + 330 * t) + o * r, d, o, (40, 8, 31), A)
    w.part = "people"
    person(w, top + d * 3, d, turned(d, x), A, B, (2.6, 1.0), 0.9)
    w.part = "flag"
    bar(w, top + x * 38, top + x * 38 + d * 150, 4, 6, B)
    w.plate(top + x * 70 + d * 132, y, x, (32, 5, 54), A)


def counting(w):
    """A flag on every one they have done. The goat has been eating the flags."""
    P = places()
    for k in range(2, 32, 2):
        if k in (6, 20):
            continue
        d = P[k]
        x, y = W.tangent_pair(d)
        top = d * (rise(d) + 134 + 44 * ((k * 0.618) % 1))
        w.part = "flag"
        w.plate(top + d * 26, x, d, (5, 5, 54), B)
        w.plate(top + d * 44 + x * 18, y, x, (20, 4, 31), A if k % 4 else B)
    for k in range(9):
        q = W.unit(P[(3 * k + 1) % MANY] + P[(3 * k + 4) % MANY] * 0.9)
        w.part = "people"
        person(w, q * (rise(q) + 4), q, turned(q, P[(3 * k + 1) % MANY]), (A, B)[k % 2], C if k % 2 else A, ((2.2, 0.5), (1.3, 1.3), (0.5, 1.9))[k % 3], 0.8)


def rice(w):
    """It is all rice in between, and somebody has to stand in it."""
    P = places()
    for i, d in enumerate(W.fibonacci(640)):
        if max(d @ p for p in P) > math.cos(0.215):
            continue
        x, y = W.tangent_pair(d)
        for j in range(3):
            o = x * math.cos(math.tau * j / 3 + i) + y * math.sin(math.tau * j / 3 + i)
            w.part = "rice"
            w.plate(d * (rise(d) + 15) + o * 7, o, W.unit(d + o * 0.35), (8, 4, 25), A if i % 4 else B)
        if i % 5 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 5 % 3])


def floor(w):
    def paint(d, i, h):
        return ("water", (A, B, A, B)[(i // 2 + h // 2) % 4], False, 0)
    ground(w, rise, 30, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    counting(w)
    wrong(w)
    giant(w)
    hills(w)
    rice(w)
    floor(w)
    core(w)
    air.fill(w, "parcel", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cup")
    land.first(w, "people", "flag", "smoke", "chimney", "door", "step", "odd", "hill", "rice", "water", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(X * 900 + Z * 500 - Y * 320, Y * 0, 106, Z),
    "door": look(places()[6] * 620 + turned(places()[6], X * 0.8 + Z * 0.4) * 330, places()[6] * 560, 102, places()[6]),
    "tall": look(places()[20] * 760 + W.tangent_pair(places()[20])[1] * 400, places()[20] * 640, 104, places()[20]),
    "between": look(W.unit(places()[15] + places()[23]) * 520, W.unit(places()[28] + places()[36]) * 560, 112, W.unit(places()[15] + places()[23])),
    "over": look(-X * 760 - Z * 300, -X * 480 + Y * 260, 106, Z),
    "far": look(-X * 520 + Y * 900 - Z * 300, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Mudflat", "cytoplasm": ("Overthehills", "layers"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stegosaur", "Charge", 2), ("Wobbegong", "Mass", 4), ("Rupicola", "Space", 4), ("Enhydra", "Time", 4), ("Chelmon", "Charge", 4))]
HIVES = []
