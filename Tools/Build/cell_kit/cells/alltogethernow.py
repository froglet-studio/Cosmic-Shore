"""A barn being put up in one day by a whole village, lifting a wooden frame with long poles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alltogethernow"
SEED = 4025
NAME = "There Was No Barn at Breakfast"
DESCRIPTION = "There was no barn at breakfast. By eleven it was lying about on the grass, in frames. Now there are forty of them with long poles, and somebody has just said the word."
ORIGIN = {
    "maker": "a field, and a great many sandwiches",
    "today": "forty people pushing the same way at once",
    "needs": "a roof on by six",
}
G0 = 456.0
H = W.frame([-0.26, 0.92, 0.29], [0.88, 0.12, 0.46])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z                                                     # the barn goes along S1
FLOOR = 520.0
WIDE, WALL, RIDGE = 158.0, 190.0, 318.0


def rise(d):
    c = d @ UP
    return (FLOOR - 8) / c if c > 0.86 else 470.0 + max(0.0, (c - 0.72) / 0.14) ** 2 * 125


def base(x, y):
    return UP * FLOOR + S1 * x + S2 * y


def beam(w, p, q, n, th, team=None):
    """Oak, and it was a tree on Monday."""
    v = W.unit(q - p)
    side = turned(v, S1 if abs(v @ S1) < 0.9 else UP)
    step = (q - p) / n
    for i in range(n):
        w.plate(p + step * (i + 0.5), side, v, (th, th, np.linalg.norm(step) * 0.95), C if team is None else team)


def frame_(w, o, side, up):
    """One whole slice of barn. This is what is on the end of the poles."""
    P = lambda y, z: o + side * y + up * z
    for m in (-1, 1):
        beam(w, P(m * WIDE, 4), P(m * WIDE, WALL - 9), 4, 17)
        beam(w, P(m * (WIDE - 4), WALL + 4), P(m * 88, RIDGE - 52), 3, 14)
        beam(w, P(m * 84, RIDGE - 48), P(m * 8, RIDGE), 2, 14)
        beam(w, P(m * 74, 4), P(m * 74, WALL - 12), 4, 15)
        beam(w, P(m * (WIDE - 12), WALL - 58), P(m * (WIDE - 54), WALL - 13), 1, 11, A)
        beam(w, P(m * 74, WALL + 11), P(m * 74, RIDGE - 58), 1, 13)
    beam(w, P(-WIDE + 10, WALL), P(WIDE - 10, WALL), 7, 15)
    beam(w, P(-WIDE + 10, 96), P(-84, 96), 1, 12)
    beam(w, P(84, 96), P(WIDE - 10, 96), 1, 12)
    beam(w, P(-66, RIDGE - 48), P(66, RIDGE - 48), 3, 12)


XS = (-216.0, -108.0, 0.0, 108.0)
LIFT = 0.80                                                       # how far up it has got


def barn(w):
    w.part = "frame"
    for x in XS:
        frame_(w, base(x, 0), S2, UP)
    for a, b in zip(XS, XS[1:]):                                  # and what goes between
        for m in (-1, 1):
            w.part = "between"
            beam(w, base(a + 11, m * WIDE) + UP * (WALL - 3), base(b - 11, m * WIDE) + UP * (WALL - 3), 2, 13, C)
            beam(w, base(a + 11, m * WIDE) + UP * 96, base(b - 11, m * WIDE) + UP * 96, 2, 11, C)
            beam(w, base(a + 11, m * 86) + UP * (RIDGE - 46), base(b - 11, m * 86) + UP * (RIDGE - 46), 2, 12, C)
            if a < -200 or m > 0:                                 # some of it has got boards on already
                w.part = "board"
                for j in range(4):
                    w.plate(base(a + 13.5 + 27 * j, m * (WIDE + 14)) + UP * 92, S2 * m, UP, (24, 5, 176), (B, W.BLUE)[j % 2])
                for j in range(3):
                    p, q = base(a, m * (WIDE + 14)) + UP * (WALL + 6), base(a, m * 88) + UP * (RIDGE - 34)
                    v = W.unit(q - p)
                    if a < -100:
                        w.plate(p + (q - p) * (j + 0.5) / 3 + S1 * 54, W.unit(np.cross(S1, v)), S1, (np.linalg.norm(q - p) / 3 * 0.94, 5, 104), A if j % 2 else W.BLUE)
        w.part = "between"
        beam(w, base(a + 11, 0) + UP * (RIDGE + 2), base(b - 11, 0) + UP * (RIDGE + 2), 2, 12, C)


def lifting(w):
    """One. Two. And."""
    o = base(228, 0)
    up = S1 * math.cos(LIFT) + UP * math.sin(LIFT)
    w.part = "frame"
    frame_(w, o, S2, up)
    under = -S1 * math.sin(LIFT) + UP * math.cos(LIFT)
    for k in range(13):                                           # everybody has got a pole
        y = -168 + 28 * k
        far = 226 + 40 * (k % 2)
        top = o + S2 * y * 0.95 + up * (WALL - 2 if k % 2 == 0 else 98)
        x = 228 + (232 if k % 2 == 0 else 150)
        d = W.unit(base(x, y * 1.05))
        foot = d * (rise(d) + 6)
        u = W.unit(d - S1 * 0.35)
        w.part = "pole"
        hand = foot + d * 62 - S1 * 16
        v = W.unit(top - under * 14 - hand)
        L = np.linalg.norm(top - under * 14 - hand)
        for j in range(3):
            w.plate(hand + v * (L * (j + 0.5) / 3), W.unit(np.cross(v, S2)), v, (6, 6, L / 3 * 0.95), A)
        w.part = "man"
        person(w, foot, u, turned(u, -S1), (B, W.BLUE, A)[k % 3], C, (2.2, 2.2), 0.92)
    for m in (-1, 1):                                             # and ropes, from the other side
        for j in range(2):
            p = o + S2 * m * (WIDE - 40 * j) + up * (WALL + 8 + 60 * j)
            q = base(XS[3], m * (WIDE - 40 * j)) + UP * (WALL + 14 + 60 * j)
            w.part = "rope"
            v = W.unit(q - p)
            L = np.linalg.norm(q - p)
            for i in range(4):
                w.plate(p + v * L * (i + 0.5) / 4, S2, v, (5, 5, L / 4 * 0.95), A)
            w.part = "man"
            person(w, q - UP * 2 - S1 * 2, UP, S1, (A, B)[j], C, (1.4, 1.4), 0.74)


def sitting(w):
    """There is always one who likes it up there."""
    for k, (x, y, z) in enumerate(((-108, 0, RIDGE + 10), (-54, 0, RIDGE + 10), (0, 78, RIDGE - 38), (-216, -80, RIDGE - 38), (54, -WIDE, WALL + 6), (-162, 40, WALL + 9), (0, -40, WALL + 9), (108, 30, WALL + 9), (-60, WIDE, WALL + 6))):
        c = base(x, y) + UP * z
        w.part = "man"
        w.plate(c + UP * 22, S1, UP, (22, 15, 32), (B, A, B)[k % 3])
        w.plate(c + UP * 47, S1, UP, (15, 15, 15), W.BLUE)
        w.plate(c + UP * 57, UP, S1, (29, 5, 29), C if k % 2 else A)
        w.plate(c + UP * 34 + S1 * 14, S2, W.unit(S1 + UP * (0.8 if k % 2 else -0.2)), (7, 7, 27), (B, A, B)[k % 3])


def field(w):
    def paint(d, i, h):
        c = d @ UP
        if c > 0.86:
            return ("floor", W.BLUE if h % 2 else B, False, 0)
        if c > 0.45:
            return ("grass", A if (i + h) % 4 == 0 else W.BLUE, (i * 3 + h) % 4 == 0, 0)
        a = math.atan2(d @ S2, d @ S1)
        k = int((a + math.pi) / math.tau * 7) % 7
        s = int((d @ (S1 if k % 2 else S2)) * 13 + 40) % 2
        return ("crop", ((A, W.BLUE), (B, W.BLUE), (C, W.BLUE))[k % 3][s], (i + h) % 3 == 0, 0)
    ground(w, rise, 38, paint)


def lunch(w):
    """It has been ready since ten."""
    for k in range(3):
        b = 2.2 + 0.42 * k
        for j in range(6):
            d = W.unit(UP * math.cos(0.92) + (S1 * math.cos(b + 0.0) + S2 * math.sin(b)) * math.sin(0.92) + (S2 * math.cos(b) - S1 * math.sin(b)) * 0 + UP * 0)
            t = 0.80 + 0.115 * j
            d = W.unit(UP * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
            f = turned(d, W.unit(UP * math.cos(t + 0.1) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t + 0.1)) - d)
            s = np.cross(d, f)
            c = d * (rise(d) + 6)
            w.part = "lunch"
            w.plate(c + d * 34, d, f, (46, 6, 51), W.BLUE)
            for m in (-1, 1):
                w.plate(c + d * 18 + s * m * 17, s, d, (6, 6, 26), C)
                w.plate(c + d * 17 + s * m * 39, d, f, (14, 5, 50), C)
            w.plate(c + d * 43, d, f, (22, 11, 22), (C, A, B)[(j + k) % 3])
            w.plate(c + d * 42 + f * 18 - s * 14, d, f, (11, 9, 11), A)
            if (j + k) % 2 == 0:
                w.part = "man"
                person(w, c + s * 60, d, -s, (A, B)[k % 2], C, (1.2, 0.9), 0.78)
    for k in range(9):                                            # everybody's horse
        b = 3.75 + 0.27 * k
        t = 1.12 + 0.16 * (k % 2)
        d = W.unit(UP * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
        f = turned(d, np.cross(UP, d) * (-1) ** (k // 2))
        s = np.cross(d, f)
        c = d * 476
        w.part = "horse"
        hue = (C, B, W.BLUE)[k % 3]
        w.plate(c + d * 54, d, f, (32, 32, 78), hue)
        w.plate(c + d * 82 + f * 44, s, W.unit(d + f * 0.6), (22, 16, 48), hue)
        w.plate(c + d * 102 + f * 68, d, W.unit(f - d * 0.5), (17, 17, 36), hue)
        w.plate(c + d * 42 - f * 44, f, d, (10, 7, 42), A)
        for x in (-28, 28):
            for m in (-1, 1):
                w.plate(c + d * 18 + f * x + s * m * 10, s, d, (10, 10, 36), hue)
        w.part = "buggy"
        q = c - f * 98
        w.plate(q + d * 40, d, f, (44, 18, 62), W.BLUE)
        w.plate(q + d * 92 - f * 6, d, f, (50, 6, 56), B if hue != B else C)
        w.plate(q + d * 72 - f * 32, f, s, (36, 5, 46), B if hue != B else C)
        for m in (-1, 1):
            for j in range(8):
                e = math.tau * j / 8
                o = f * math.cos(e) + d * math.sin(e)
                w.plate(q + d * 26 + s * m * 29 + o * 23, o, np.cross(s, o), (6, 6, 17), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sitting(w)
    lifting(w)
    barn(w)
    lunch(w)
    field(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "man", "pole", "rope", "frame", "between", "board", "lunch", "horse", "buggy", "floor", "grass", "crop", "core")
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
    "whole": look(S1 * 620 + UP * 960 + S2 * 560, UP * 420 + S1 * 60, 100, UP),
    "lift": look(base(560, 250) + UP * 90, base(250, 0) + UP * 130, 104, UP),
    "through": look(base(200, 20) + UP * 128, base(-240, 0) + UP * 150, 106, UP),
    "up": look(base(-160, -60) + UP * (WALL + 42), base(90, 20) + UP * (RIDGE - 40), 104, UP),
    "lunch": look(W.unit(UP * 0.35 + S1 * math.cos(2.05) + S2 * math.sin(2.05)) * 640, W.unit(UP * 0.8 + S1 * math.cos(2.8) + S2 * math.sin(2.8)) * 540, 104, UP),
    "far": look(-S1 * 800 + UP * 120 - S2 * 760, UP * 90, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Weathercocks", "cytoplasm": ("Joinery", "clumps"), "sky": "Storyontopofstory"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Space", 4), ("Helix", "Charge", 4), ("Macrotermes", "Mass", 4), ("Weevil", "Time", 4), ("Myrmecobius", "Mass", 4))]
HIVES = []
