"""A red bus with two floors in the middle of the air, over a gap in a bridge that has started to open.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "decidequitequickly"
SEED = 4502
NAME = "The Driver Had to Decide Quite Quickly"
DESCRIPTION = "Somebody did not ring the bell. It is a number seventy-eight, and it is ten past nine at night, and there are twenty people on it, and one of them has a cake. The road in front has begun to go up. There is a ship waiting underneath, and that is what the road does for ships. If he stops now they will slide back down it, and if he does not stop there is a gap. He has put his foot down. That is the whole bus, up there, with nothing under it. It lands six feet lower down on the other side, and they gave him ten pounds and the day off."
ORIGIN = {
    "maker": "somebody who did not ring the bell",
    "today": "a number seventy-eight, a gap, and one foot down",
    "needs": "ten pounds and the day off",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 470, 1.0)


DECK = 176.0


def bus(w):
    f = W.unit(F - UP * 0.05)
    u = W.unit(np.cross(S, f)) if np.cross(S, f) @ UP > 0 else -W.unit(np.cross(S, f))
    c = G(4, 278, 0)
    q = lambda x, y, z=0.0: c + f * x + u * y + S * z
    L, H2, WD = 180.0, 34.0, 62.0
    w.part = "bus"
    for g in (-1, 1):
        for i in range(6):
            x = L * ((i + 0.5) / 6 - 0.5)
            for y, hh in ((14, 26), (62, 18), (108, 14)):
                w.plate(q(x, y, WD / 2 * g), S, f, (hh, 8, 29), C)
            for y in (40, 86):
                w.plate(q(x, y, (WD / 2 - 2) * g), S, f, (24, 5, 22), W.BLUE)
    for e in (-1, 1):
        for y, hh in ((14, 26), (62, 18), (108, 14)):
            w.plate(q(L / 2 * e, y), f, S, (hh, 8, WD - 10), C)
        for y in (40, 86):
            for g in (-1, 1):
                w.plate(q((L / 2 - 2) * e, y, 13 * g), f, S, (24, 5, 22), W.BLUE)
    for i in range(6):
        for y in (3, 62, 118):
            w.plate(q(L * ((i + 0.5) / 6 - 0.5), y), u, f, (WD - 11, 6, 28), W.BLUE if y == 118 else C)
    w.part = "tyre"
    for x in (-56, 56):
        for g in (-1, 1):
            hoop(w, q(x, -2, 33 * g), S, u, 13, 9, 13, 9, (B,))
    w.part = "people"                                             # and one of them has a cake
    for i in range(5):
        for g in (-1, 1):
            for y in (30, 78):
                hue = (A, B, W.BLUE)[(i + (g > 0) + y) % 3]
                w.plate(q(-66 + 31 * i, y + 2, 15 * g), f, u, (15, 11, 17), hue)
                w.plate(q(-66 + 31 * i + 2, y + 19, 15 * g), f, u, (11, 11, 11), W.BLUE if hue != W.BLUE else A)
    w.part = "number"                                             # seventy-eight
    for t, pts in (("7", ((-9, 9, 9, 9), (9, 9, 0, -9))), ("8", ((-7, 9, 7, 9), (-7, 0, 7, 0), (-7, -9, 7, -9), (-8, 8, -8, -8), (8, 8, 8, -8)))):
        off = -13 if t == "7" else 13
        r = W.unit(np.cross(u, -f))
        for a0, b0, a1, b1 in pts:
            p = q(L / 2 + 9, 62) + r * (a0 * 0.8 - off * -1 * 0.8) + u * b0 * 0.75
            p2 = q(L / 2 + 9, 62) + r * (a1 * 0.8 - off * -1 * 0.8) + u * b1 * 0.75
            w.plate((p + p2) / 2, f, W.unit(p2 - p), (4, 4, float(np.linalg.norm(p2 - p)) + 2), W.BLUE)


def bridge(w):
    w.part = "road"
    for sg, ang, ln in ((-1, 0.46, 184), (1, 0.13, 176)):         # the road in front has begun to go up
        v = W.unit(F * -sg * math.cos(ang) + UP * math.sin(ang))
        n = W.unit(UP * math.cos(ang) + F * sg * math.sin(ang))
        o = G(222 * sg, DECK, 0)
        for i in range(6):
            for z in (-1, 0, 1):
                w.plate(o + v * ln * (i + 0.5) / 6 + S * 31 * z, n, v, (29, 11, ln / 6 * 0.95), W.BLUE if z else B)
            for g in (-1, 1):
                w.plate(o + v * ln * (i + 0.5) / 6 + S * 52 * g + n * 12, S, v, (30, 7, ln / 6 * 0.95), A if i % 2 else W.BLUE)
        for i in range(4):
            for g in (-1, 1):
                w.plate(o + v * ln * (i + 0.5) / 5 + S * 34 * g - n * (34 - 6 * i), S, v, (46 - 11 * i, 10, ln / 5 * 0.95), A)
    for sg in (-1, 1):                                            # the towers
        w.part = "tower"
        cx = 268 * sg
        for h in range(11):
            y = 20 + 40 * h
            for g in (-1, 1):
                for e in (-1, 1):
                    if DECK - 12 < y < DECK + 96 and False:
                        continue
                    w.plate(G(cx + 34 * e, y, 62 * g), S, UP, (30, 24, 38), A if h % 4 else W.BLUE)
                if not DECK - 20 < y < DECK + 110:
                    w.plate(G(cx, y, 66 * g), S, UP, (36, 10, 38), A)
            if not DECK - 20 < y < DECK + 110:
                for e in (-1, 1):
                    for z in (-1, 0, 1):
                        w.plate(G(cx + 42 * e, y, 32 * z), F, UP, (30, 10, 38), A if (h + z) % 3 else W.BLUE)
        w.part = "spire"
        for e in (-1, 1):
            for g in (-1, 1):
                for m in range(3):
                    hoop(w, G(cx + 36 * e, 462 + 28 * m, 62 * g), UP, F, 16 - 5 * m, 6 if m < 2 else 4, 28, 7, (B,), tilt=0.2)
        for m in range(4):
            for v in (F, S, -F, -S):
                w.plate(G(cx, 462 + 24 * m, 0) + v * (30 - 7 * m), W.unit(v * 2 + UP), np.cross(UP, v), (26, 8, 54 - 14 * m), B)
        w.part = "road"
        for i in range(5):
            x = sg * (226 + 44 * (i + 0.5))
            y = DECK - (0 if i < 2 else 10 * (i - 1) ** 1.35)
            for z in (-1, 0, 1):
                w.plate(G(x, y, 31 * z), W.unit(UP + F * sg * (0 if i < 2 else 0.3)), F, (29, 11, 42), W.BLUE if z else B)
        w.part = "cable"
        for g in (-1, 1):
            for i in range(6):
                t0, t1 = i / 6, (i + 1) / 6
                y = lambda t: DECK + 20 + 190 * (1 - t) ** 2
                stick(w, G(sg * (306 + 150 * t0), y(t0), 60 * g), G(sg * (306 + 150 * t1), y(t1), 60 * g), 12, 12, C)
    w.part = "walk"                                               # and nobody has ever used these
    for g in (-1, 1):
        for i in range(10):
            x = 40 * (i - 4.5)
            for y in (400, 446):
                w.plate(G(x, y, 48 * g), UP, F, (26, 9, 38), A)
            for e in (-1, 1):
                w.plate(G(x, 423, 48 * g + 12 * e), S, W.unit(F + UP * (-1) ** i), (7, 6, 48), C)


def ship(w):
    w.part = "ship"                                               # there is a ship waiting underneath
    for i in range(9):
        z = 40 * (i - 4)
        wd = 46 * (1 - (abs(i - 4) / 4.6) ** 2.4)
        for g in (-1, 1):
            for h in range(2):
                w.plate(G((wd + 5 * h) * g, 18 + 27 * h, z), W.unit(F * g - UP * 0.15), S, (26, 9, 38), C if h else B)
        w.plate(G(0, 56, z), UP, S, (2 * wd * 0.9, 7, 38), W.BLUE)
    for h in range(3):
        w.plate(G(0, 72 + 20 * h, -40), UP, S, (58 - 13 * h, 18, 78 - 16 * h), W.BLUE if h % 2 else A)
    for m in range(3):
        hoop(w, G(0, 72 + 22 * m, 36), UP, F, 16, 8, 21, 8, (C, C, B) if m == 1 else (C,))
    w.part = "smoke"
    for m in range(3):
        hoop(w, G(8 * m, 142 + 17 * m, 48 + 20 * m), UP, F, 10 + 4 * m, 6, 14, 6, (W.BLUE,), tilt=-0.3)
    person(w, G(0, 60, 128), UP, -S, A, B, (2.6, 0.5), 0.8)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or abs(d @ F) < 0.42

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (B, W.BLUE, A)[k % 3], (C, B, C)[k % 3], 1.3, 1 + k % 3, C)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        if abs(d @ F) < 0.40 + 0.16 * smooth(0.6, 0.9, d @ UP):
            return ("river", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 8)
        return ("bank", (C if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * lat + 2 * q) > -0.4 else (C, 0))


def build(w):
    bus(w)
    bridge(w)
    ship(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bus(w)
    bridge(w)
    ship(w)
    city(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "number", "people", "tyre", "hat", "arm", "man", "bus", "cable", "road", "spire", "walk", "tower", "smoke", "ship", "window", "house", "wall", "roof", "river", "bank", "core", "core")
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
    "whole": look(F * 300 + S * 820 + UP * 1040, UP * 740, 104, UP),
    "gap": look(G(20, 200, 240), G(0, 290, 0), 106, UP),
    "under": look(G(40, 100, 90), G(0, 320, -10), 108, S),
    "driver": look(G(205, 330, 50), G(0, 310, 0), 104, UP),
    "top": look(G(-160, 520, 160), G(30, 260, -10), 106, UP),
    "far": look(-F * 460 - S * 840 + UP * 960, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Scrapyard", "cytoplasm": ("Drop", "even"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 3), ("Firefish", "Time", 4), ("Tapirus", "Charge", 2), ("Goose", "Mass", 3), ("Axolotl", "Mass", 2))]
HIVES = []
