"""A stadium with everything going on at once, and one person going very high over a bar.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "polevault"
SEED = 4018
NAME = "Everybody Is Looking the Wrong Way"
DESCRIPTION = "It is all on at once. Everybody is watching the running. She has just gone over the bar, higher than anybody has ever been, and nobody saw it but a pigeon."
ORIGIN = {
    "maker": "a field, a tape measure, and a whole afternoon",
    "today": "everybody being very good at something at the same time",
    "needs": "somebody to have been looking",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.36], [-0.88, 0.30, 0.36])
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
S1, S2 = X, Z


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def rise(d):
    c = d @ UP
    return 470.0 / c if c > 0.93 else 468.0


def ground_(w):
    def paint(d, i, h):
        lat = math.asin(max(-1.0, min(1.0, d @ UP)))
        if 0.10 < lat < 0.47:
            return None                                           # the track is laid by itself
        if lat > 0:
            return ("grass", A if (h // 2) % 2 else W.BLUE, (i * 2 + h) % 7 == 0, 0)
        return ("under", W.BLUE if (h + i) % 3 else B, (i + 2 * h) % 5 == 0, 0)
    ground(w, rise, 36, paint)
    for k in range(6):
        lat = 0.13 + 0.062 * k
        n = 2 * round(math.tau * 474 * math.cos(lat) / 72 / 2)
        for i in range(n):
            d = spot(math.tau * (i + 0.5 * (k % 2)) / n, lat)
            w.part = "track"
            w.plate(d * 474, d, W.unit(np.cross(UP, d)), (26.5, 9, math.tau * 474 * math.cos(lat) / n * 0.96), C if k % 2 else W.BLUE)


def runner(w, c, u, f, K, hue, short, k):
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    z = (-1) ** k
    up = W.unit(u + f * 0.25)
    w.plate(P(0, 0, 60), W.unit(f - u * 0.25), up, (28 * K, 16 * K, 34 * K), hue)
    w.plate(P(0, 8, 87), f, up, (17 * K, 17 * K, 18 * K), W.BLUE)
    w.plate(P(0, 0, 38), f, u, (27 * K, 17 * K, 13 * K), short)
    w.plate(P(7 * z, 17, 25), s, W.unit(f * 0.9 - u * 0.55), (10 * K, 10 * K, 34 * K), W.BLUE)
    w.plate(P(-7 * z, -13, 19), s, W.unit(-f * 0.6 - u), (10 * K, 10 * K, 38 * K), W.BLUE)
    for m in (-1, 1):
        w.plate(P(19 * m, 10 * m * z, 60), s, W.unit(f * (0.8 * m * z) - u * 0.6), (8 * K, 8 * K, 28 * K), hue)


RACE = 0.55


def running(w):
    for k in range(6):
        a = RACE - 0.10 * ((k * 5) % 6) - 0.02 * k
        d = spot(a, 0.13 + 0.062 * k)
        w.part = "runner"
        runner(w, d * 480, d, W.unit(np.cross(d, UP)) * -1 if False else turned(d, spot(a + 0.1, 0.13 + 0.062 * k) - d), 0.95, (C, B, A, B, C, A)[k], (B, C, W.BLUE)[k % 3], k)
    for k in range(6):                                            # hurdles, for later
        for j in range(4):
            a = RACE + 1.1 + 0.42 * j
            d = spot(a, 0.13 + 0.062 * k)
            f = turned(d, spot(a + 0.1, 0.13 + 0.062 * k) - d)
            s = np.cross(d, f)
            w.part = "hurdle"
            w.plate(d * 522, f, s, (9, 5, 25), B if k % 2 else W.BLUE)
            for z in (-1, 1):
                w.plate(d * 498 + s * z * 11, f, d, (4, 4, 38), W.BLUE)


BAR = UP * 818
DIR = W.unit(S1 * math.cos(2.2) + S2 * math.sin(2.2))
WIDE = np.cross(UP, DIR)


def vault(w):
    """Six metres and thirty-one. There has never been one like it. Hello?"""
    for z in (-1, 1):
        w.part = "stand"
        for j in range(7):
            w.plate(UP * (498 + 50 * j) + WIDE * z * 112, DIR, UP, (13, 13, 47), W.BLUE if j % 2 else B)
    w.part = "bar"
    for j in range(5):
        w.plate(BAR + WIDE * (j - 2) * 44, UP, WIDE, (9, 9, 43), C if j % 2 else W.BLUE)
    c = BAR + UP * 46 + DIR * 10                                  # she is over, folded round it, face down
    P = lambda x, y, z: c + WIDE * x + DIR * y + UP * z
    w.part = "vaulter"
    w.plate(P(0, 0, 0), UP, DIR, (46, 25, 40), C)
    w.plate(P(0, -30, -16), W.unit(UP + DIR * -0.9), W.unit(DIR + UP * 0.9), (42, 24, 40), C)
    w.plate(P(0, -51, -48), DIR, UP, (28, 28, 30), W.BLUE)
    w.plate(P(0, -68, -58), W.unit(DIR - UP * 0.3), W.unit(UP + DIR * 0.3), (22, 11, 52), B)
    for z in (-1, 1):
        w.plate(P(z * 12, 44, -8), WIDE, W.unit(DIR - UP * 0.35), (16, 16, 50), W.BLUE)
        w.plate(P(z * 12, 80, -43), WIDE, W.unit(DIR * 0.4 - UP), (14, 14, 50), W.BLUE)
        w.plate(P(z * 30, -40, 12), WIDE, W.unit(UP * 0.8 - DIR + WIDE * z * 0.6), (12, 12, 54), C)
    w.part = "pole"                                               # it is done with, and falling over
    n = 13
    pts = [UP * (486 + 340 * i / n) - DIR * (92 + 74 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        v = W.unit(q - p)
        w.plate((p + q) / 2, WIDE, v, (10, 10, np.linalg.norm(q - p) * 0.95), A)
    w.part = "mat"
    for x in (-1, 0, 1):
        for y in range(2):
            w.plate(UP * 500 + WIDE * x * 68 + DIR * (42 + 74 * y), UP, WIDE, (70, 46, 64), B if (x + y) % 2 else C)
    c = BAR + WIDE * 138 + UP * 24                                # saw it
    w.part = "pigeon"
    w.plate(c + UP * 9, W.unit(UP - WIDE * 0.3), W.unit(WIDE + UP * 0.3), (16, 15, 30), W.BLUE)
    w.plate(c + UP * 25 - WIDE * 13, UP, WIDE, (11, 13, 12), A)


def javelins(w):
    """All one javelin, really, at different times."""
    for k in range(3):
        a0 = 3.9 + 0.75 * k
        for i in range(15):
            t = i / 14
            d = spot(a0 + 1.35 * t, 0.66 + 0.25 * math.sin(math.pi * t))
            d1 = spot(a0 + 1.35 * (t + 0.01), 0.66 + 0.25 * math.sin(math.pi * (t + 0.01)))
            r, r1 = 560 + 330 * math.sin(math.pi * t) * (1 - 0.12 * k) - 70 * t, 560 + 330 * math.sin(math.pi * (t + 0.01)) * (1 - 0.12 * k) - 70 * (t + 0.01)
            v = W.unit(d1 * r1 - d * r)
            w.part = "javelin"
            w.plate(d * r, W.unit(np.cross(v, UP)), v, (6, 6, 62), (A, C, B)[k])
        d = spot(a0 - 0.06, 0.62)
        w.part = "thrower"
        person(w, d * 474, d, turned(d, spot(a0 + 0.4, 0.66) - d), (A, C, B)[k], W.BLUE, (0.6, 2.4), 0.95)


def hammer(w):
    """Stand well back. No, further."""
    d = spot(0.9, 0.98)
    x, y = W.tangent_pair(d)
    c = d * 476
    w.part = "thrower"
    person(w, c, d, x, B, C, (1.6, 1.6), 1.2)
    for i in range(20):
        b = math.tau * i / 20
        o = x * math.cos(b) + y * math.sin(b)
        w.part = "hammer"
        R = 126
        w.plate(c + d * (84 + 24 * math.cos(b)) + o * R, d, np.cross(d, o), (15, 15, 31), A if i % 5 else C)
    bar(w, c + d * 82 + x * 44, c + d * 107 + x * 116, 2, 5, W.BLUE)


def stands(w):
    """Every single one of them is looking at the running."""
    look_at = spot(RACE - 0.2, 0.28) * 520
    for t in range(7):
        lat = 0.02 - 0.035 * t
        r = 512 + 58 * t
        n = 2 * round(math.tau * r * math.cos(lat) / 76 / 2)
        for i in range(n):
            a = math.tau * (i + 0.5 * (t % 2)) / n
            d = spot(a, lat)
            v = W.unit(np.cross(UP, d))
            gate = abs(math.sin(4 * a)) < 0.10
            w.part = "step"
            w.plate(d * r, W.unit(UP + d * 0.02), v, (52, 9, math.tau * r / n * 0.95), W.BLUE if gate else (B, W.BLUE, C, W.BLUE, A, W.BLUE, B)[t])
            if not gate and (i * 7 + t * 3) % 5 < 2:
                p = d * r + UP * 6
                f = look_at - p
                f = W.unit(f - UP * (f @ UP))
                s = np.cross(UP, f)
                w.part = "fan"
                hue = (C, A, B)[(i + t) % 3]
                w.plate(p + UP * 20, f, UP, (24, 14, 34), hue)
                w.plate(p + UP * 47, f, UP, (15, 15, 16), W.BLUE)
                if (i + t) % 2:
                    for z in (-1, 1):
                        w.plate(p + UP * 46 + s * z * 16, f, W.unit(UP + s * z * 0.4), (6, 6, 32), hue)
    for k in range(8):
        d = spot(math.tau * k / 8, 0.0)
        v = W.unit(np.cross(UP, d))
        c = d * 940 - UP * 120
        w.part = "light"
        for j in range(6):
            w.plate(c + UP * (30 + 62 * j), d, UP, (16, 16, 59), W.BLUE if j % 2 else B)
        for x in range(3):
            for y in range(2):
                w.plate(c + UP * (402 + 36 * y) + v * (x - 1) * 40 - d * 12, W.unit(d + UP * 0.4), v, (31, 8, 35), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    vault(w)
    javelins(w)
    hammer(w)
    running(w)
    stands(w)
    ground_(w)
    core(w)
    air.fill(w, "ladder", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="crown")
    land.first(w, "pigeon", "vaulter", "pole", "bar", "stand", "mat", "javelin", "hammer", "thrower", "runner", "hurdle", "fan", "light", "step", "track", "grass", "under", "core")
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
    "whole": look(S1 * 700 + UP * 780 + S2 * 420, UP * 120, 108, UP),
    "over": look(BAR + DIR * 250 + WIDE * 130 + UP * 60, BAR + UP * 6, 92, UP),
    "race": look(spot(RACE + 0.42, 0.30) * 600, spot(RACE - 0.3, 0.26) * 500, 104, spot(RACE, 0.3)),
    "stands": look(spot(RACE + 2.6, 0.32) * 640 + UP * 60, spot(RACE + 3.4, 0.0) * 760, 106, UP),
    "throw": look(spot(4.0, 1.2) * 790, spot(4.7, 0.6) * 740, 104, UP),
    "far": look(-S1 * 860 - UP * 380 - S2 * 520, UP * 40, 108, UP),
}
PARTS = {"nucleus": "Balloons", "membrane": "Bothends", "cytoplasm": ("Fairground", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LeafInsect", "Charge", 4), ("Shieldbug", "Space", 4), ("MoleCricket", "Mass", 4), ("OrchidMantis", "Time", 4), ("Spirobranchus", "Time", 4))]
HIVES = []
