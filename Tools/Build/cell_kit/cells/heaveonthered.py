"""A whole village pulling one enormous net up a beach, and nobody knows yet what is in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heaveonthered"
SEED = 4234
NAME = "Everybody Gets One Fish"
DESCRIPTION = "A whole village pulling one enormous net up a beach, and nobody knows yet what is in it. There are two ropes and sixty people to a rope, and they sing so as to pull at the same time. The net went out this morning in a boat, in a big half circle, and it is a mile long. It is very heavy. It is either a great many fish or the same old bicycle. Everybody who pulls gets one, also the dog."
ORIGIN = {
    "maker": "a village, a mile of net, and a song",
    "today": "sixty people to a rope",
    "needs": "everybody to pull on the same word",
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


RINGR = 330.0
CX = 92.0


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def wet(d):
    return d @ F - 0.03 - 0.035 * math.sin(7 * math.atan2(d @ S, d @ UP))


def rise(d):
    q = wet(d)
    if q > 0:
        return R - 5 + 8 * math.sin(17 * d @ F + math.sin(4 * d @ S))
    return R + 3 + min(1.0, -q / 0.4) * 30 + min(1.0, max(0.0, (-q - 0.4) / 0.3)) * 12 * math.sin(7 * d @ S + 5 * d @ UP)


def net(w):
    # a mile, if you lay it out straight
    n = 44
    for i in range(n + 1):
        a = math.pi * (i / n - 0.5)
        x, z = CX + 268 * math.cos(a) ** 0.8 if math.cos(a) > 1e-6 else CX, 196 * math.sin(a) * (1.0 + 0.15 * math.cos(a))
        b = math.pi * (min(n, i + 1) / n - 0.5) if i < n else a + 0.07
        e, g = CX + 268 * max(0.0, math.cos(b)) ** 0.8, 196 * math.sin(b) * (1.0 + 0.15 * math.cos(b))
        d, dd = G(x, z), G(e, g)
        f = turned(d, dd - d if np.linalg.norm(dd - d) > 1e-6 else S)
        o = np.cross(d, f)
        w.part = "float"
        w.plate(d * (R + 26), d, f, (30, 22, 25), C)
        w.part = "mesh"
        if i < n:
            long = np.linalg.norm(dd - d) * R
            m = W.unit(d + dd)
            for j in range(3):
                w.plate(m * (R + 46 + 26 * j) + o * 0, W.unit(np.cross(m, f)), f, (6, 5, long * 0.96), B)
            for j in range(2):
                for q in (-0.25, 0.25):
                    w.plate(m * (R + 59 + 26 * j) + f * long * q, W.unit(np.cross(m, f)), W.unit(m + f * (0.7 if q > 0 else -0.7) * (-1) ** j), (5, 5, 28), B)
    k = 0
    for i in range(100):                                          # and that is what was in it
        r = math.sqrt((i + 0.5) / 100)
        a = 2.399963 * i
        x, z = CX + 128 + 112 * r * math.cos(a), 150 * r * math.sin(a)
        d = G(x, z)
        k += 1
        y = (10, 34, 62, 22, 96)[i % 5] * (1.25 - r * 0.6)
        f = turned(d, F * math.cos(2.1 * i) + S * math.sin(2.1 * i))
        up = 0.7 * math.sin(1.7 * i)
        v = W.unit(f + d * up)
        u = W.unit(d - f * up)
        s = np.cross(u, v)
        c = d * (R + 18 + y)
        w.part = "fish"
        hue = A
        w.plate(c, s, v, (26, 12, 42), hue)
        w.plate(c + v * 28, s, v, (17, 11, 14), W.BLUE)
        w.plate(c - v * 30, s, W.unit(v), (27, 6, 16), hue)
    d = G(CX + 96, 20)                                            # the same old bicycle
    f, c = turned(d, S + F * 0.4), d * (R + 128)
    s = np.cross(d, f)
    w.part = "bicycle"
    for m in (-1, 1):
        hoop(w, c + f * 38 * m + d * 12 * m, s, d, 25, 8, 6, 7, (C,))
    for a, b in (((-38, -12), (-10, 24)), ((-10, 22), (30, 38)), ((0, -14), (28, 34)), ((38, 12), (27, 58)), ((16, 60), (38, 58))):
        stick(w, c + f * a[0] + d * a[1], c + f * b[0] + d * b[1], 8, 8, C)


def pulling(w):
    for m in (-1, 1):
        for i in range(16):
            x = CX - 34 - 44 * i
            z = m * (196 + 0.10 * (CX - x) + 9 * math.sin(0.02 * x))
            d, dd = G(x, z), G(x - 44, m * (196 + 0.10 * (CX - x + 44) + 9 * math.sin(0.02 * (x - 44))))
            f = turned(d, dd - d)
            s = np.cross(d, f)
            y = rise(d)
            w.part = "rope"
            stick(w, d * (y + 62), dd * (rise(dd) + 62), 11, 11, C, 1.0)
            if i < 2:
                continue
            side = 1 if i % 2 else -1
            c = d * (y + 4) + s * side * 21
            hue = B
            lean = 0.42
            v = W.unit(d + f * lean)
            k = 1.18
            w.part = "man"
            stick(w, c - f * 36, c + v * 42 * k - f * 4, 15, 15, W.BLUE)
            stick(w, c + f * 12, c + v * 42 * k, 15, 15, W.BLUE)
            w.plate(c + v * 60 * k, W.unit(f - d * lean), v, (31 * k, 18 * k, 36 * k), hue)
            w.plate(c + v * 88 * k, f, v, (17 * k, 17 * k, 17 * k), W.BLUE)
            w.plate(c + v * 99 * k, v, f, (36 * k, 6 * k, 36 * k), C)
            stick(w, c + v * 66 * k - s * side * 14, d * (y + 64) - f * 30, 11, 11, hue)
    for i, (x, z, arms) in enumerate(((-60, 0, (2.7, 2.7)), (-130, 66, (1.4, 1.4)), (-150, -74, (0.4, 2.6)), (-30, 92, (0.4, 0.4)))):
        d = G(x, z)
        person(w, d * (rise(d) + 5), d, turned(d, F), (C, A, B, W.BLUE)[i], (A, B, C, B)[i], arms, 1.1 if i == 0 else 0.62)
        if i == 1:
            w.part = "drum"
            hoop(w, d * (rise(d) + 34) + turned(d, F) * 34, d, F - d * (d @ F), 20, 7, 38, 7, (C, B))
            w.plate(d * (rise(d) + 55) + turned(d, F) * 34, d, turned(d, F), (32, 6, 32), W.BLUE)
    d = G(-72, -96)                                               # also the dog
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    w.part = "dog"
    for j in range(3):
        w.plate(c + f * (j - 1) * 21 + d * 32, d, f, (19, 19, 20), C)
    for x in (-20, 20):
        for q in (-1, 1):
            stick(w, c + f * x + s * q * 7, c + f * x + s * q * 7 + d * 25, 7, 7, C)
    w.plate(c + f * 40 + d * 48, d, f, (17, 18, 24), C)
    stick(w, c - f * 31 + d * 38, c - f * 42 + d * 66, 6, 6, C)


def village(w):
    n = 0
    for i in range(86):
        z = 0.42 - 1.36 * (i + 0.5) / 86
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = wet(d)
        if q > -0.12 or z > -0.02 and d @ F > -0.80 and abs(d @ S) < 0.75:
            continue
        n += 1
        f = turned(d, F + S * 0.3 * math.sin(i))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if n % 3 == 1:                                            # a house
            hue, trim = ((B, C), (A, C), (W.BLUE, B))[n // 3 % 3]
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 38 + d * 34, f, s, (60, 9, 84), hue)
                w.plate(c + s * m * 40 + d * 34, s, f, (60, 9, 66), hue)
                for h in range(2):
                    w.part = "thatch"
                    w.plate(c + f * m * (42 - 24 * h) + d * (76 + 27 * h), W.unit(d + f * m * 0.95), s, (39, 9, 106 - 16 * h), trim if h else W.BLUE)
                w.part = "house"
        else:
            w.part = "trunk"
            lean = f * 0.3
            for h in range(4):
                w.plate(c + d * (24 + 42 * h) + lean * 9 * h * h * 0.8, np.cross(d, f), W.unit(d + lean * 0.45 * h), (13, 13, 45), B)
            p = c + d * 184 + lean * 118
            w.part = "palm"
            for j in range(7):
                g = math.tau * j / 7 + i
                o = f * math.cos(g) + s * math.sin(g)
                for y in range(2):
                    v = W.unit(o + d * (0.2 - 0.85 * y))
                    w.plate(p + o * (22 + 34 * y) + d * (8 - 12 * y), np.cross(v, np.cross(d, o)), v, (21 - 5 * y, 7, 38), A)
    for i in range(13):                                           # boats, having the morning off
        a = -1.35 + 0.225 * i if i < 13 else 0
        d = W.unit(-UP * math.sin(1.2 + a) * 1.0 + S * math.cos(1.2 + a) - F * 0.16) if i > 1 else W.unit(F * 0.5 + S * (0.7 - 1.4 * i) + UP * 0.3)
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        hue, trim = ((C, A), (B, C), (A, B))[i % 3]
        w.part = "boat"
        for x in range(6):
            r = (7, 19, 25, 25, 19, 7)[x]
            for m in (-1, 1):
                w.plate(c + f * (x - 2.5) * 33 + s * m * r + d * (18 + 2.2 * (x - 2.5) ** 2), W.unit(s * m - d * 0.4 + f * 0.16 * (x - 2.5)), W.unit(f - s * m * 0.16 * (x - 2.5) + d * 0.10 * (x - 2.5)), (30, 8, 33), hue if x not in (1, 4) else trim)
        for x in (-28, 28):
            w.plate(c + f * x + d * 27, d, s, (13, 7, 40), W.BLUE)

    def paint(d, i, h):
        q = wet(d)
        if q > 0:
            k = math.sin(17 * d @ F + math.sin(4 * d @ S))
            return ("sea", B if k > 0.6 else W.BLUE, (i + 2 * h) % 4 == 0 and d @ F > 0.85, 0)
        if q > -0.42:
            return ("sand", W.BLUE, False, 0)
        return ("grass", (C, W.BLUE, W.BLUE)[(i // 2 + h) % 3], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 48, paint, F)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    net(w)
    pulling(w)
    village(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "bicycle", "rope", "man", "fish", "float", "mesh", "drum", "dog", "boat", "trunk", "palm", "thatch", "house", "sand", "grass", "sea", "core")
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
    "whole": look(F * 560 + S * 420 + UP * 900, UP * 500, 104, UP),
    "rope": look(G(-420, 120) * (R + 190), G(40, 150) * (R + 40), 104, G(-200, 130)),
    "net": look(G(470, 60) * (R + 190), G(60, 0) * (R + 40), 104, G(300, 0)),
    "above": look(UP * 960 + F * 40, UP * 480, 104, F),
    "village": look(-UP * 420 - F * 760, -UP * 260 - F * 380, 104, -F),
    "far": look(-F * 860 + S * 480 + UP * 420, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Knot", "membrane": "Balloonmorning", "cytoplasm": ("Bailing", "layers"), "sky": "Inorderoftail"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mola", "Space", 2), ("Gurnard", "Time", 4), ("AngelShark", "Charge", 4), ("Scallop", "Mass", 4), ("Remora", "Charge", 4))]
HIVES = []
