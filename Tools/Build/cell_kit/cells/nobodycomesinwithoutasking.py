"""An iron chain as long as a street, right across the mouth of a harbour, to keep out some ships.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodycomesinwithoutasking"
SEED = 4189
NAME = "They Have Put the Chain Across"
DESCRIPTION = "Every link of it is as long as a person, and it took a whole wood to melt it. It goes from the tower on this side to the tower on the other side, and there are big logs under it to hold it up. When everybody is friends it lies at the bottom and gets barnacles on it. When there is a sail that nobody knows, they wind it in with a wheel, forty men, singing, and it comes up dripping. The first ship ran straight into it and sat down. The admiral went away and thought, and then he had his boats carried round over the hill on greasy logs, in one night, which nobody had thought of. Go along the chain link by link, through the middles, and see who is coming over the hill."
ORIGIN = {
    "maker": "a harbour with one way in",
    "today": "a whole wood, melted into iron, and forty men singing",
    "needs": "somebody else to have an idea",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.03, 0.39])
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


UP = Y
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


LEAD = 0.5
SHORE = 0.55


def bearing(e):
    return math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))


def off(b):
    return (b - LEAD + math.pi) % math.tau - math.pi


def rise(q):
    x = max(0.0, min(1.0, (abs(q) - SHORE) / 0.34))
    y = max(0.0, min(1.0, (abs(q) - 0.95) / 0.45))
    return 120 * x * x * (3 - 2 * x) * (1 - 0.6 * y)


def chain(w):
    """every link of it is as long as a person. This is a big person"""
    n = 11
    for i in range(n):
        t = (i - (n - 1) / 2) / ((n - 1) / 2)
        y = t * 0.50
        d = at(LEAD, y)
        z = R + 58 + 150 * t ** 4 + 12 * t * t
        z2 = R + 58 + 150 * (t + 0.02) ** 4 + 12 * (t + 0.02) ** 2
        v = W.unit(at(LEAD, (t + 0.02) * 0.50) * z2 - d * z)
        o = np.cross(at(LEAD + math.pi / 2, 0.0), v)
        a = W.unit(o) if i % 2 else W.unit(np.cross(v, o))
        nn = np.cross(v, a)
        c = d * z
        for m in (-1, 1):
            w.part = "chain"
            w.plate(c + a * m * 25, a, v, (18, 16, 54), C)
            for e in (-1, 1):
                w.plate(c + v * m * 38 + a * e * 14, W.unit(v * m + a * e * 0.9), W.unit(a * e - v * m * 0.9), (18, 15, 30), C)
        if abs(t) < 0.75 and i % 2 == 0:                          # logs, to hold it up
            f = np.cross(d, v)
            for h in range(3):
                w.part = "log"
                hoop(w, d * (R + 14) + f * (h - 1) * 44, f, d, 15, 6, 42, 6, (B, W.BLUE))


def tower(w, y):
    d = at(LEAD, y)
    base = R + rise(y) * 0.5
    f = turned(d, at(LEAD - 0.1, y) - d)
    s = np.cross(d, f)
    for h in range(7):
        w.part = "tower"
        hoop(w, d * (base + 16 + 42 * h), d, f, 66 - 2 * h, 10, 40, 13, (B, W.BLUE) if h % 3 else (B,), 0.0, 0.5 * (h % 2))
    for j in range(9):
        g = math.tau * j / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "tooth"
        w.plate(d * (base + 316) + o * 62, o, d, (24, 16, 34), W.BLUE)
    for h in range(3):
        w.part = "tower"
        hoop(w, d * (base + 316 + 29 * h), d, f, 40 - 13 * h, 7, 33, 8, (C,), 0.55)
    w.part = "flag"
    for i in range(3):
        w.plate(d * (base + 428) - f * (18 + 29 * i), s, f, (34, 5, 27), A)
    w.plate(d * (base + 408), f, d, (7, 7, 62), W.BLUE)


def windlass(w):
    d = at(LEAD + 0.24, SHORE + 0.10)
    f = turned(d, at(LEAD, SHORE) - d)
    s = np.cross(d, f)
    c = d * (R + rise(SHORE + 0.10))
    for h in range(3):
        w.part = "drum"
        hoop(w, c + d * (20 + 26 * h), d, f, 27, 8, 25, 9, (C, W.BLUE))
    for j in range(8):                                            # singing
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        t = np.cross(d, o)
        w.part = "bar"
        w.plate(c + d * 48 + o * 66, d, o, (9, 9, 76), W.BLUE)
        for r in (62, 94):
            person(w, c + o * r - t * 17 + d * 2, d, t, (A, B)[(j + (r > 70)) % 2], C, (1.4, 1.4), 0.55)


def galley(w, c, u, f, col, sail, list_=0.0, land=False):
    s = np.cross(u, f)
    u = W.unit(u + s * list_)
    s = np.cross(u, f)
    for i in range(7):
        x = (i - 3) * 34
        k = math.sqrt(max(0.12, 1 - ((i - 3) / 3.5) ** 2))
        for m in (-1, 1):
            for h in range(2):
                w.part = "hull"
                w.plate(c + f * x + s * m * (24 + 9 * h) * k + u * (12 + 27 * h + 2.2 * (i - 3) ** 2), W.unit(s * m - u * 0.35), f, (26, 8, 33), col if h else B)
            if 0 < i < 6 and not land:
                w.part = "oar"
                w.plate(c + f * (x + 6) + s * m * (72) + u * 14, W.unit(u + s * m * 0.5), W.unit(s * m - u * 0.4), (6, 5, 78), W.BLUE)
        if 0 < i < 6:
            w.part = "deck"
            w.plate(c + f * x + u * 34, u, f, (44 * k, 7, 32), W.BLUE)
    for h in range(4):
        w.part = "mast"
        w.plate(c + u * (58 + 41 * h), f, u, (10, 10, 39), W.BLUE)
    if land:
        w.part = "sail"
        w.plate(c + u * 206, f, s, (17, 13, 104), sail)
        return
    for i in range(3):
        for j in range(3):
            w.part = "sail"
            w.plate(c + u * (92 + 38 * j) + s * (i - 1) * (47 - 5 * j) + f * (15 - 5 * abs(i - 1)), W.unit(f + s * (i - 1) * 0.3), u, (45 - 5 * j, 6, 36), sail if (i + j) % 2 else W.BLUE)


def fleet(w):
    p, u, f, s = seat(LEAD - 0.30, 0.02)                          # the first one ran straight into it
    galley(w, p + u * 26, W.unit(u - f * 0.25), W.unit(f + u * 0.25), C, C, 0.32)
    for i, (b, y) in enumerate(((-0.80, -0.20), (-0.95, 0.20), (-1.42, 0.0), (-1.75, -0.27), (-1.85, 0.24), (-2.35, -0.04), (-2.8, 0.22), (-2.85, -0.24))):
        p, u, f, s = seat(LEAD + b, y)
        galley(w, p, u, f, C, C if i % 2 else A)
    for i in range(7):                                            # and round over the hill, in one night
        t = i / 6
        b = LEAD - 0.62 + 1.55 * t
        y = -(SHORE + 0.02 + 0.42 * math.sin(math.pi * t))
        d = at(b, y)
        q = at(b + 0.05, -(SHORE + 0.02 + 0.42 * math.sin(math.pi * (t + 0.032))))
        z, z2 = R + rise(y), R + rise(lat(q))
        f = W.unit(q * z2 - d * z)
        u = W.unit(d - f * (d @ f))
        s = np.cross(u, f)
        galley(w, d * z + u * 22, u, f, C, A, 0.0, True)
        for j in range(5):
            w.part = "log"
            w.plate(d * z + u * 8 + f * (j - 2) * 46, u, s, (15, 14, 118), W.BLUE)
        for m in (-1, 1):
            for j in range(2):
                e = d * z + s * m * 70 + f * (j * 66 - 20)
                person(w, e + u * 2, u, f, (A, B)[j], W.BLUE, (1.4, 1.4), 0.55)


def city(w):
    HERE.clear()
    for k in range(700):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        b = off(bearing(e))
        if abs(q) < SHORE + 0.13 or (q < 0 and -0.95 < b < 1.3 and q > -1.15) or abs(b) < 0.42 and q < 1.0 or any(e @ v > math.cos(0.142) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP * -np.sign(q))
        s = np.cross(e, f)
        c = e * (R + rise(q))
        if n % 7 == 0:                                            # a dome, and two thin towers
            w.part = "dome"
            for h in range(4):
                hoop(w, c + e * (24 + 27 * h), e, f, (42, 42, 34, 17)[h], 8, 28, 9, (W.BLUE,) if h < 2 else (A,), (0, 0, 0.6, 1.8)[h], 0.5 * (h % 2))
            continue
        H = 1 + n % 2
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + e * (17 + 36 * h) + s * m * 24, s, f, (35, 7, 44), B if n % 3 else W.BLUE)
            w.plate(c + e * (17 + 36 * h) + f * 21, f, s, (35, 7, 42), B if n % 3 else W.BLUE)
        w.part = "roof"
        w.plate(c + e * (36 * H + 8), W.unit(e + f * 0.3), s, (54, 8, 60), C if n % 2 else W.BLUE)

    def paint(e, i, h):
        q = lat(e)
        if abs(q) < SHORE:
            return ("water", A if (i + 2 * h) % 4 else W.BLUE, False, 0)
        return ("land", (B, W.BLUE, W.BLUE, C)[(i // 2 + h) % 4], abs(q) > 0.8 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + rise(lat(e)), 46, paint)


HERE = []


def towers(w):
    for m in (-1, 1):
        tower(w, m * (SHORE + 0.02))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    chain(w)
    windlass(w)
    fleet(w)
    towers(w)
    city(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "bar", "drum", "chain", "log", "oar", "mast", "sail", "hull", "deck", "flag", "tooth", "tower", "dome", "roof", "house", "water", "land", "core")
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
    "whole": look(at(LEAD - 0.62, -0.42, 1130), at(LEAD, 0.0, 590), 104, at(LEAD)),
    "mouth": look(at(LEAD - 0.78, 0.03, 640), at(LEAD, 0.0, 590), 104, at(LEAD - 0.4)),
    "links": look(at(LEAD - 0.10, 0.40, 660), at(LEAD, -0.20, 550), 104, at(LEAD)),
    "hill": look(at(LEAD + 0.62, -0.42, 760), at(LEAD, -0.92, 620), 104, at(LEAD + 0.2, -0.7)),
    "inside": look(at(LEAD + 0.85, 0.10, 610), at(LEAD, 0.0, 600), 104, at(LEAD + 0.4)),
    "far": look(at(LEAD - 1.6, 0.55, 1130), at(LEAD - 1.2, 0.0, 560), 104, at(LEAD - 1.0)),
}
PARTS = {"nucleus": "Armour", "membrane": "Shipyard", "cytoplasm": ("Moorings", "even"), "sky": "Lighthouses"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Mass", 4), ("Scallop", "Charge", 4), ("Shark", "Space", 2), ("Megaptera", "Time", 2), ("Octopus", "Time", 4))]
HIVES = []
