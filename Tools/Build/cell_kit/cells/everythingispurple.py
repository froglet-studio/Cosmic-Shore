"""Hills with purple rows combed all the way over them, one stone house, and a noise like an engine.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everythingispurple"
SEED = 4202
NAME = "It Is Not an Engine"
DESCRIPTION = "It looks as if somebody has gone over the hills with a comb. There are nine hundred rows, and there is just enough room in between them for a person with a basket and no opinions. It goes up over the top of that hill and down behind it and it comes back on the next one. Everybody's socks smell of it from here to the sea. If you stand still there is a noise, all round, as if somebody has left a lorry running. It is not a lorry. It is about four million bees. They are not interested in you at all. There is a line of white boxes for them under the trees, and there is a man in a hat with a curtain on it, and he is asleep. Fly down one row the whole way, over the top of the hill, and listen."
ORIGIN = {
    "maker": "some hills, and somebody with a very big comb",
    "today": "nine hundred rows",
    "needs": "four million bees",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


HILL = land.noise(SEED + 1, 2.7)
TURN = land.noise(SEED + 2, 1.7)
FARM = spot(0.9, 0.52)
STEP = 0.082


def rise(d):
    k = np.asarray(HILL(d))
    near = np.exp(-((1 - np.asarray(d) @ FARM) / 0.035) ** 2)
    return R - 4 + (76 + 74 * np.tanh(0.9 * k)) * (1 - near) + 52 * near


def height(d):
    return float(rise(d))


def yellow(d):
    """next door they do sunflowers"""
    return float(TURN(d)) > 0.15


def rows(w):
    V, _ = land.ball()
    phase = np.arccos(np.clip(V @ W.unit(F + 0.4 * UP), -1, 1)) + 0.17 * TURN(V)
    n = 0
    for j in range(2, 52):
        for run in land.lines(phase - j * STEP, 0.0):
            if land.span(run) < 0.2:
                continue
            P0, G, L = land.even(run, max(3, round(land.span(run) * 520 / 41)))
            for k, (c, g, l) in enumerate(zip(P0, G, L)):
                if c @ FARM > math.cos(0.24) or any(c @ q > math.cos(0.055) for q in PUT):
                    continue
                n += 1
                s = np.cross(c, g)
                z = height(c)
                m = 0.02
                gg = (height(W.unit(c + g * m)) - height(W.unit(c - g * m))) / (2 * m * z)
                gs = (height(W.unit(c + s * m)) - height(W.unit(c - s * m))) / (2 * m * z)
                a = W.unit(g + c * gg)
                u = W.unit(c - g * gg - s * gs)
                x = np.cross(u, a)
                if yellow(c):
                    w.part = "sunflower"
                    w.plate(c * z + u * 17, x, u, (6, 6, 27), A)
                    w.plate(c * z + u * 38, W.unit(a + u * 0.5), x, (30, 6, 30), C)
                    w.plate(c * z + u * 39 + W.unit(a + u * 0.5) * 6, W.unit(a + u * 0.5), x, (14, 5, 14), B)
                    continue
                w.part = "lavender"
                q = l * z * math.sqrt(1 + gg * gg) * 0.95
                for o in (-1, 1):
                    w.plate(c * z + u * 17 + x * o * 7, W.unit(x * o + u * 0.55), a, (22, 6, q), B)
                if k % 2 == 0:
                    w.plate(c * z + u * 30, x, W.unit(u + a * 0.3 * math.sin(k)), (6, 6, 15), W.BLUE)
                if (k * 5 + j) % 11 == 0:
                    w.sow(c * (z + 30), c, (W.BED, W.LEDGE)[k % 2])


def farm(w):
    d = FARM
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (height(d) + 5)
    for h in range(2):                                            # one stone house
        for m in (-1, 1):
            w.part = "house"
            for i in range(3):
                w.plate(c + s * m * 38 + f * (i - 1) * 40 + d * (24 + 42 * h), s, f, (40, 9, 38), W.BLUE if h or i != 1 or m < 0 else A)
            w.plate(c + f * m * 60 + d * (24 + 42 * h), f, s, (40, 9, 70), W.BLUE)
            w.part = "roof"
            for i in range(3):
                w.plate(c + s * m * 24 + f * (i - 1) * 44 + d * (106 - 0 * h) + d * 0.1, W.unit(d + s * m * 0.55), f, (56, 8, 42), C) if h == 0 else None
    w.part = "house"
    w.plate(c + f * 46 + d * 138, f, d, (18, 18, 38), W.BLUE)
    for i in range(9):                                            # trees like closed umbrellas
        a = 0.6 + 0.62 * i
        e = W.unit(d * R + (f * math.cos(a) + s * math.sin(a)) * (92 + 14 * (i % 2)))
        q = e * (height(e) + 3)
        k = 0.85 + 0.12 * (i % 3)
        w.part = "tree"
        for h, r in enumerate((13, 18, 19, 15, 9)):
            hoop(w, q + e * (22 + 37 * h) * k, e, f, r * k, 5, 36 * k, 7, (A,), (-0.1, 0, 0.05, 0.12, 0.2)[h], 0.5 * (h % 2))
    for i in range(6):                                            # white boxes for them
        e = W.unit(d * R + s * (i - 2.5) * 30 - f * 124)
        q = e * (height(e) + 4)
        g = turned(e, f)
        w.part = "box"
        for h in range(2):
            w.plate(q + e * (13 + 21 * h), e, g, (22, 19, 22), W.BLUE if h else C)
        w.plate(q + e * 47, e, g, (28, 5, 28), W.BLUE)
    e = W.unit(d * R - f * 122 + s * 104)                         # and he is asleep
    q = e * (height(e) + 5)
    g = turned(e, f)
    t = np.cross(e, g)
    w.part = "man"
    w.plate(q + e * 26, W.unit(e * 0.7 - g), W.unit(e + g * 0.7), (28, 14, 42), W.BLUE)
    w.plate(q + e * 9 + g * 33, e, g, (24, 12, 42), B)
    w.plate(q + e * 56 - g * 20, g, e, (18, 18, 18), W.BLUE)
    w.plate(q + e * 68 - g * 22, e, g, (44, 5, 44), C)
    for a in range(4):
        o = g * math.cos(math.pi / 2 * a) + t * math.sin(math.pi / 2 * a)
        w.plate(q + e * 54 - g * 22 + o * 20, o, e, (30, 3, 22), W.BLUE)


def bees(w):
    """it is not a lorry"""
    for n in range(17):
        z = 1 - 2 * ((n * 0.7549 + 0.1) % 1.0)
        a = math.tau * ((n * 0.5698 + 0.33) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if n == 0:
            d = W.unit(FARM + 0.2 * S)
        for i in range(8):
            g = 2.4 * i
            f0 = turned(d, F if abs(d @ F) < 0.8 else S)
            e = W.unit(d * 560 + (f0 * math.cos(g) + np.cross(d, f0) * math.sin(g)) * 30 * math.sqrt(i))
            f = turned(e, f0 * math.cos(3 * g) + np.cross(d, f0) * math.sin(3 * g))
            s = np.cross(e, f)
            c = e * (height(e) + 74 + 28 * math.sin(2.7 * i))
            w.part = "bee"
            w.plate(c - f * 9, e, f, (13, 13, 9), C)
            w.plate(c, e, f, (15, 15, 7), B)
            w.plate(c + f * 9, e, f, (13, 13, 9), C)
            for m in (-1, 1):
                w.plate(c + s * m * 16 + e * 9, W.unit(e - s * m * 0.5), W.unit(s * m - f * 0.4), (11, 3, 20), W.BLUE)


def pickers(w):
    PUT.clear()
    for i in range(16):
        d = spot(2.4 * i + 0.4, 0.42 + 0.145 * i)
        if d @ FARM > math.cos(0.3):
            continue
        PUT.append(d)
        f = turned(d, F)
        c = d * (height(d) + 6)
        person(w, c, d, f, (C, W.BLUE, A)[i % 3], C, ((0.7, 1.3), (0.4, 0.4))[i % 2], 0.62)
        w.part = "man"
        hoop(w, c - f * 26 + d * 46, d, f, 13, 6, 26, 5, (C,), 0.2)
        w.plate(c - f * 26 + d * 60, d, f, (17, 7, 17), B)


PUT = []


def country(w):
    def paint(d, i, h):
        return ("field", A if yellow(d) or d @ FARM > math.cos(0.26) else W.BLUE, False, 0)
    ground(w, height, 42, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    pickers(w)
    farm(w)
    bees(w)
    rows(w)
    country(w)
    core(w)
    air.fill(w, "pot", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, 18, 4, second="moth")
    land.first(w, "man", "box", "bee", "roof", "house", "tree", "sunflower", "lavender", "field", "core")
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
    "whole": look(F * 420 + S * 760 + UP * 760, UP * 420, 104, UP),
    "row": look(spot(2.6, 0.6) * 690, spot(2.9, 1.1) * 590, 104, UP),
    "farm": look(spot(0.35, 0.86) * 690, FARM * 590, 104, UP),
    "yellow": look(spot(4.2, 0.9) * 670, spot(4.7, 0.5) * 590, 104, UP),
    "top": look(UP * 1000 + S * 60, UP * 400, 104, F),
    "far": look(-F * 960 - S * 420 + UP * 420, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Pollen", "membrane": "Honeycomb", "cytoplasm": ("Orchard", "streams"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Space", 4), ("Weta", "Mass", 4), ("Caprella", "Time", 4), ("Stegosaur", "Charge", 2), ("Argusianus", "Time", 4))]
HIVES = []
