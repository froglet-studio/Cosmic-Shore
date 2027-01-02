"""A bottling factory, with bottles in single file going round and round on one long belt, being washed, filled, capped and looked at.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "upsidedownone"
SEED = 4028
NAME = "One of Them Is Upside Down"
DESCRIPTION = "They go along in single file, forty thousand an hour, jingling. Somebody sits on a stool and looks at every single one of them."
ORIGIN = {
    "maker": "a great many empty bottles, going one way",
    "today": "one belt, that does everything",
    "needs": "somebody on a stool, not blinking",
}
G0 = 456.0
H = W.frame([0.26, 0.92, -0.28], [0.80, 0.26, 0.54])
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
R = 470.0
BELT = 556.0
TURNS = 5.0
LAT = 1.10


def way(t):
    """From the top, round and round, to the bottom. t goes from nought to one."""
    lat = LAT - 2 * LAT * t
    a = math.tau * TURNS * t
    d = (S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)
    return d * BELT


def steps(gap):
    ts, t = [], 0.0
    while t < 1.0:
        ts.append(t)
        t += gap * 0.0005 / np.linalg.norm(way(t + 0.0005) - way(t))
    return ts


def frame_(t):
    d = way(t) / BELT
    f = turned(d, way(t + 0.0008) - way(t - 0.0008))
    return d, f, np.cross(d, f)


WASH, FILL, CAP, LOOK = 0.22, 0.42, 0.52, 0.66


def belt(w):
    for i, t in enumerate(steps(58)):
        d, f, s = frame_(t)
        w.part = "belt"
        w.plate(d * BELT, d, f, (34, 7, 54), W.BLUE)
        for m in (-1, 1):
            w.part = "rail"
            w.plate(d * (BELT + 21) + s * m * 23, s, f, (5, 4, 54), A)
        if i % 3 == 0:
            w.part = "leg"
            for m in (-1, 1):
                w.plate(d * (R + 37) + s * m * 12, s, d, (8, 8, 72), W.BLUE)


def bottle(w, c, u, f, t):
    """What it is made of goes on one thing at a time."""
    s = np.cross(u, f)
    full = t > FILL
    w.plate(c + u * 23, f, u, (24, 24, 38), (C if t > LOOK else B) if full else A)
    w.plate(c + u * 48, W.unit(f + s), u, (15, 15, 9), W.BLUE)
    w.plate(c + u * 62, f, u, (9, 9, 16), B if full else A)
    if t > CAP:
        w.plate(c + u * 73, u, f, (14, 5, 14), C)


def bottles(w):
    skip = 0
    for i, t in enumerate(steps(39)):
        d, f, s = frame_(t)
        if WASH - 0.012 < t < WASH + 0.030 or t < 0.008 or t > 0.992:
            continue
        w.part = "bottle"
        c = d * (BELT + 6)
        if abs(t - (LOOK - 0.0035)) < 0.0021 and not skip:        # stop. STOP. That one
            skip = 1
            w.part = "wrong"
            bottle(w, c + d * 80, -d, f, 0.6)
            continue
        bottle(w, c, d, f, t)


def machine(w, t, long, hue, tall):
    """Goes in dirty."""
    d, f, s = frame_(t)
    c = d * BELT
    for m in (-1, 1):
        for x in range(long):
            w.part = "machine"
            q, g, e = frame_(t + (x - (long - 1) / 2) * 52 * 0.0005 / np.linalg.norm(way(t + 0.0005) - way(t)))
            for h in range(2):
                w.plate(q * (BELT + 10 + 56 * h) + e * m * 45, e, g, (51, 9, 48), hue if (x + h) % 2 else W.BLUE)
            if m > 0:
                w.plate(q * (BELT + 98), q, g, (96, 9, 48), hue if x % 2 else W.BLUE)
                for j in range(2):
                    w.part = "steam" if hue == B else "machine"
                    w.plate(q * (BELT + 122 + 42 * j + 6 * x) + g * 9 * (-1) ** x, W.unit(q + g * 0.5 * (-1) ** (x + j)), e, (34 - 8 * j, 7, 36 - 7 * j), W.BLUE if hue == B else A)


def carousel(w, t, n, r, hue):
    """Every one gets the same. It would be a scandal otherwise."""
    d, f, s = frame_(t)
    c = d * BELT + s * (r + 40)
    u = W.unit(c)
    x, y = W.tangent_pair(u)
    drum(w, "middle", c - u * 60, c + u * 26, r * 0.42, r * 0.42, 10, W.BLUE, hue)
    drum(w, "middle", c + u * 30, c + u * 112, r * 0.42, r * 0.42, 10, hue, W.BLUE)
    for j in range(n):
        b = math.tau * j / n
        o = x * math.cos(b) + y * math.sin(b)
        w.part = "carousel"
        w.plate(c + o * r * 0.94 - u * 4, u, o, (math.tau * r / n * 0.80, 7, r * 0.5), W.BLUE)
        w.plate(c + o * r + u * 118, u, np.cross(u, o), (r * 0.42, 13, math.tau * r / n * 0.84), hue if j % 2 else W.BLUE)
        w.part = "tap"
        w.plate(c + o * r + u * 92, o, u, (9, 9, 34), C)
        w.part = "bottle"
        w.plate(c + o * r + u * 23, o, u, (24, 24, 38), A)
        k = (j / n) * 34
        w.plate(c + o * r + u * 60, o, u, (9, 9, 18), A)
    w.part = "tank"
    drum(w, "tank", c + u * 138, c + u * 196, r * 0.62, r * 0.62, 11, hue)
    drum(w, "tank", c + u * 200, c + u * 236, r * 0.62, r * 0.12, 11, W.BLUE)


def looking(w):
    for k, t in enumerate((LOOK, 0.735, 0.80)):
        d, f, s = frame_(t)
        c = d * BELT - s * 76
        w.part = "stool"
        drum(w, "stool", c - d * 78, c - d * 8, 6, 6, 6, W.BLUE)
        w.plate(c - d * 2, d, s, (36, 7, 36), C)
        w.part = "person"                                         # do not talk to them
        w.plate(c + d * 27, s, d, (31, 18, 42), (A, B, C)[k])
        w.plate(c + d * 58, s, d, (19, 19, 19), W.BLUE)
        w.plate(c + d * 72, d, s, (24, 7, 26), W.BLUE if k else C)
        for m in (-1, 1):
            w.plate(c + d * 6 + s * 17 + f * m * 9, d, s, (10, 10, 34), W.BLUE)
            w.plate(c + d * 34 + s * 14 + f * m * 18, f, W.unit(s + d * (0.9 if k == 0 and m > 0 else -0.1)), (8, 8, 34), (A, B, C)[k])
        w.part = "lamp"
        q = c + s * 122
        w.plate(q + d * 40, W.unit(s), d, (92, 6, 6), W.BLUE) if False else None
        w.plate(q + d * 40, s, f, (74, 7, 96), A)


def ends(w):
    u = UP                                                        # they arrive by the lorry load
    for j in range(46):
        r = 23.5 * math.sqrt(j + 0.5)
        b = 2.399963 * j
        o = S1 * math.cos(b) + S2 * math.sin(b)
        w.part = "bottle"
        bottle(w, u * 532 + o * r, u, W.unit(o), 0.0)
    for ring, m in ((36, 9), (88, 18), (140, 28)):
        for j in range(m):
            b = math.tau * j / m
            o = S1 * math.cos(b) + S2 * math.sin(b)
            w.part = "table"
            w.plate(u * 524 + o * ring, u, np.cross(u, o), (49, 8, math.tau * ring / m * 0.93), W.BLUE if ring != 88 else B)
    for j in range(20):
        b = math.tau * j / 20
        o = S1 * math.cos(b) + S2 * math.sin(b)
        w.part = "table"
        w.plate(u * 540 + o * 170, o, np.cross(u, o), (42, 7, 50), C)
    u = -UP                                                       # and leave in crates, for the weekend
    for k in range(27):
        x, y, h = (k % 3 - 1) * 118, (k // 3 % 3 - 1) * 96, k // 9
        if h == 2 and (x > 0 or y > 0):
            continue
        c = u * (482 + 74 * h) + S1 * x + S2 * y
        w.part = "crate"
        for m in (-1, 1):
            w.plate(c + u * 22 + S2 * m * 40, S2, S1, (40, 7, 104), C)
            w.plate(c + u * 22 + S1 * m * 48, S1, S2, (40, 7, 70), C)
        w.part = "bottle"
        for q in range(6):
            p = c + S1 * (q % 3 - 1) * 28 + S2 * (q // 3 - 0.5) * 32
            w.plate(p + u * 24, S1, u, (20, 20, 40), B)
            w.plate(p + u * 54, S1, u, (9, 9, 17), A)


def works(w):
    machine(w, WASH + 0.009, 6, B, 2)
    carousel(w, FILL, 16, 104, B)
    carousel(w, CAP, 12, 80, C)
    machine(w, 0.90, 4, C, 2)


def floor_(w):
    def paint(d, i, h):
        return ("floor", W.BLUE if (i + h) % 2 else (B if h % 4 else C), (i * 2 + h) % 4 == 0, 0)
    ground(w, lambda d: 464, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    looking(w)
    works(w)
    ends(w)
    bottles(w)
    belt(w)
    floor_(w)
    core(w)
    air.fill(w, "bottle", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "wrong", "person", "stool", "lamp", "tap", "steam", "carousel", "middle", "tank", "machine", "crate", "bottle", "rail", "belt", "leg", "table", "floor", "core")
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
    "whole": look(S1 * 800 + UP * 640 + S2 * 420, UP * 20, 104, UP),
    "file": look(way(0.462) * 1.20, way(0.489) * 1.06, 104, way(0.475) / BELT),
    "wrong": look(way(LOOK - 0.016) * 1.15 + frame_(LOOK)[2] * 74, way(LOOK - 0.0005) * 1.10 - frame_(LOOK)[2] * 30, 100, way(LOOK) / BELT),
    "fill": look(way(FILL - 0.034) * 1.27, way(FILL) * 1.12 + frame_(FILL)[2] * 90, 104, way(FILL) / BELT),
    "crates": look(-UP * 800 + S1 * 330 + S2 * 260, -UP * 540, 104, -UP),
    "far": look(-S1 * 820 - UP * 420 - S2 * 600, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Barrels", "membrane": "Chocolateworks", "cytoplasm": ("Assemblyline", "even"), "sky": "Millchimneys"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carnotaurus", "Time", 2), ("ViolinBeetle", "Charge", 4), ("Cacatua", "Space", 4), ("Lyrebird", "Mass", 4), ("Agapornis", "Mass", 4))]
HIVES = []
