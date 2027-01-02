"""A hay barn being filled by a line of people throwing bales from one to the next, up and up to the roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "haychain"
SEED = 4050
NAME = "Do Not Stand Under Dennis"
DESCRIPTION = "It starts at the trailer and it goes up over eleven people to the very top, and it cannot stop, because there is always another one coming. Dennis drops one in nine."
ORIGIN = {
    "maker": "a field, on the one dry day",
    "today": "eleven people and a trailer",
    "needs": "Dennis to pay attention",
}
G0 = 456.0
H = W.frame([0.22, 0.90, 0.38], [0.90, -0.10, -0.42])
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
S1, S2 = X, Z
R = 470.0


def flat(x, z, h):
    """The yard is level: x along the barn, z out of its open side."""
    return UP * (R + 6 + h) + S1 * x + S2 * z


STEPS = []                                                        # where each of the eleven stands
for _k in range(11):
    _t = _k / 10
    STEPS.append((205 - 400 * _t + 26 * math.sin(2.6 * _k), 118 - 205 * _t, 30 + 300 * _t))


def bale(w, c, a, u, hue=C, K=1.0):
    a = W.unit(a)
    u = W.unit(u - a * (u @ a))
    w.part = "bale"
    w.plate(c, u, a, (27 * K, 25 * K, 50 * K), hue)


def chain(w):
    for k, (x, z, h) in enumerate(STEPS):
        c = flat(x, z, h)
        n = STEPS[min(k + 1, 10)]
        f = W.unit(flat(n[0], n[1], 0) - flat(x, z, 0) + S2 * 0.9) if k < 10 else W.unit(S1 + S2)
        dennis = k == 7
        w.part = "person"
        person(w, c, UP, f, C if dennis else (A, B)[k % 2], W.BLUE if dennis else C, (0.6, 0.6) if dennis else (2.6, 2.6), 1.0)
        w.part = "stack"                                          # each of them stands on what is done
        m = max(1, round(h / 34))
        for j in range(m):
            y = (j + 0.5) * h / m
            for q in (-1, 1):
                a = S1 if j % 2 else S2
                b = S2 if j % 2 else S1
                w.plate(flat(x, z, y) + b * q * 21, UP, a, (39, h / m * 0.92, 80), C if (j + k) % 3 else B)
        if k < 10:                                                # and one in the air
            if k == 6:
                continue
            p, q = c + UP * 104, flat(*n) + UP * 104
            t = 0.35 + 0.3 * ((k * 7) % 3) / 2
            bale(w, p + (q - p) * t + UP * 80 * t * (1 - t) * 2, q - p + UP * 40 * (1 - 2 * t), UP + S2 * 0.4 * math.sin(k))
    x, z, h = STEPS[7]
    for j in range(5):                                            # one in nine
        t = (j + 0.5) / 5
        bale(w, flat(x + 30 + 30 * t, z + 74 + 34 * t, (h + 40) * (1 - t * t) + 16), S1 * math.cos(2.1 * j) + UP * math.sin(2.1 * j), S2 + UP * 0.3 * j)
    for j in range(9):
        b = 2.399963 * j
        r = 17 * math.sqrt(j)
        bale(w, flat(x + 74 + r * math.cos(b), z + 128 + r * math.sin(b), 13 + (22 if j < 3 else 0)), S1 * math.cos(1.3 * j) + S2 * math.sin(1.3 * j), UP)


def barn(w):
    HX, Z0, Z1, H = 285, -190, 40, 330
    w.part = "frame"
    for i in range(6):
        x = -HX + 2 * HX * i / 5
        for z in (Z0, Z1):
            for j in range(5):
                w.plate(flat(x, z, H * (j + 0.5) / 5), S2, UP, (17, 17, H / 5 * 0.97), B)
        for m in (-1, 1):                                         # the rafters
            zc = (Z0 + Z1) / 2
            p, q = flat(x, zc + m * 128, H + 8), flat(x, zc, H + 128)
            for j in range(2):
                w.plate(p + (q - p) * (j + 0.5) / 2, S1, W.unit(q - p), (15, 15, np.linalg.norm(q - p) / 2 * 0.95), B)
    for i in range(5):
        x = -HX + 2 * HX * (i + 0.5) / 5
        for j in range(8):                                        # boards at the back, with the light through them
            w.part = "board"
            for e in (-1, 0, 1):
                w.plate(flat(x + e * 37, Z0 - 13, 22 + 41 * j), S2, S1, (35, 7, 33), B if (i + j) % 4 else W.BLUE)
        for m in (-1, 1):
            for j in range(3):
                t = (j + 0.5) / 3
                if m > 0 and (i, j) in ((3, 1),):                 # it has been meaning to be mended
                    continue
                zc = (Z0 + Z1) / 2
                p, q = flat(x, zc + m * 142, H + 16), flat(x, zc + m * 8, H + 142)
                w.part = "roof"
                w.plate(p + (q - p) * t, W.unit(np.cross(S1, q - p)) * m, S1, (np.linalg.norm(q - p) / 3 * 0.94, 8, 108), A if (i + j) % 5 else W.BLUE)
    for i in range(6):                                            # nearly full, at that end
        for j in range(7):
            for z in range(3):
                if j > 5.5 - 1.5 * abs(i - 1) * (1 if i > 1 else 0.3) or i > 4:
                    continue
                w.part = "full"
                w.plate(flat(-250 + 62 * i, Z0 + 26 + 40 * z, 22 + 37 * j), UP, S1, (37, 33, 58), C if (i + j + z) % 4 else W.BLUE)


def trailer(w):
    c = lambda x, z, h: flat(300 + x, 190 + z, h)
    w.part = "trailer"
    for x in (-60, 0, 60):
        w.plate(c(x, 0, 44), UP, S1, (104, 9, 56), A)
    for x in (-50, 50):
        for z in (-1, 1):
            for j in range(3):
                b = math.pi * j / 3
                w.plate(c(x, z * 60, 24), S1 * math.cos(b) + UP * math.sin(b), W.unit(UP * math.cos(b) - S1 * math.sin(b)), (10, 8, 44), W.BLUE)
    for j in range(4):
        for x in range(4):
            for z in (-1, 1):
                if j * 1.0 + (3 - x) * 0.9 > 3.6:
                    continue
                w.part = "bale"
                w.plate(c(-62 + 41 * x, z * 26, 66 + 30 * j), UP, S2, (38, 27, 48), C if (x + j) % 3 else B)
    w.part = "tractor"                                            # it is older than anybody here
    t = lambda x, z, h: c(200 + x, z, h)
    w.plate(t(34, 0, 58), UP, S1, (36, 38, 78), A)
    w.plate(t(-18, 0, 50), UP, S1, (44, 30, 36), A)
    w.plate(t(48, 0, 102), S1, UP, (9, 9, 48), B)
    for z in (-1, 1):
        for x, r in ((-24, 44), (58, 24)):
            for j in range(10):
                b = math.tau * j / 10
                o = S1 * math.cos(b) + UP * math.sin(b)
                w.plate(t(x, z * 40, r + 1) + o * (r - 7), o, W.unit(S1 * math.sin(b) - UP * math.cos(b)), (22, 11, math.tau * (r - 7) / 10 * 0.86), B if j % 2 else W.BLUE)
            w.plate(t(x, z * 40, r + 1), S2, UP, (r * 0.9, 9, r * 0.9), C)


def field(w):
    def paint(d, i, h):
        up = d @ UP
        if up > 0.72:
            return ("yard", W.BLUE, False, 0)
        x = d @ S1
        row = int((x + 1) * 9)
        return ("stubble", (A, B)[row % 2], (i * 5 + h) % 9 == 0, 0)
    ground(w, lambda d: R, 32, paint)
    y = UP * 0
    for i in range(11):                                           # the yard has a level floor
        for j in range(9):
            x, z = -380 + 82 * i, -290 + 82 * j
            if x * x + z * z > 440 * 440:
                continue
            w.part = "yard"
            w.plate(flat(x, z, -6), UP, S1, (78, 9, 78), W.BLUE if (i + j) % 2 else A)
            r = math.hypot(x, z)
            lo = math.sqrt(max(0, R * R - r * r))
            if r > 330:
                w.plate((flat(x, z, -14) + (UP * lo + S1 * x + S2 * z)) / 2, S1, UP, (30, 30, max(12, R - lo - 14)), B)
    for k in range(70):                                           # all of that has to come in too
        z = 0.50 - 1.36 * (k + 0.5) / 70
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        f = turned(d, S2)
        for j in range(1 + (k % 3 == 0) * 2):
            s = np.cross(d, f)
            w.part = "bale"
            w.plate(d * (R + 19 + (28 if j == 2 else 0)) + s * (0, 32, 16)[j], d, f, (29, 26, 56), C)
        if k % 9 == 4:
            w.part = "person"
            person(w, d * (R + 3) - np.cross(d, f) * 50, d, turned(d, S1), (A, B)[k % 2], C, (2.4, 0.8), 0.95)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    chain(w)
    trailer(w)
    barn(w)
    field(w)
    core(w)
    air.fill(w, "barrel", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "person", "bale", "tractor", "trailer", "frame", "full", "stack", "roof", "board", "yard", "stubble", "core")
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
    "whole": look(S2 * 880 + UP * 1010 + S1 * 260, UP * 560, 104, UP),
    "chain": look(flat(330, 330, 250), flat(-60, 10, 190), 104, UP),
    "dennis": look(flat(-30, 330, 60), flat(-60, 0, 230), 104, UP),
    "top": look(flat(-60, 150, 470), flat(150, 120, 60), 104, UP),
    "trailer": look(flat(520, 420, 170), flat(170, 60, 130), 104, UP),
    "far": look(S1 * 760 + UP * 560 - S2 * 640, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Harvesthome", "cytoplasm": ("Threshing", "streams"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zeus", "Charge", 4), ("Tarsier", "Time", 4), ("SeaAngel", "Space", 4), ("Actias", "Mass", 4), ("Harvestman", "Charge", 4))]
HIVES = []
