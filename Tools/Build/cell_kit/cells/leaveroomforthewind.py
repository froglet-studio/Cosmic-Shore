"""One road, one tree, and nothing else at all as far as the edge in every direction.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "leaveroomforthewind"
SEED = 4195
NAME = "He Hit the Tree"
DESCRIPTION = "It was the only tree for two hundred and fifty miles. It was on all the maps, because there was nothing else to put on them. It stood by itself in the sand with its roots going down as deep as a church, and the camels were not allowed to eat it, and everybody who went past stopped and said good morning to it. Then one night a man came along with a lorry. There was all that room. There was room on the left as far as the sea, and there was room on the right as far as the other sea. They have put up a tree made out of pipes, so that nobody gets lost, and the real one is in a museum, in a little house. Come down the road with the headlights on, see how much room there is, and go round it."
ORIGIN = {
    "maker": "a desert with only one thing in it",
    "today": "a road that goes past the one thing",
    "needs": "the other two hundred and fifty miles",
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


SAND = 1.10                                                      # past this somebody has dug down to see


def rise(d):
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    if r > SAND:
        return R - 2
    return R + 26 + 11 * math.sin(26 * r + 1.5 * math.sin(3 * a)) * smooth(0.06, 0.30, r)


def tree(w):
    """it was on all the maps"""
    g = LEV + 34
    p = [UP * g, UP * (g + 58) + S * 6, UP * (g + 112) + S * 22, UP * (g + 160) + S * 12]
    for i in range(3):
        v = W.unit(p[i + 1] - p[i])
        w.part = "trunk"
        hoop(w, (p[i] + p[i + 1]) / 2, v, F, 25 - 4 * i, 6, np.linalg.norm(p[i + 1] - p[i]) * 0.95, 9, (B, B, W.BLUE), 0.0, 0.5 * (i % 2))
    n = 0
    for k in range(9):                                            # out, and then flat, because of the giraffes there used to be
        a = math.tau * k / 9 + 0.3
        o = F * math.cos(a) + S * math.sin(a)
        r = 78 + 34 * (k % 3)
        q = p[3] + o * r * 0.55 + UP * 44
        e = p[3] + o * r + UP * (74 + 10 * (k % 2))
        w.part = "bough"
        stick(w, p[3] + o * 20, q, 13, 13, B)
        stick(w, q, e, 10, 10, B)
    for h in range(3):
        for r, m in ((22, 5), (58, 10), (95, 16), (132, 22), (166, 26)):
            if h == 2 and r > 100:
                continue
            for i in range(m):
                a = math.tau * (i + 0.5 * h) / m
                n += 1
                if (n * 5) % 7 == 0:
                    continue
                o = F * math.cos(a) + S * math.sin(a)
                w.part = "leaf"
                w.plate(p[3] + o * r + UP * (96 + 25 * h - r * r / 1100 + 8 * math.sin(3 * a + h)), W.unit(UP + o * 0.35 + 0.4 * F * math.sin(n) + 0.4 * S * math.cos(2 * n)), o, (32, 7, 30), A)


def roots(w):
    """thirty five yards straight down, to where the water is"""
    for k in range(11):
        a0 = math.tau * k / 11
        last = None
        m = 26
        for i in range(m):
            r = 0.05 + (2.95 - 0.05) * i / (m - 1)
            a = a0 + 0.24 * math.sin(2.6 * r + 1.7 * k) + 0.09 * math.sin(7 * r + k)
            d = spot(a, r)
            z = (R + 30 if r < SAND - 0.08 else R + 38 + 30 * math.sin(3.1 * r + k)) if r > 0.25 else R + 46
            q = d * z
            if last is not None:
                v = W.unit(q - last)
                th = 23 - 14 * i / m
                w.part = "root"
                if r > SAND - 0.1:
                    hoop(w, (q + last) / 2, v, d, th * 0.72, 5, np.linalg.norm(q - last) * 0.95, 7, (B, B, W.BLUE, B, B), 0.0, 0.5 * (i % 2))
                    if i % 3 == k % 3 and i < m - 4:              # and little ones off it
                        t = np.cross(d, v)
                        for z2 in (-1, 1):
                            stick(w, q + t * z2 * 16, q + t * z2 * 58 + v * 34, 9, 7, B)
                            stick(w, q + t * z2 * 60 + v * 36, q + t * z2 * 78 + v * 78, 6, 5, W.BLUE)
                elif r < 0.42:
                    w.plate((q + last) / 2, d, v, (17, 14, np.linalg.norm(q - last) * 0.95), B)
            last = q
    for h in range(4):                                            # there is not much of it, but there is some
        w.part = "water"
        hoop(w, -UP * (R + 6), UP, F, 24 + 38 * h, 6 + 6 * h, 34, 9, (A,) if h % 2 else (A, W.BLUE), 40.0, 0.5 * (h % 2))


def lorry(w):
    d = spot(0.0, 0.62)                                           # there was all that room
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 34)
    w.part = "lorry"
    for m in (-1, 1):
        for x in (-86, -42, 58):
            hoop(w, c + s * m * 34 + f * x + d * 19, s, f, 15, 7, 13, 8, (W.BLUE,))
        for i in range(3):
            for h in range(2):
                w.plate(c + s * m * 37 + f * (-88 + 40 * i) + d * (54 + 39 * h), s, f, (37, 7, 38), C)
        w.plate(c + s * m * 32 + f * 48 + d * 58, s, f, (44, 7, 48), C)
        w.plate(c + s * m * 32 + f * 34 + d * 94, s, d, (17, 7, 24), C)
        w.plate(c + s * m * 24 + f * 78 + d * 48, f, d, (16, 9, 16), W.BLUE)
        for i in range(8):                                        # with the headlights on
            g = f - s * m * 0.0 + d * (0.02 - 0.09 * i * 0.12)
            w.part = "beam"
            w.plate(c + s * m * (24 + 3 * i) + f * (112 + 25 * i) + d * (48 + 1.5 * i), s, W.unit(f), (5 + 1.6 * i, 4, 20), C if i % 2 else W.BLUE)
            w.part = "lorry"
    for i in range(3):
        w.plate(c + f * (-88 + 40 * i) + d * 132, d, f, (76, 7, 38), C)
    w.plate(c - f * 110 + d * 74, f, d, (66, 7, 78), C)
    w.plate(c + f * 72 + d * 62, f, d, (52, 8, 34), C)
    w.plate(c + f * 50 + d * 108, d, f, (62, 7, 44), C)
    w.part = "man"
    w.plate(c + f * 34 + d * 78, f, d, (24, 14, 26), A)
    w.plate(c + f * 36 + d * 98, f, d, (14, 14, 12), W.BLUE)
    for m in (-1, 1):                                             # where it has been all day
        for i in range(17):
            r = 0.84 + 0.0 * i if False else 0.40 + 0.042 * i
            if 0.44 < r < 0.80:
                continue
            e = spot(m * 0.066 / math.sin(max(r, 0.2)), min(r, SAND - 0.03))
            w.part = "track"
            w.plate(e * (rise(e) + 13), e, turned(e, UP), (15, 5, 18), W.BLUE if i % 2 else B)


def metal(w):
    """so that nobody gets lost"""
    d = spot(math.pi + 0.35, 0.50)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 34)
    w.part = "pipe"
    for h in range(4):
        w.plate(c + d * (22 + 44 * h), f, d, (13, 13, 42), W.BLUE)
    for k in range(6):
        g = math.tau * k / 6
        o = f * math.cos(g) + s * math.sin(g)
        for h in (0, 1):
            stick(w, c + d * (104 + 58 * h) + o * 9, c + d * (142 + 58 * h) + o * 54, 7, 7, W.BLUE)
            w.plate(c + d * (150 + 58 * h) + o * 58, o, d, (16, 16, 16), C)
    e = spot(math.pi - 0.5, 0.62)                                 # and the real one, in a little house
    f = turned(e, UP)
    s = np.cross(e, f)
    c = e * (R + 32)
    w.part = "museum"
    for i in (-1, 1):
        for j in (-1, 1):
            for h in range(3):
                w.plate(c + f * i * 46 + s * j * 46 + e * (22 + 42 * h), f, e, (13, 13, 40), C)
    for z in (-1, 1):
        w.plate(c + e * 158 + s * z * 33, W.unit(e + s * z * 0.8), f, (84, 8, 118), C)
    w.plate(c + e * 8, e, f, (76, 10, 76), W.BLUE)
    w.part = "bough"
    stick(w, c + e * 14, c + e * 66 + s * 7, 16, 16, B)
    stick(w, c + e * 68 + s * 7, c + e * 112 + s * 24, 11, 11, B)
    stick(w, c + e * 68 + s * 7, c + e * 108 - s * 22, 9, 9, B)


def camels(w):
    for i in range(7):                                            # they were not allowed to eat it
        a, r = 1.25 + 0.21 * i, 0.72 + 0.04 * math.sin(2 * i)
        d = spot(a, r)
        f = turned(d, spot(a + 0.1, r) - d)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        if i == 6:
            person(w, c, d, f, A, W.BLUE, (0.5, 1.2), 0.7)
            continue
        w.part = "camel"
        for m in (-1, 1):
            for z in (-1, 1):
                k = 0.22 * m * z
                stick(w, c + f * (z * 25 + 14 * k * 2) + s * m * 11, c + f * z * 23 + s * m * 11 + d * 50, 8, 8, C)
        w.plate(c + d * 66, d, f, (28, 28, 74), C)
        w.plate(c + d * 91, d, f, (20, 20, 30), C)
        stick(w, c + d * 68 + f * 40, c + d * 104 + f * 62, 12, 12, C)
        w.plate(c + d * 112 + f * 72, d, f, (13, 13, 28), C)
        for m in (-1, 1):
            w.plate(c + d * 72 + s * m * 26, s, f, (36, 17, 32), A if i % 2 else B)


def country(w):
    def paint(d, i, h):
        r = math.acos(max(-1.0, min(1.0, d @ UP)))
        if r < SAND:
            k = math.sin(26 * r + 1.5 * math.sin(3 * math.atan2(d @ S, d @ F)))
            return ("sand", C if k > 0.35 else W.BLUE, (i + 2 * h) % 4 == 0 and r > 0.3, 0)
        if r > 2.86:
            return None
        return ("earth", (W.BLUE, B, W.BLUE)[int(r * 9) % 3], (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 48, paint)
    n = 52
    for i in range(n):                                            # the edge of the digging
        d = spot(math.tau * i / n, SAND + 0.015)
        w.part = "edge"
        w.plate(d * (R + 13), turned(d, -UP), d, (math.tau * R * math.sin(SAND) / n * 0.95, 10, 38), C if i % 2 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lorry(w)
    camels(w)
    metal(w)
    tree(w)
    roots(w)
    country(w)
    core(w)
    air.fill(w, "tree", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "man", "beam", "camel", "track", "lorry", "pipe", "museum", "bough", "leaf", "trunk", "water", "root", "edge", "sand", "earth", "core")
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
    "whole": look(F * 640 + S * 640 + UP * 700, UP * 470, 104, UP),
    "lights": look(spot(0.12, 0.95) * 680, UP * 640, 104, UP),
    "tree": look(P(-190, 150, 120), P(0, 0, 190), 104, UP),
    "roots": look(spot(1.0, 1.30) * 640, spot(1.2, 2.3) * 560, 104, UP),
    "water": look(-UP * 700 + F * 330, -UP * 470, 104, F),
    "far": look(-F * 960 + S * 420 + UP * 60, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Croziers", "membrane": "Itisthatway", "cytoplasm": ("Drought", "streams"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("Gallus", "Mass", 4), ("FanWorm", "Time", 4), ("Tridacna", "Space", 4), ("MoleCricket", "Space", 4))]
HIVES = []
