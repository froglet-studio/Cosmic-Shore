"""Boats going up a grassy hill on a railway, out of one canal and over the top and down into the next one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itgoesoverthehill"
SEED = 4183
NAME = "The Boat Goes by Train from Here"
DESCRIPTION = "There is a hill in the way. They could have dug a staircase of locks, but somebody had a better idea. The boat goes along the canal till the canal stops, and there is a cradle waiting for it there, under the water. Then a wire starts to pull, and the whole boat comes up out of the water, dripping, with everybody still sitting on it having their coffee, and goes off up the grass. Another one is coming down the other side to balance it. A water wheel does all of it. The cows do not even look round. Go up the rails behind a boat, over the top, and splash in at the other side."
ORIGIN = {
    "maker": "two canals, and a hill in the way",
    "today": "a wire, a water wheel, and a cradle under the water",
    "needs": "another boat to come down",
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


LEAD = 0.5
HI = 236.0
END = 0.74                                                        # where the water stops


def off(b):
    return (b - LEAD + math.pi) % math.tau - math.pi


def over(b):
    t = max(0.0, 1 - (off(b) / 0.80) ** 2)
    return HI * t * t


def bearing(e):
    return math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))


def track(b, y):
    """a place on the rails, and which way is up the hill"""
    p = at(b, y) * (R + over(b))
    q = at(b + 0.02, y) * (R + over(b + 0.02))
    f = W.unit(q - p)
    u = W.unit(at(b, y) - f * (at(b, y) @ f))
    return p, u, f, np.cross(u, f)


def boat(w, c, u, f, col, n=6):
    s = np.cross(u, f)
    for i in range(n):
        x = (i - (n - 1) / 2) * 30
        k = 1 - 0.55 * max(0, i - n + 2.2) / 1.2
        for m in (-1, 1):
            w.part = "boat"
            w.plate(c + f * x + s * m * 34 * k + u * 12, W.unit(s * m - u * 0.2), f, (28, 7, 29), col)
        w.plate(c + f * x, u, f, (60 * k, 7, 29), col)
        if 0 < i < n - 1:
            w.part = "awning"
            w.plate(c + f * x + u * 66, u, f, (62, 6, 28), W.BLUE if i % 2 else A)
            for m in (-1, 1):
                w.part = "rider"                                  # having their coffee
                w.plate(c + f * x + s * m * 14 + u * 27, s, u, (17, 13, 24), (A, B, C)[(i + (m > 0)) % 3])
                w.plate(c + f * x + s * m * 14 + u * 46, s, u, (12, 12, 12), W.BLUE)
    for i in (0, n - 1):
        for m in (-1, 1):
            w.part = "post"
            w.plate(c + f * (i - (n - 1) / 2) * 24 + s * m * 26 + u * 44, s, u, (5, 5, 42), W.BLUE)


def cradle(w, b, y, way):
    p, u, f, s = track(b, y)
    f, s = f * way, s * way
    for m in (-1, 1):
        for i in range(4):
            w.part = "cradle"
            w.plate(p + u * 27 + s * m * 47 + f * (i - 1.5) * 44, s, f, (13, 9, 42), C)
        for i in (-1, 1):
            w.plate(p + u * 58 + s * m * 47 + f * i * 74, s, u, (9, 9, 60), C)
            w.part = "wheel"
            w.plate(p + u * 13 + s * m * 40 + f * i * 62, s, W.unit(f + u), (21, 8, 21), W.BLUE)
    boat(w, p + u * 34, u, f, (C, B)[y > 0], 6)


def boats(w):
    cradle(w, LEAD - 0.40, -0.16, 1)
    cradle(w, LEAD + 0.36, 0.16, -1)                              # and another one coming down to balance it
    for i in range(9):
        b = LEAD + 1.0 + (math.tau - 2.0) * i / 8
        y = 0.10 * (-1) ** i
        p, u, f, s = seat(b, y)
        boat(w, p + u * 8, u, f * (1 if i % 2 else -1), (C, B, A)[i % 3], 5)
        w.part = "ripple"
        for m in (-1, 1):
            w.plate(p + u * 6 - f * 96 * (1 if i % 2 else -1) + s * m * 30, u, W.unit(f + s * m * 0.4), (7, 5, 60), W.BLUE)


def rails(w):
    n = 46
    for i in range(n):
        b = LEAD - 0.86 + 1.72 * (i + 0.5) / n
        for y in (-0.16, 0.16):
            p, u, f, s = track(b, y)
            L = 1.72 * (R + over(b)) / n * 1.06
            for m in (-1, 1):
                w.part = "rail"
                w.plate(p + u * 5 + s * m * 34, u, f, (8, 7, L), C)
            if i % 2:
                w.part = "sleeper"
                w.plate(p + u * 0, u, s, (12, 5, 86), W.BLUE)
            w.part = "wire"
            w.plate(p + u * 15, u, f, (4, 4, L), W.BLUE)
    for m in (-1, 1):                                             # the wire goes round here, at the top
        d = at(LEAD, m * 0.33)
        f = turned(d, at(LEAD + 0.1, m * 0.33) - d)
        s = np.cross(d, f)
        c = d * (R + HI + 70)
        for j in range(14):                                       # a water wheel does all of it
            g = math.tau * j / 14
            o = d * math.cos(g) + f * math.sin(g)
            w.part = "mill"
            w.plate(c + o * 68, W.unit(o + np.cross(s, o) * 0.5), s, (28, 6, 44), A)
            if j % 2 == 0:
                w.plate(c + o * 32, s, o, (8, 8, 50), W.BLUE)
        for h in range(2):
            w.part = "house"
            for e in (-1, 1):
                w.plate(d * (R + HI + 20 + 42 * h) + s * 64 * m * -1 * 1.0 + f * e * 40, f, s, (40, 8, 50), B)
        w.plate(d * (R + HI + 98) - s * 64 * m, d, f, (66, 8, 100), C)


def hill(w):
    HERE.clear()
    for k in range(520):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        b = bearing(e)
        if abs(q) < 0.46 or any(e @ v > math.cos(0.165) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        c = e * (R + over(b) * fade(q))
        f = turned(e, at(b + 0.3 * (-1) ** n, q) - e)
        s = np.cross(e, f)
        if n % 2:                                                 # they do not even look round
            w.part = "cow"
            w.plate(c + e * 42, e, f, (28, 32, 62), W.BLUE if n % 4 == 1 else C)
            w.plate(c + e * 34 + f * 42, f, e, (19, 22, 24), C if n % 4 == 1 else W.BLUE)
            for i in (-1, 1):
                for m in (-1, 1):
                    w.plate(c + e * 13 + f * i * 22 + s * m * 8, f, e, (9, 9, 25), W.BLUE)
        elif n % 3 == 0:
            for h in range(2):
                r = (34, 24)[h]
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "tree"
                    w.plate(c + e * (54 + 32 * h) + o * r, W.unit(o + e * 0.6 * h), W.unit(np.cross(e, o)), (33, 8, r * 1.12), B)
            w.plate(c + e * 20, f, e, (12, 12, 38), W.BLUE)

    def paint(e, i, h):
        q = lat(e)
        b = bearing(e)
        if abs(q) < 0.27 and abs(off(b)) > END:
            return ("canal", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        if abs(q) < 0.27:
            return ("grass", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("grass", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], abs(q) > 0.5 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + over(bearing(e)) * fade(lat(e)), 48, paint)


def fade(q):
    x = max(0.0, min(1.0, (abs(q) - 0.45) / 0.75))
    return 1 - x * x * (3 - 2 * x)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    boats(w)
    rails(w)
    hill(w)
    core(w)
    air.fill(w, "boat", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "rider", "awning", "post", "wheel", "wire", "ripple", "cradle", "rail", "boat", "sleeper", "mill", "cow", "house", "tree", "canal", "grass", "core")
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
    "whole": look(at(LEAD - 0.35, -0.72, 1130), at(LEAD, 0.0, 590), 104, at(LEAD)),
    "up": look(at(LEAD - 0.90, -0.13, 575), at(LEAD - 0.30, -0.15, 720), 104, at(LEAD - 0.7)),
    "top": look(at(LEAD - 0.10, 0.02, R + HI + 110), at(LEAD + 0.62, 0.16, 560), 104, at(LEAD)),
    "splash": look(at(LEAD + 1.22, 0.05, 560), at(LEAD + 0.4, 0.12, 640), 104, at(LEAD + 1.0)),
    "wheel": look(at(LEAD - 0.30, 0.14, R + HI + 130), at(LEAD, 0.33, R + HI + 60), 104, at(LEAD)),
    "far": look(at(LEAD + 1.5, 0.5, 1130), at(LEAD + 0.9, 0.0, 560), 104, at(LEAD + 1.0)),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Rails", "cytoplasm": ("Pond", "clumps"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Charge", 4), ("Paddlefish", "Space", 4), ("Waterscorpion", "Mass", 4), ("Carassius", "Time", 4), ("Beaver", "Mass", 2))]
HIVES = []
