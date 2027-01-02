"""All the chimneys of one city having their necks brushed on the same morning.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "brushesoutofthetop"
SEED = 4235
NAME = "Shut the Window, They Have Started"
DESCRIPTION = "All the chimneys of one city having their necks brushed on the same morning. The brushes come out at the top, round and black, one after another, like flowers. There is a man in a tall hat on every roof, and a boy on the ground outside, who has to shout when he sees it. Downstairs somebody has forgotten to cover the piano. If you shake hands with one of them it is lucky, but then you have to wash."
ORIGIN = {
    "maker": "a city with nine thousand fires",
    "today": "soot",
    "needs": "somebody to hold a sheet over the piano",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.05, 0.34])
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


def brush(w, c, d, r, hue, trim, high=1):
    # round, and black, and it was not that colour when it went in
    a, b = W.tangent_pair(d)
    for layer in range(1 + high):
        n = 11 if r < 60 else 18
        for j in range(n):
            g = math.tau * (j + 0.5 * layer) / n
            o = a * math.cos(g) + b * math.sin(g)
            v = W.unit(o + d * (0.12 + 0.5 * layer))
            w.part = "brush"
            w.plate(c + d * layer * r * 0.10 + v * r * 0.58, W.unit(np.cross(v, np.cross(d, o))), v, (math.tau * r * 0.55 / n * 0.62, 6, r * 0.86), hue if j % 2 else trim)
    w.plate(c + d * r * 0.34, d, a, (r * 0.4, r * 0.3, r * 0.4), hue)


def chimney(w, c, d, f, k, tall, hue, out):
    s = np.cross(d, f)
    n = max(1, round(tall / 46))
    for h in range(n):
        for o, g in ((f, s), (-f, s), (s, f), (-s, f)):
            w.part = "chimney"
            w.plate(c + o * 15 * k + d * tall * (h + 0.5) / n, o, d, (22 * k, 8 * k, tall / n * 0.96), hue if h % 2 == 0 else W.BLUE)
    w.plate(c + d * (tall + 4), d, f, (44 * k, 8 * k, 44 * k), hue)
    top = c + d * (tall + 10)
    if out:
        w.part = "pole"
        w.plate(top + d * 16 * k, f, d, (7 * k, 7 * k, 30 * k), W.BLUE)
        brush(w, top + d * 34 * k, d, 40 * k, B, W.BLUE, 0 if k < 1.5 else 1)
        w.part = "soot"
        for j in range(5):
            g = math.tau * j / 5
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(top + o * (30 + 8 * (j % 2)) * k + d * (10 + 9 * j) * k, W.unit(o + d), W.unit(s + d * 0.3), (9 * k, 7, 10 * k), B)
    else:
        w.part = "pot"
        hoop(w, top + d * 16 * k, d, f, 9 * k, 5, 28 * k, 6, (C,), -0.1)


def biggest(w):
    # the opera house. It has not been done since the old king
    c = UP * (R + 2)
    w.part = "opera"
    for h in range(3):
        n = 16
        hoop(w, c + UP * (26 + 48 * h), UP, F, 128 - 6 * h, n, 46, 12, (W.BLUE, C) if h != 1 else (W.BLUE, A), 0.0, 0.5 * (h % 2))
    for h in range(4):
        hoop(w, c + UP * (160 + 22 * h - 2.4 * h * h), UP, F, 106 - 28 * h, 14 - 3 * h, 36, 10, (C, C, W.BLUE), 0.75 + 0.75 * h)
    chimney(w, c + UP * 208, UP, F, 2.0, 100, B, 1)
    d = spot(0.9, 0.30)
    person(w, c + UP * 180 + (F * 0.62 + S * 0.78) * 84, UP, W.unit(-F - S * 0.4), B, A, (2.6, 1.4), 1.15)


RINGS = ((0.50, 14), (0.84, 22), (1.18, 28), (1.52, 30), (1.88, 28), (2.24, 22), (2.60, 14))


def streets(w):
    m = 0
    for q, (r, n) in enumerate(RINGS):
        wide = math.tau * math.sin(r) * R / n
        for i in range(n):
            m += 1
            a = math.tau * (i + 0.5 * (q % 2)) / n
            d = spot(a, r)
            f = turned(d, UP if q < 6 else F)
            s = np.cross(d, f)
            many = 1 + (i * 5 + q * 3) % 3 // 1 % 2 + (1 if q % 2 else 0)
            hue = (C, W.BLUE, A, W.BLUE, C, B)[(i // 2 + q) % 6]
            if i % 9 == 7:
                continue
            c = d * (R + 4)
            for h in range(many):
                w.part = "house"
                for g in (-1, 1):
                    w.plate(c + f * g * 34 + d * (24 + 46 * h), f, d, (wide * 0.92, 9, 44), hue)
                    if h == many - 1 or (i % 9 in (6, 8)):
                        w.plate(c + s * g * wide * 0.43 + d * (24 + 46 * h), s, d, (56, 8, 44), hue)
                    w.part = "window"
                    w.plate(c + f * g * 42 + s * wide * 0.2 * g + d * (26 + 46 * h), f, d, (15, 6, 22), A if hue != A else C)
                    w.part = "house"
            w.part = "tile"
            for g in (-1, 1):
                w.plate(c + f * g * 20 + d * (46 * many + 18), W.unit(d + f * g * 0.72), s, (52, 9, wide * 0.94), W.BLUE if hue is not W.BLUE else (C, B)[i % 2])
            out = (m * 7) % 9 < 5
            chimney(w, c + s * wide * 0.20 + d * (46 * many + 43), d, f, 0.88, 44, B if hue != B else C, out)
            if out and m % 2:
                e = c - s * wide * 0.20 + d * (46 * many + 48)
                person(w, e, d, turned(d, s + f * 0.3), B, B, (2.5, 1.5) if m % 4 == 1 else (1.4, 0.5), 0.72)
                w.part = "tophat"
                w.plate(e + d * 82, d, f, (15, 22, 15), B)
    for q in range(6):                                            # there! There it is!
        r = (RINGS[q][0] + RINGS[q + 1][0]) / 2
        n = (6, 9, 11, 11, 9, 6)[q]
        for i in range(n):
            d = spot(math.tau * (i + 0.3 * q) / n, r)
            f = turned(d, UP * (1 if i % 2 else -1))
            person(w, d * (R + 5), d, f, (A, C, W.BLUE)[(i + q) % 3], (C, B, A)[i % 3], (2.6, 0.4) if i % 3 else (2.6, 2.6), 0.60)


def road(w):
    def paint(d, i, h):
        return ("street", W.BLUE if (i + h) % 5 else A, (i + 2 * h) % 2 == 0 and d @ UP < 0.8, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    biggest(w)
    streets(w)
    road(w)
    core(w)
    air.fill(w, "broom", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "man", "tophat", "brush", "pole", "soot", "pot", "chimney", "window", "tile", "opera", "house", "street", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 840, UP * 540, 104, UP),
    "top": look(UP * (R + 420) - F * 260 + S * 100, UP * (R + 340), 104, UP),
    "roofs": look(spot(0.4, 1.30) * (R + 290), spot(0.9, 0.55) * (R + 130), 104, spot(0.4, 1.0)),
    "street": look(spot(2.2, 0.67) * (R + 74), spot(3.0, 0.67) * (R + 90), 104, spot(2.2, 0.67)),
    "above": look(UP * 1080 + F * 60, UP * 480, 104, F),
    "far": look(-F * 840 - S * 520 + UP * 420, UP * 320, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Threeturnsandstop", "cytoplasm": ("Cinders", "layers"), "sky": "Whichnumber"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("PeacockSpider", "Space", 4), ("Paradisaea", "Mass", 4), ("Ailurus", "Time", 4), ("ViolinBeetle", "Charge", 4), ("Quetzal", "Charge", 4))]
HIVES = []
