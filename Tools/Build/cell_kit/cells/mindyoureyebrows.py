"""A ladle as big as a house, full of steel as bright as the sun, being carried across a very large shed on a hook.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindyoureyebrows"
SEED = 4231
NAME = "Nobody Wears a Nylon Shirt in Here"
DESCRIPTION = "A bucket as big as a house, full of steel as bright as the sun, being carried across a very large shed on a hook. The man who drives the crane is up in the roof with a flask. He tips it a little at a time into a row of moulds, and it goes white and then yellow and then orange. The sparks go everywhere and then go out. Everybody has got a silver coat on. There is a cat, and she knows exactly where to sit."
ORIGIN = {
    "maker": "a very hot stone, and a very big spoon",
    "today": "heat",
    "needs": "everybody to stand over there",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.95, 0.00, 0.31])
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


def rise(d):
    return R - 2


def shed(w):
    for i in range(12):
        t = (i - 5.5) * 0.235
        o = F * math.cos(t) - UP * math.sin(t)
        for m in (-1, 1):
            d = W.unit(run(t, m * 262))
            for h in range(7):
                w.part = "post"
                w.plate(d * (R + 26 + 54 * h), S, d, (19, 24, 52), B if h % 2 else W.BLUE)
            w.part = "rail"                                       # the crane goes along this
            w.plate(d * (R + 402) - S * m * 6, d, o, (20, 17, 0.235 * (R + 402) * 0.96), C if i % 3 == 0 else B)
        for j in range(8):
            z = (j - 3.5) * 76
            c = run(t, 0, 0)
            u = W.unit(c)
            y = 520 - 0.0011 * z * z
            w.part = "truss"
            w.plate(u * (R + y) + S * z, W.unit(u + S * 0.0022 * z), W.unit(S - u * 0.0022 * z), (15, 12, 75), B)
            if i < 11 and (i + j) % 3 == 0:
                w.part = "roof"
                v = W.unit(run(t + 0.1175))
                w.plate(v * (R + y + 11) + S * z, W.unit(v + S * 0.0022 * z), W.unit(S - v * 0.0022 * z), (108, 7, 74), W.BLUE)


def ladle(w):
    # nobody has ever spilt it. Not all of it
    u = UP
    w.part = "bridge"
    for i in range(11):
        for m in (-1, 1):
            w.plate(u * (R + 424) + S * (i - 5) * 50 + F * m * 34, u, S, (17, 30, 48), A if i % 2 else W.BLUE)
    for i in (-1, 1):
        w.plate(u * (R + 432) + S * i * 260, u, F, (34, 24, 128), A)
    cab = u * (R + 388) + S * 196 + F * 60
    w.part = "cab"
    for o, g in ((F, u), (-F, u), (S, u), (-S, u)):
        w.plate(cab + o * 27 - u * 4, o, g, (52, 7, 32), A)
    w.plate(cab - u * 24, u, F, (54, 7, 54), A)
    w.part = "man"
    w.plate(cab + u * 4, F, u, (26, 16, 30), C)
    w.plate(cab + u * 28, F, u, (16, 16, 16), W.BLUE)
    w.plate(cab + u * 39, u, F, (21, 6, 25), B)
    c = u * (R + 236)
    tip = 0.62
    v = W.unit(u * math.cos(tip) + F * math.sin(tip))
    g = W.unit(F * math.cos(tip) - u * math.sin(tip))
    w.part = "ladle"
    for h in range(4):
        hoop(w, c + v * (38 * h - 62), v, g, 66 + 7 * h, 12, 37, 13, (B, B, W.BLUE) if h != 3 else (B,), -0.14, 0.5 * (h % 2))
    w.plate(c - v * 84, v, g, (104, 11, 104), B)
    w.part = "steel"
    for r, n in ((0, 1), (34, 6), (62, 11)):
        for j in range(n):
            a = math.tau * j / n
            o = g * math.cos(a) + S * math.sin(a)
            w.plate(c + v * 44 + o * r, v, np.cross(v, o) if n > 1 else g, (29, 9, 34 if n > 1 else 34), C)
    lip = c + v * 58 + g * 92
    q = lip
    for j in range(9):                                            # white, and then yellow, and then orange
        nxt = q + F * (13 - 1.2 * j) - u * (4 + 5.6 * j)
        if nxt @ u < math.sqrt(R * R - (nxt @ F) ** 2) + 56:
            break
        y = W.unit(nxt - q)
        for m in (0, 1):
            e = (S, W.unit(np.cross(y, S)))[m]
            w.plate((q + nxt) / 2 + e * (8 if m else 0), e, y, (24 - 1.2 * j, 8, np.linalg.norm(nxt - q) * 0.98), C)
        q = nxt
    w.part = "hook"
    for m in (-1, 1):
        stick(w, c + S * m * 104, u * (R + 414) + S * m * 104, 14, 14, A)
        hoop(w, c + S * m * 102, S, u, 17, 7, 11, 9, (A,))
    w.part = "spark"
    for i in range(110):
        a = 2.399963 * i
        r = 30 + 200 * ((i * 0.618) % 1.0) ** 0.8
        o = F * math.cos(a) + S * math.sin(a)
        y = 20 + 170 * ((i * 0.377) % 1.0) * (1 - r / 330)
        vv = W.unit(o * 0.8 + u * (0.9 - r / 130))
        p = q + o * r + u * y
        if np.linalg.norm(p) < R + 14:
            continue
        w.plate(p, W.unit(np.cross(vv, np.cross(u, o))), vv, (6, 5, 13 + (i % 4) * 4), C)


def moulds(w):
    for i in range(13):
        t = 0.36 + (i - 1) * 0.155
        d = W.unit(run(t))
        f = turned(d, F * math.cos(t) - UP * math.sin(t))
        c = d * (R + 5)
        hot = i < 6
        w.part = "mould"
        for m in (-1, 1):
            w.plate(c + S * m * 27 + d * 34, S, d, (52, 10, 62), B)
            w.plate(c + f * m * 27 + d * 34, f, d, (44, 9, 62), B if i % 2 else W.BLUE)
        w.part = "steel"
        w.plate(c + d * (56 if hot else 48), d, f, (43, 8, 43), C if hot else W.BLUE)
    for i in range(14):                                           # these came out this morning
        t = -0.36 - (i // 2) * 0.17
        d = W.unit(run(t, 48 * (1 if i % 2 else -1)))
        f = turned(d, F)
        w.part = "ingot"
        for m in (-1, 1):
            w.plate(d * (R + 40) + S * m * 19, S, d, (40, 9, 72), C if i < 6 else W.BLUE)
            w.plate(d * (R + 40) + f * m * 19, f, d, (28, 9, 72), C if i < 6 else B)
        w.plate(d * (R + 80), d, f, (38, 8, 38), C if i < 8 else W.BLUE)
    for i, (t, z, arms) in enumerate(((0.20, 150, (2.6, 0.4)), (0.42, -118, (1.4, 1.4)), (0.66, 112, (0.4, 1.4)), (-0.12, -168, (0.4, 0.4)), (-0.34, 160, (2.4, 2.4)), (0.92, -110, (1.4, 1.4)), (-0.70, -150, (0.4, 2.5)), (1.2, 130, (0.4, 0.4)))):
        d = W.unit(run(t, z))
        f = turned(d, UP * 1.0 - S * z / 200)
        person(w, d * (R + 5), d, f, A, (B, C)[i % 2], arms, 1.0)
        if i in (1, 5):
            w.part = "rod"
            e = d * (R + 66) + f * 20
            stick(w, e, e + f * 100 - d * 10, 8, 8, W.BLUE)
    # she knows exactly where
    d = W.unit(run(-0.05, 214))
    f = turned(d, F * 0.7 - S)
    s = np.cross(d, f)
    c = d * (R + 5)
    w.part = "cat"
    for h in range(3):
        w.plate(c + d * (12 + 15 * h) - f * (6 - 3 * h), W.unit(d + f * 0.3), s, (30 - 5 * h, 15, 30 - 6 * h), A)
    w.plate(c + d * 60 + f * 7, f, d, (22, 18, 25), A)
    for m in (-1, 1):
        w.plate(c + d * 76 + f * 5 + s * m * 8, f, W.unit(d + s * m * 0.3), (9, 6, 13), C)
        w.plate(c + f * 14 + s * m * 8 + d * 12, f, d, (8, 9, 23), W.BLUE)
    for j in range(4):
        w.plate(c - f * 24 + s * (12 + 13 * j) + d * (8 + j * j), d, s, (8, 8, 14), A)


def works(w):
    for q in range(5):                                            # where it comes from
        a = math.pi / 2 + (q - 2) * 0.62
        d = W.unit(-UP * 0.55 + F * math.cos(a) * -0.2 + (S * math.sin(a - math.pi / 2) + -F * math.cos(a - math.pi / 2)) * 0.83)
        f = turned(d, UP)
        c = d * (R + 2)
        w.part = "furnace"
        for h in range(7):
            r = (48, 58, 62, 56, 44, 34, 28)[h]
            hoop(w, c + d * (26 + 46 * h), d, f, r, 9, 45, 10, (B, W.BLUE, B) if h % 2 else (B,), (-0.2, -0.1, 0.05, 0.2, 0.25, 0.15, 0)[h], 0.5 * (h % 2))
        w.part = "fire"
        hoop(w, c + d * 340, d, f, 19, 6, 44, 8, (C,), -0.2)
        w.part = "pipe"
        for j in range(5):
            w.plate(c + d * (300 - 58 * j) + np.cross(d, f) * (76 + 5 * j), np.cross(d, f), d, (18, 18, 56), A if j % 2 else W.BLUE)
    for q in range(6):                                            # and where it all goes
        a = math.tau * q / 6 + 0.3
        d = W.unit(-UP * 0.90 + (F * math.cos(a) + S * math.sin(a)) * 0.44)
        c = d * (R + 2)
        w.part = "chimney"
        for h in range(6):
            hoop(w, c + d * (30 + 56 * h), d, F, 26 - 2 * h, 6, 54, 9, (C, W.BLUE) if h % 2 else (C,), 0.04, 0.5 * (h % 2))
        w.part = "smoke"
        for j in range(4):
            p = c + d * (390 + 42 * j) + turned(d, F) * (9 * j * j)
            hoop(w, p, W.unit(d + turned(d, F) * 0.3 * j), S, 24 + 9 * j, 6, 40, 8, (W.BLUE, B), 0.2, 0.5 * (j % 2))
    for i in range(12):                                           # a little train of it
        t = 1.72 + 0.19 * i
        d = W.unit(run(t, -150))
        f = turned(d, F * math.cos(t) - UP * math.sin(t))
        w.part = "wagon"
        if i == 0:
            for h in range(2):
                hoop(w, d * (R + 44) + f * (22 * h * 2 - 22), f, d, 27, 7, 42, 9, (A,))
            w.plate(d * (R + 90) + f * 22, f, d, (17, 17, 40), B)
            continue
        hoop(w, d * (R + 44), d, f, 31, 7, 40, 9, (A, W.BLUE), -0.3)
        w.plate(d * (R + 58), d, f, (46, 7, 46), C)
        w.plate(d * (R + 16), d, f, (44, 9, 78), B)

    def paint(d, i, h):
        return ("floor", (W.BLUE, W.BLUE, B, W.BLUE, C)[(i // 2 + 2 * h) % 5] if d @ UP < 0.1 else (W.BLUE if (i + h) % 6 else B), (i + 2 * h) % 3 == 0 and d @ UP < 0.35, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ladle(w)
    moulds(w)
    shed(w)
    works(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "spark", "cat", "rod", "hook", "cab", "steel", "ladle", "mould", "ingot", "bridge", "rail", "post", "truss", "roof", "fire", "pipe", "wagon", "chimney", "furnace", "smoke", "floor", "core")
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
    "whole": look(F * 760 + S * 560 + UP * 620, UP * 600, 104, UP),
    "shed": look(run(-1.0, 90, 190), run(0.1, 0, 210), 104, UP),
    "pour": look(run(0.62, 170, 150), run(0.12, 0, 190), 104, UP),
    "cab": look(UP * (R + 460) + S * 130 - F * 150, UP * (R + 260) + F * 120, 104, UP),
    "furnaces": look(-F * 960 - UP * 300, -F * 420 - UP * 300, 104, UP),
    "far": look(-F * 780 - S * 700 + UP * 460, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Crockery", "membrane": "Girders", "cytoplasm": ("Kindling", "streams"), "sky": "Whosnext"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heloderma", "Mass", 4), ("Vinegaroon", "Space", 4), ("Litocranius", "Charge", 4), ("Gazelle", "Time", 4), ("Upupa", "Charge", 4))]
HIVES = []
