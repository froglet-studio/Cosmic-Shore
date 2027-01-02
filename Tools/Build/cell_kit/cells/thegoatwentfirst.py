"""Baskets on a wire strung from hill to hill, carrying the post, the bread, the milk and one goat over the mountains.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thegoatwentfirst"
SEED = 4292
NAME = "The Goat Is Down for the Quarter Past"
DESCRIPTION = "There is no road. There is a wire from hill to hill over the valleys, on iron towers with wheels on top, and all day long the baskets go over with the bread, the bricks, the letters and somebody's new wardrobe. Yesterday it was a goat, who stood up the whole way and looked at everything. At each hut a man hooks one basket off and hooks the next one on without stopping the wire. Fly along the wire from tower to tower beside the goat, down into the valley under it, and through the hut at the end"
ORIGIN = {
    "maker": "an engineer who was asked for a road",
    "today": "one long wire, and iron legs to hold it up",
    "needs": "a goat with nerves of steel",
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


NOB = [spot(math.tau * i / 9, (0.30 if i == 0 else 1.02) if i % 2 == 0 else 1.32) for i in range(9)]
NOB[0] = spot(0.0, 0.62)
LOW = [spot(2.399963 * i + 0.5, math.acos(0.55 - 1.45 * (i + 0.5) / 11)) for i in range(11)]
WIRE = 196.0


def rise(d):
    h = 0.0
    for i, e in enumerate(NOB):
        h = max(h, (150 if i % 2 == 0 else 95) * math.exp(-((math.acos(max(-1.0, min(1.0, d @ e))) / 0.27) ** 2)))
    for i, e in enumerate(LOW):
        h = max(h, (55 + 11 * (i % 4)) * math.exp(-((math.acos(max(-1.0, min(1.0, d @ e))) / 0.24) ** 2)))
    return R + 3 + h


def head_(i):
    d = NOB[i % 9]
    return d * (rise(d) + WIRE)


def wire(i, q, side):
    # it sags, and more so under the milk
    a, b = NOB[i % 9], NOB[(i + 1) % 9]
    d = W.unit(a * (1 - q) + b * q)
    h = (rise(a) + WIRE) * (1 - q) + (rise(b) + WIRE) * q - 60 * 4 * q * (1 - q)
    s = W.unit(np.cross(d, b - a))
    return d * h + s * side * 30


def pylons(w):
    for i in range(9):
        d = NOB[i]
        f = turned(d, NOB[(i + 1) % 9] - NOB[(i - 1) % 9])
        s = np.cross(d, f)
        b, t = d * (rise(d) - 6), d * (rise(d) + WIRE - 8)
        w.part = "pylon"
        n = 5
        for g in (-1, 1):
            for q in (-1, 1):
                stick(w, b + f * 44 * g + s * 44 * q, t + f * 11 * g + s * 15 * q, 11, 11, C)
        for h in range(n):
            k = (h + 0.55) / n
            r = 44 * (1 - k) + 13 * k
            for g in (-1, 1):
                p = b + (t - b) * k
                w.plate(p + f * r * g, f, s, (8, 7, 1.8 * r), C)
                w.plate(p + s * r * g, s, f, (8, 7, 1.8 * r), C)
        w.plate(t + d * 12, d, s, (24, 12, 96), C)
        for q in (-1, 1):
            hoop(w, t + s * 30 * q + d * 28, s, d, 15, 8, 8, 7, (W.BLUE,))


def lines(w):
    for i in range(9):
        for side in (-1, 1):
            n = 14
            w.part = "wire"
            for j in range(n):
                p, q = wire(i, j / n, side), wire(i, (j + 1) / n, side)
                v = q - p
                w.plate((p + q) / 2, W.unit(p), W.unit(v), (7, 7, float(np.linalg.norm(v)) * 0.97), A)


def basket(w, p, d, f, k, hue):
    # hooked on, and off it goes
    s = np.cross(d, f)
    w.part = "hook"
    stick(w, p - d * 4 * k, p - d * 44 * k, 6 * k, 6 * k, C if hue != C else W.BLUE)
    for g in (-1, 1):
        stick(w, p - d * 44 * k, p - d * 84 * k + f * 33 * g * k, 5 * k, 5 * k, C if hue != C else W.BLUE)
    w.part = "basket"
    c = p - d * 100 * k
    for g in (-1, 1):
        w.plate(c + s * g * 25 * k, W.unit(s * g - d * 0.12), f, (34 * k, 7 * k, 72 * k), hue)
        w.plate(c + f * g * 38 * k, W.unit(f * g - d * 0.12), s, (34 * k, 7 * k, 44 * k), hue)
    w.plate(c - d * 17 * k, d, f, (42 * k, 7 * k, 66 * k), W.BLUE)
    return c - d * 12 * k


def goat(w, c, d, f, k):
    # she looked at everything
    s = np.cross(d, f)
    w.part = "eye"
    for g in (-1, 1):
        w.plate(c + (f * 52 + s * g * 9 + d * 88) * k, s, f, (5 * k, 4 * k, 6 * k), C)
        w.part = "horn"
        stick(w, c + (f * 40 + s * g * 6 + d * 98) * k, c + (f * 26 + s * g * 11 + d * 124) * k, 7 * k, 7 * k, C)
        w.part = "goat"
        w.plate(c + (f * 39 + s * g * 17 + d * 90) * k, d, s, (8 * k, 5 * k, 19 * k), W.BLUE)
        for q in (-1, 1):
            stick(w, c + (f * 23 * q + s * g * 10 + d * 34) * k, c + (f * 24 * q + s * g * 10) * k, 8 * k, 8 * k, W.BLUE)
        w.part = "eye"
    w.part = "goat"
    w.plate(c + d * 48 * k, d, f, (28 * k, 29 * k, 62 * k), W.BLUE)
    w.plate(c + (d * 72 + f * 33) * k, W.unit(f - d * 0.6), d, (17 * k, 18 * k, 34 * k), W.BLUE)
    w.plate(c + (d * 86 + f * 51) * k, W.unit(d + f * 0.4), f, (17 * k, 16 * k, 32 * k), W.BLUE)
    w.plate(c + (d * 70 + f * 62) * k, f, d, (7 * k, 6 * k, 17 * k), C)
    w.plate(c + (d * 62 - f * 34) * k, f, d, (9 * k, 6 * k, 17 * k), C)


def loads(w):
    n = 0
    for i in range(9):
        for side in (-1, 1):
            for j in range(4):
                q = (j + (0.5 if side > 0 else 0.25)) / 4.2 + 0.03
                if i == 0 and side == 1:
                    if j != 1:
                        continue
                    p = wire(0, 0.46, 1)
                    d = W.unit(p)
                    f = turned(d, NOB[1] - NOB[0])
                    c = basket(w, p, d, f, 1.9, C)
                    w.part = "load"
                    for g in (-1, 0, 1):                          # straw
                        w.plate(c + f * 36 * g + d * 26, d, s, (33, 26, 56), B)
                    goat(w, c + d * 40, d, f, 1.5)
                    continue
                p = wire(i, q, side)
                d = W.unit(p)
                f = turned(d, NOB[(i + 1) % 9] - NOB[i])
                s = np.cross(d, f)
                n += 1
                c = basket(w, p, d, f, 0.95, (B, C, B)[n % 3])
                w.part = "load"
                k = n % 5
                if k == 0:                                        # bread
                    for g in range(3):
                        w.plate(c + f * (20 * g - 20) + d * 28, W.unit(d + f * 0.2), s, (15, 17, 36), C)
                elif k == 1:                                      # milk
                    for g in (-1, 1):
                        hoop(w, c + f * 17 * g + d * 30, d, f, 12, 7, 40, 6, (W.BLUE,))
                elif k == 2:                                      # somebody's new wardrobe
                    w.plate(c + d * 52, f, d, (38, 26, 88), A)
                    w.plate(c + d * 52 + f * 15, f, d, (4, 5, 74), W.BLUE)
                elif k == 3:                                      # letters
                    for g in range(5):
                        w.plate(c + f * (13 * g - 26) + d * (26 + 5 * (g % 2)), W.unit(f + d * 0.4 * math.sin(g)), s, (22, 4, 30), W.BLUE)
                else:                                             # bricks
                    for g in range(6):
                        w.plate(c + f * (18 * (g % 3) - 18) + d * (17 + 15 * (g // 3)), d, s, (15, 12, 34), C)


def huts(w):
    for i in range(1, 9, 2):
        d0 = NOB[i]
        f = turned(d0, NOB[(i + 1) % 9] - NOB[(i - 1) % 9])
        d = W.unit(d0 + np.cross(d0, f) * 0.26)
        f = turned(d, NOB[(i + 1) % 9] - NOB[(i - 1) % 9])
        s = np.cross(d, f)
        c = d * (rise(d) - 4)
        w.part = "hut"
        for g in (-1, 1):
            w.plate(c + s * g * 46 + d * 40, s, f, (82, 9, 104), B)
            w.plate(c + f * g * 52 + s * 27 + d * 40, f, d, (30, 9, 82), B)
            w.plate(c + f * g * 52 - s * 27 + d * 40, f, d, (30, 9, 82), B)
        w.part = "roof"
        for g in (-1, 1):
            w.plate(c + s * g * 27 + d * 98, W.unit(d + s * g * 0.75), f, (66, 9, 126), C)
        person(w, c - s * 88 + d * 2, d, -s, A, C, (2.2, 1.6), 1.0)


def below(w):
    made = []
    k = 0
    for i in range(340):
        d = spot(2.399963 * i, math.acos(0.93 - 1.86 * (i + 0.5) / 340))
        if any(d @ e > 0.90 for e in NOB) or any(d @ e > 0.968 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if rise(d) > R + 34:
            w.part = "tree"
            stick(w, c, c + d * 26, 10, 10, C)
            for h in range(3):
                hoop(w, c + d * (36 + 27 * h), d, f, 27 - 8 * h, 7, 31, 7, (A,), 0.7)
        elif k % 3:
            hue = (W.BLUE, B)[k % 2]
            w.part = "house"
            for g in (-1, 1):
                w.plate(c + s * g * 26 + d * 22, s, f, (44, 8, 62), hue)
                w.plate(c + f * g * 29 + d * 22, f, s, (44, 8, 42), hue)
            w.part = "roof"
            for g in (-1, 1):
                w.plate(c + s * g * 17 + d * 56, W.unit(d + s * g * 0.8), f, (42, 8, 74), C)
        else:
            person(w, c, d, f, (C, B)[k % 2], W.BLUE, (2.5, 0.4), 0.95)


def hills(w):
    def paint(d, i, h):
        y = rise(d) - R
        return ("top" if y > 88 else "slope" if y > 20 else "valley", W.BLUE if y > 100 else C if y > 52 else B if y > 20 else A if (i + h) % 3 else W.BLUE, y < 40 and (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    loads(w)
    lines(w)
    pylons(w)
    huts(w)
    below(w)
    hills(w)
    core(w)
    air.fill(w, "letter", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "eye", "horn", "goat", "hat", "head", "arm", "man", "hook", "load", "basket", "wire", "pylon", "hut", "roof", "tree", "house", "top", "slope", "valley", "core")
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
    "whole": look(F * 700 + S * 560 + UP * 820, UP * 260, 104, UP),
    "goat": look(wire(0, 0.46, 1) - W.unit(wire(0, 0.46, 1)) * 60 + W.unit(np.cross(W.unit(wire(0, 0.46, 1)), NOB[1] - NOB[0])) * 250 + W.unit(NOB[1] - NOB[0]) * 90, wire(0, 0.46, 1) - W.unit(wire(0, 0.46, 1)) * 130, 104, wire(0, 0.46, 1)),
    "line": look(wire(1, 0.12, -1) * 1.05, wire(1, 0.75, 0) * 0.97, 104, wire(1, 0.4, 0)),
    "under": look(wire(3, 0.40, 0) * 0.90, wire(3, 0.97, 0) * 1.04, 104, wire(3, 0.5, 0)),
    "tower": look(head_(5) * 1.12 - W.unit(NOB[6] - NOB[4]) * 190, head_(5) * 0.97, 104, NOB[5]),
    "far": look(-F * 820 - S * 420 + UP * 660, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Baskets", "membrane": "Heiscomingdown", "cytoplasm": ("Mailroom", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Mass", 4), ("Dimetrodon", "Charge", 2), ("Llama", "Time", 2), ("Protoceratops", "Space", 2), ("Ankylosaur", "Space", 2))]
HIVES = []
