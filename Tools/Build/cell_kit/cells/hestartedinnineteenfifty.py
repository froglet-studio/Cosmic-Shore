"""The biggest ball of string there is, in a small town where nothing else has ever happened.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hestartedinnineteenfifty"
SEED = 4271
NAME = "He Started It with a Bit in His Pocket"
DESCRIPTION = "The biggest ball of string there is, in a small town where nothing else has ever happened. He had a bit in his pocket and he did not want to waste it. After four years they had to move it with a crane, and after that they took the barn off it, and then they put a roof over. Every August everybody comes and does a mile of it each, and there is a pie. The next town but one has got a bigger one, but that was done by one person on their own, so it is a different thing altogether, and do not mention it."
ORIGIN = {
    "maker": "a pocket",
    "today": "a bit of string",
    "needs": "another bit of string",
}
G0 = 456.0
H = W.frame([0.92, 0.20, 0.34], [0.16, 0.92, 0.36])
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


HEART = R + 262.0
BIG = 206.0


def rise(d):
    return R + 2


def ball_of(w):
    # and after that they took the barn off it
    c = UP * HEART
    n = 25
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = 2.399963 * i
        ax = W.unit(UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z))
        u = W.unit(np.cross(ax, F + UP * 0.31))
        v = np.cross(ax, u)
        tilt = 0.30 * math.sin(1.9 * i)
        r = BIG - 9.5 * (i % 6)
        ro = r * math.cos(tilt)
        m = max(24, int(math.tau * ro / 29))
        w.part = "string"
        for j in range(m):
            g = math.tau * j / m
            o = u * math.cos(g) + v * math.sin(g)
            p = c + o * ro + ax * r * math.sin(tilt)
            k = W.unit(p - c)
            w.plate(p, k, W.unit(np.cross(ax, o)), (22, 8.5, math.tau * ro / m * 0.93), B if i % 8 == 3 else W.BLUE if i % 5 == 1 else C)
    w.part = "bit"                                                # he did not want to waste it
    for j in range(16):
        g = math.tau * j / 9
        w.plate(c + (F * math.cos(g) + S * math.sin(g)) * (13 + 1.2 * j) + UP * (3.4 * j - 26), W.unit(F * math.cos(g) + S * math.sin(g)), W.unit(S * math.cos(g) - F * math.sin(g) + UP * 0.1), (9, 8, 11), A)


def roof(w):
    n = 12
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        foot = W.unit(UP * R + o * 292)
        w.part = "post"
        top = UP * (HEART + 170) + o * 300
        stick(w, foot * (R + 2), top, 16, 16, A)
        w.part = "roof"
        for r in range(4):
            x = 296 - 74 * r
            w.plate(UP * (HEART + 186 + 27 * r) + o * (x - 30), W.unit(UP + o * 0.36), v, (74, 9, math.tau * max(x - 34, 26) / n * 0.94), (B if r % 2 else W.BLUE) if i % 2 else (W.BLUE if r % 2 else B))


def strand(k):
    a = 0.5 + math.tau * 2.6 * k
    return spot(a, 0.74 + 2.1 * k)


def mile(w):
    # everybody comes and does a mile of it each
    n = 230
    for i in range(n):
        d = strand(i / n)
        e = strand((i + 1) / n)
        w.part = "end"
        w.plate(d * (R + 54 + 7 * math.sin(i * 0.9)), d, turned(d, e - d), (11, 10, 1.02 * R * float(np.linalg.norm(e - d))), C)
        if i % 5 == 2:
            f = turned(d, e - d)
            s = np.cross(d, f)
            g = W.unit(d * R + s * 32 * (-1) ** i)
            person(w, g * (R + 4), g, turned(g, d - g), (A, B, W.BLUE)[(i // 5) % 3], (C, W.BLUE, A)[(i // 5) % 3], (1.1, 1.1), 0.9 if i % 3 else 0.6)
    c = UP * HEART
    a = strand(0.0)
    p, q = a * (R + 54), c + W.unit(a - UP * 0.3) * (BIG + 4)
    w.part = "end"
    for i in range(7):
        w.plate(p + (q - p) * (i + 0.5) / 7, W.unit(np.cross(q - p, S)), W.unit(q - p), (11, 10, np.linalg.norm(q - p) / 7), C)


def town(w):
    made = []
    for i in range(330):
        z = 0.74 - 1.70 * (i + 0.5) / 330
        a = 2.399963 * i + 0.7
        d = spot(a, math.acos(z))
        if any(d @ e > 0.972 for e in made) or min(1 - d @ strand(j / 160) for j in range(161)) < 0.0085:
            continue
        made.append(d)
        n = len(made)
        f = turned(d, UP + 0.3 * F * math.sin(n))
        s = np.cross(d, f)
        c = d * (R + 2)
        k = n % 8
        if k in (0, 3, 6):                                        # a shop with a tall front and nothing behind it
            w.part = "shop"
            for m in (-1, 1):
                w.plate(c + s * m * 40 + d * 28, s, f, (52, 8, 66), W.BLUE)
            w.plate(c + d * 58, d, f, (76, 8, 62), W.BLUE)
            w.part = "front"
            for m in (-1, 1):
                w.plate(c + f * 38 + s * m * 30 + d * 42, f, d, (30, 8, 80), (A, B, W.BLUE)[(k // 3) % 3])
            w.plate(c + f * 38 + d * 68, f, d, (28, 8, 28), C)
            w.plate(c + f * 58 + d * 48, W.unit(d + f * 0.4), s, (34, 6, 92), (B, W.BLUE, A)[(k // 3) % 3])
        elif k == 4:
            w.part = "tank"
            for j in range(4):
                g = math.tau * (j + 0.5) / 4
                o = f * math.cos(g) + s * math.sin(g)
                stick(w, c + o * 42, c + o * 25 + d * 116, 8, 8, W.BLUE)
            hoop(w, c + d * 142, d, f, 34, 10, 46, 9, (A, W.BLUE), 0.0)
            hoop(w, c + d * 178, d, f, 21, 8, 32, 8, (B,), 0.9)
        elif k in (1, 5):
            w.part = "truck"
            w.plate(c + d * 24, d, f, (38, 18, 100), (B, A)[k == 5])
            w.plate(c + d * 45 + f * 6, d, f, (34, 24, 32), W.BLUE)
            for m in (-1, 1):
                w.plate(c + d * 38 - f * 30 + s * m * 17, s, f, (12, 5, 40), (B, A)[k == 5])
                for x in (-32, 32):
                    w.plate(c + d * 11 + f * x + s * m * 20, s, f, (21, 9, 21), W.BLUE)
        else:
            w.part = "corn"
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    w.plate(c + f * 30 * u + s * 30 * v + d * 26, W.unit(f + s * math.sin(u + 2 * v)), d, (14, 9, 50), A if (u + v) % 2 else B)
    d = W.unit(UP * R + F * 350 - S * 60)                         # and there is a pie
    f = turned(d, F)
    c = d * (R + 2)
    w.part = "pie"
    w.plate(c + d * 52, d, f, (90, 8, 90), W.BLUE)
    w.plate(c + d * 25, f, d, (14, 14, 44), W.BLUE)
    hoop(w, c + d * 65, d, f, 30, 9, 15, 9, (C,), -0.4)
    w.plate(c + d * 74, d, f, (44, 8, 44), B)


def prairie(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if q < 0.66:
            return ("floor", W.BLUE, False, 0)
        k = math.floor(2.5 * a) + math.floor(3 * q)
        return ("prairie", (C, W.BLUE, B, W.BLUE)[k % 4], (i + 2 * h) % 2 == 0 and q > 0.8, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ball_of(w)
    roof(w)
    mile(w)
    town(w)
    prairie(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="car")
    land.first(w, "bit", "end", "string", "hat", "man", "pie", "post", "roof", "front", "shop", "tank", "truck", "corn", "floor", "prairie", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 860, UP * 600, 104, UP),
    "near": look(F * 430 + S * 240 + UP * 600, UP * 740, 104, UP),
    "under": look(F * 250 - S * 230 + UP * 520, UP * 800, 104, UP),
    "inside": look(UP * HEART - F * 95 + S * 30, UP * HEART + F * 120, 104, UP),
    "line": look(strand(0.34) * (R + 190), strand(0.42) * (R + 50), 104, strand(0.38)),
    "far": look(-F * 900 - S * 380 + UP * 480, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Windings", "membrane": "Knotwork", "cytoplasm": ("Harvest", "streams"), "sky": "Hamlet"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 2), ("Musca", "Charge", 4), ("Gallus", "Space", 4), ("Greyhound", "Time", 4), ("Goose", "Time", 4))]
HIVES = []
