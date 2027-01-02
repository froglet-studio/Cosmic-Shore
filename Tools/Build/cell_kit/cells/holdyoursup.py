"""A whole crowd holding up squares of coloured card, so that together they make one enormous picture.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdyoursup"
SEED = 4112
NAME = "Somebody Has Got Theirs Upside Down"
DESCRIPTION = "Four thousand people in rows with a card each, making a giant smiling face, and nobody in it can see what it is."
ORIGIN = {
    "maker": "a great many people with nothing to do until two o'clock",
    "today": "a square of card each, and somebody with a list",
    "needs": "one more person to say when",
}
G0 = 456.0
H = W.frame([0.16, 0.96, 0.22], [0.94, -0.12, -0.32])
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
E, N = X, Z                                                       # the top of the picture is N
R = 464.0
ROWS = 16


def bowl(r, g, h=0.0):
    """The stand: a dish with a hole in the bottom, and everybody can see everybody else."""
    z = 512 + 0.00078 * r * r + 0.10 * r
    n = W.unit(UP - (E * math.cos(g) + N * math.sin(g)) * (0.10 + 0.00156 * r))
    return UP * z + (E * math.cos(g) + N * math.sin(g)) * r + n * h, n


def picture(x, y):
    """What they are supposed to be. x and y go from -1 to 1."""
    r = math.hypot(x, y)
    if r > 0.86:
        return A
    if r > 0.765:
        return W.BLUE
    if math.hypot((x - 0.29) / 0.105, (y - 0.24) / 0.19) < 1 or math.hypot((x + 0.29) / 0.105, (y - 0.24) / 0.19) < 1:
        return B
    if y < 0.02 and 0.42 < r < 0.60:
        return B
    if math.hypot(abs(x) - 0.52, y + 0.02) < 0.095 and y > -0.08:
        return W.BLUE
    return C


def crowd(w):
    k = 0
    for i in range(ROWS):
        r = 104 + 31.0 * i
        n = int(math.tau * r / 31.5)
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            if i > 4 and abs((g * 6 / math.tau) % 1.0 - 0.5) * r > 0.5 * r - 6.0 and False:
                continue
            c, u = bowl(r, g)
            f = turned(u, N)
            x, y = r * math.cos(g) / 584, r * math.sin(g) / 584
            wrong = i == 10 and j == int(n * 0.945)               # oh, no
            col = picture(x, y)
            lift = 47 + 3 * math.sin(2.1 * k) + (22 if wrong else 0)
            w.part = "wrong" if wrong else "card"
            v = u if not wrong else W.unit(u + f * 0.7)
            w.plate(c + u * lift, W.unit(v + f * 0.05 * math.sin(1.3 * k)), turned(v, f) if wrong else f, (28.5, 5, 28.5), W.BLUE if wrong else col)
            w.part = "head"
            w.plate(c + u * 31, u, f, (12, 12, 12), W.BLUE)
            w.part = "body"
            w.plate(c + u * 14, u, f, (17, 20, 13), (B, W.BLUE, A, W.BLUE, C)[(k * 7) % 5])
            k += 1


def stand(w):
    for i in range(ROWS + 1):
        r = 88 + 31.0 * i
        n = max(8, int(math.tau * r / 58))
        for j in range(n):
            g = math.tau * j / n
            c, u = bowl(r, g)
            f = turned(u, E * math.sin(g) - N * math.cos(g))
            if i % 2 == 0:
                w.part = "step"
                w.plate(c - u * 6, u, f, (10, 14, math.tau * r / n * 0.94), W.BLUE if i % 4 else B)
    for j in range(16):                                           # and this is what holds up four thousand people
        g = math.tau * j / 16
        P = [bowl(r, g, -26)[0] for r in (92, 190, 290, 390, 490, 584)]
        for k, (p, q) in enumerate(zip(P, P[1:])):
            v = q - p
            w.part = "rib"
            for e in (0, 1):
                w.plate(p + v * (0.25 + 0.5 * e), turned(W.unit(v), UP), W.unit(v), (22, 26, np.linalg.norm(v) * 0.475), B)
        for r, a in ((330, 0.62), (520, 0.86)):
            p = bowl(r, g, -38)[0]
            q = (UP * math.cos(a) + (E * math.cos(g) + N * math.sin(g)) * math.sin(a)) * (R + 2)
            v = q - p
            m = max(2, round(np.linalg.norm(v) / 58))
            for i in range(m):
                w.part = "leg"
                w.plate(p + v * (i + 0.5) / m, turned(W.unit(v), E * math.sin(g) - N * math.cos(g)), W.unit(v), (17, 17, np.linalg.norm(v) / m * 0.95), W.BLUE if i % 2 else B)
    for j in range(40):                                           # flags round the top
        g = math.tau * (j + 0.5) / 40
        c, u = bowl(606, g)
        o = E * math.cos(g) + N * math.sin(g)
        t = np.cross(UP, o)
        w.part = "flag"
        w.plate(c + UP * 26, o, UP, (5, 5, 62), W.BLUE)
        w.plate(c + UP * 46 + t * 17, W.unit(o + t * 0.3), t, (22, 4, 29), (C, A, B)[j % 3])


def middle(w):
    """The one with the list. She can see it, and she has seen it."""
    for h in range(2):
        w.part = "box"
        w.plate(UP * (482 + 26 * h), UP, E, (92 - 30 * h, 25, 92 - 30 * h), W.BLUE if h else B)
    w.part = "boss"
    g = math.tau * 0.945
    o = E * math.cos(g) + N * math.sin(g)
    person(w, UP * 522, UP, o, C, A, (1.5, 2.0), 0.90)
    for j in range(5):
        w.part = "boss"
        q = UP * 592 + o * (24 + 11 * j) + UP * 5 * j
        w.plate(q, W.unit(o + UP * 0.45), turned(o, UP), (9 + 7 * j, 11, 9 + 7 * j), W.BLUE if j % 2 else C)


def outside(w):
    spots = []
    for k in range(96):
        z = 1 - 1.92 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (E * math.cos(a) + N * math.sin(a)) * math.sqrt(max(0.0, 1 - z * z))
        if z > 0.52 or any(d @ q > math.cos(0.27) for q in spots):
            continue
        spots.append(d)
        f = turned(d, UP + E * 0.2)
        s = np.cross(d, f)
        c = d * (R + 1)
        col = (C, A, W.BLUE, B)[len(spots) % 4]
        if len(spots) % 3 == 0:                                   # everybody else's cards, in case
            for h in range(4):
                w.part = "pile"
                for e in (-1, 1):
                    w.plate(c + d * (10 + 13 * h) + s * e * 26, d, W.unit(f + s * 0.15 * math.sin(3 * h + e)), (44, 11, 44), (C, A, B, W.BLUE)[(h + (e > 0)) % 4])
            w.part = "helper"
            person(w, c - f * 52, d, f, A, C, (1.5, 1.5), 0.68)
            continue
        for i in range(3):                                        # the coaches they came in
            for e in (-1, 1):
                w.part = "coach"
                w.plate(c + f * (i - 1) * 48 + s * e * 29 + d * 23, s, f, (30, 7, 46), col)
                w.plate(c + f * (i - 1) * 48 + s * e * 29 + d * 51, s, f, (20, 6, 40), W.BLUE if col is not W.BLUE else B)
            w.plate(c + f * (i - 1) * 48 + d * 65, d, f, (64, 7, 46), col)
        for e in (-1, 1):
            w.plate(c + f * e * 74 + d * 32, f, s, (54, 6, 56), col if e < 0 else W.BLUE)
            for m in (-1, 1):
                w.plate(c + f * e * 44 + s * m * 34 + d * 9, s, f, (18, 8, 18), B if col is not B else C)

    def paint(d, i, h):
        z = d @ UP
        if z > 0.45:
            return ("yard", W.BLUE if (i + h) % 5 else B, z < 0.8 and (i + 2 * h) % 6 == 0, 0)
        return ("yard", A if int(9 * math.acos(z)) % 4 else W.BLUE, (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crowd(w)
    middle(w)
    stand(w)
    outside(w)
    core(w)
    air.fill(w, "page", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="drum")
    land.first(w, "wrong", "boss", "card", "head", "body", "flag", "box", "step", "rib", "leg", "pile", "helper", "coach", "yard", "core")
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
    "whole": look(UP * 1165 - N * 60, UP * 520, 104, N),
    "face": look(UP * 1000 - N * 420, UP * 560 + N * 30, 104, UP),
    "wrong": look(UP * 640 + E * 60 + N * 20, bowl(414, math.tau * 0.945, 60)[0], 104, UP),
    "under": look(UP * 520 + E * 330 + N * 60, UP * 560 + E * -80 + N * 420, 104, UP),
    "row": look(bowl(300, 2.0, 66)[0], bowl(300, 2.9, 62)[0], 104, bowl(300, 2.4)[1]),
    "far": look(E * 900 - N * 420 + UP * 420, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Hands", "cytoplasm": ("Fireworks", "clumps"), "sky": "Holdstill"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dynastes", "Charge", 4), ("StagBeetle", "Space", 4), ("Panorpa", "Mass", 4), ("Ichneumon", "Time", 4), ("Spirobranchus", "Time", 4))]
HIVES = []
