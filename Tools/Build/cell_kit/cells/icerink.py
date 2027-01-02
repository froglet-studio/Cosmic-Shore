"""An ice rink with a machine going round it in long ovals, laying a wet shining stripe over all the scratches.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icerink"
SEED = 4068
NAME = "Everybody Off the Ice Please"
DESCRIPTION = "It goes round nineteen times and then it is perfect. It is going to be perfect for about a minute."
ORIGIN = {
    "maker": "a cold night, and a hosepipe",
    "today": "one machine, going very slowly, and everybody waiting for it",
    "needs": "somebody who has not noticed the bell",
}
G0 = 456.0
H = W.frame([0.19, 0.93, 0.31], [0.87, 0.05, -0.49])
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


UP = Y                                                            # the ice is on the top of the world
S1, S2 = X, Z
R = 486.0
LONG, WIDE = 0.98, 0.66                                           # half the length of it, and half the width


def lay(x, y, r=1.0):
    """x along the ice and y across it."""
    a = math.hypot(x, y)
    if a < 1e-9:
        return UP * r
    return (UP * math.cos(a) + (S1 * x + S2 * y) / a * math.sin(a)) * r


def flat(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    h = math.hypot(d @ S1, d @ S2)
    return (0.0, 0.0) if h < 1e-9 else (a * (d @ S1) / h, a * (d @ S2) / h)


def inside(x, y):
    """How far in from the boards, in the shape of a rink: straight sides and round ends."""
    q = max(0.0, abs(x) - (LONG - WIDE))
    return WIDE - math.hypot(q, y)


def track(m, q):
    """A lap that keeps m in from the boards, and q round it from 0 to 1."""
    r, s = WIDE - m, LONG - WIDE
    L = 4 * s + math.tau * r
    z = (q % 1.0) * L
    if z < 2 * s:
        return (-s + z, -r)
    z -= 2 * s
    if z < math.pi * r:
        g = z / r - math.pi / 2
        return (s + r * math.cos(g), r * math.sin(g))
    z -= math.pi * r
    if z < 2 * s:
        return (s - z, r)
    g = (z - 2 * s) / r + math.pi / 2
    return (-s + r * math.cos(g), r * math.sin(g))


LANES = [0.075 + 0.125 * k for k in range(5)]
DONE = 2.62                                                       # laps so far


def go(m, q):
    x, y = track(m, q)
    d = lay(x, y)
    x, y = track(m, q + 0.004)
    f = turned(d, lay(x, y) - d)
    return d, f, np.cross(d, f)


def ice(w):
    for k, m in enumerate(LANES):                                 # it is only ice, so it is laid as strips
        L = (4 * (LONG - WIDE) + math.tau * (WIDE - m)) * R
        n = max(7, round(L / 58))
        for j in range(n):
            q = (j + 0.5) / n
            d, f, s = go(m, q)
            wet = k + q < DONE
            w.part = "wet" if wet else "ice"
            w.plate(d * (R + 8 + 2 * (not wet)), d, f, (0.125 * R * 0.93, 8, L / n * 0.96), A if wet else W.BLUE)
            if not wet:                                           # everybody's name, and a good many of their knees
                for i in range(2):
                    g = 2.4 * j + 1.9 * i + k
                    w.part = "scratch"
                    w.plate(d * (R + 17) + f * 14 * math.cos(3 * g) + s * 13 * math.sin(2 * g), d, W.unit(f * math.cos(g) + s * math.sin(g)), (4, 4, 40), B if i else C)


def machine(w):
    k = int(DONE)
    d, f, s = go(LANES[k], DONE - k)
    c = d * (R + 14)
    w.part = "machine"
    for m in (-1, 1):
        for j in (-1, 1):
            for i in range(3):
                g = math.pi * i / 3
                w.plate(c + s * m * 29 + f * j * 30 + d * 15, W.unit(f * math.cos(g) + d * math.sin(g)), W.unit(d * math.cos(g) - f * math.sin(g)), (9, 9, 30), B)
        w.plate(c + s * m * 31 + d * 48 + f * 6, s, f, (38, 7, 108), C)
    w.plate(c + d * 70 + f * 26, d, f, (62, 7, 68), C)
    w.plate(c + d * 45 + f * 62, f, s, (44, 7, 62), C)
    w.plate(c + d * 66 - f * 30, f, s, (12, 14, 50), W.BLUE)
    w.plate(c + d * 14 - f * 64, d, s, (26, 20, 74), B)
    w.plate(c + d * 34 - f * 58, f, s, (22, 6, 70), A)
    w.part = "person"
    person(w, c - f * 28 + d * 40, d, f, A, B, (1.3, 1.3), 0.8)


def boards(w):
    n = 54
    L = (4 * (LONG - WIDE) + math.tau * WIDE) * R
    for j in range(n):
        d, f, s = go(-0.012, (j + 0.5) / n)
        w.part = "board"
        w.plate(d * (R + 28), s, f, (42, 9, L / n * 0.96), (C, W.BLUE)[(j // 2) % 2])
        w.part = "rail"
        w.plate(d * (R + 54), d, f, (13, 8, L / n * 0.96), C)
    for j in range(46):                                           # all leaning on it, and all blowing on their hands
        q = (j + 0.3 * math.sin(2.1 * j)) / 46
        d, f, s = go(-0.085, q)
        i = lay(*track(0.3, q)) - d
        w.part = "person"
        person(w, d * (R + 5 + 4 * (j % 2)), d, turned(d, i), (B, C, A)[j % 3], (C, A, B)[(j * 3) % 3 if j % 4 else 1], ((1.4, 1.4), (1.2, 1.7), (2.7, 1.2), (1.5, 1.3))[j % 4], 0.86)


def still(w):
    """Off the ice, please. Yes, you."""
    d = lay(-0.17, 0.10)
    f = turned(d, S1 + S2 * 0.7)
    w.part = "person"
    c = d * (R + 14)
    person(w, c, d, f, C, B, (2.0, 1.2), 0.95)
    d = lay(0.20, 0.05)                                           # and nor has this one, but for another reason
    f = turned(d, S1 - S2 * 0.4)
    s = np.cross(d, f)
    c = d * (R + 26)
    w.plate(c, d, f, (30, 18, 42), B)
    w.plate(c + f * 34 + d * 3, d, f, (17, 17, 17), W.BLUE)
    w.plate(c + f * 46 + d * 3, f, s, (17, 7, 21), C)
    for m in (-1, 1):
        w.plate(c + f * 14 + s * m * 34 + d * 2, d, W.unit(s * m + f * 0.5), (11, 11, 38), B)
        w.plate(c - f * 44 + s * m * 15 + d * 12, s, W.unit(-f + d * 0.7 + s * m * 0.4), (13, 13, 44), A)
        w.plate(c - f * 68 + s * m * 24 + d * 32, s, W.unit(d - f * 0.2), (7, 5, 34), W.BLUE)


def lamps(w):
    P = []
    for j in range(12):
        d, f, s = go(-0.20, (j + 0.5) / 12)
        t = d * (R + 172)
        P.append(t)
        w.part = "lamp"
        w.plate(d * (R + 84), f, d, (9, 9, 164), B)
        w.plate(t + d * 6, d, f, (30, 26, 30), C)
    for j in range(12):
        p, q = P[j], P[(j + 1) % 12]
        for i in range(9):
            t = (i + 0.7) / 9.4
            x = p + (q - p) * t
            x = x - W.unit(x) * 150 * t * (1 - t)
            w.part = "bulb"
            w.plate(x, W.unit(x), W.unit(q - p), (12, 13, 12), (C, A, B)[(i + j) % 3])


def huts(w):
    for k in range(4):                                            # boots in, chocolate out
        d, f, s = go(-0.34, 0.125 + 0.25 * k + 0.03)
        f = turned(d, UP * 1.0 - d * 0.1)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "hut"
        for h in range(3):
            w.plate(c - f * 34 + d * (18 + 33 * h), f, s, (31, 7, 142), W.BLUE if h % 2 else B)
            for m in (-1, 1):
                w.plate(c + s * m * 72 + d * (18 + 33 * h), s, f, (31, 7, 62), B)
        w.plate(c + f * 33 + d * 20, f, s, (34, 7, 136), C)
        w.plate(c + f * 36 + d * 41, d, s, (24, 6, 142), A)
        w.part = "awning"
        for j in range(7):
            w.plate(c + f * 26 + s * (j - 3) * 23 + d * 111, W.unit(d + f * 0.45), W.unit(f - d * 0.45), (21, 6, 104), C if j % 2 else W.BLUE)
        w.part = "boot"
        if k % 2 == 0:
            for h in range(2):
                for j in range(5):
                    b = c - f * 24 + s * (j - 2) * 25 + d * (52 + 27 * h)
                    w.plate(b, s, d, (12, 10, 19), (A, C)[(j + h) % 2])
                    w.plate(b - d * 11 + f * 5, d, f, (11, 6, 20), W.BLUE)
        else:
            for j in range(5):
                b = c + f * 36 + s * (j - 2) * 25 + d * 54
                w.plate(b, f, d, (15, 14, 19), (C, A)[j % 2])
                for i in range(2):
                    w.plate(b + d * (22 + 14 * i) + s * 5 * math.sin(2 * i + j), f, W.unit(d + s * math.cos(2 * i + j)), (6, 5, 14), W.BLUE)
        w.part = "person"
        person(w, c - f * 4 + d * 4, d, f, A, C, (1.6, 1.4), 0.86)


def park(w):
    def rise(d):
        x, y = flat(d)
        return R if inside(x, y) > -0.45 else R + 14 * math.sin(3 * x) + 10 * math.sin(4 * y)

    def paint(d, i, h):
        x, y = flat(d)
        q = inside(x, y)
        if q > 0.0:
            return None
        if q > -0.42:
            return ("mat", B if (i + h) % 2 else W.BLUE, False, 0)
        return ("snow", W.BLUE if (i + 2 * h) % 5 else C, (i * 3 + h) % 5 == 0, 0)
    ground(w, rise, 40, paint)
    for k in range(46):                                           # with snow on
        z = 1 - 2 * (k + 0.5) / 46
        b = 2.399963 * k
        d = W.unit(UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z))
        if inside(*flat(d)) > -0.58:
            continue
        f = turned(d, UP + S1 * 0.1)
        s = np.cross(d, f)
        c = d * rise(d)
        H = 1 + 0.3 * math.sin(1.7 * k)
        for h in range(3):
            r = (46 - 13 * h) * H
            for j in range(6):
                g = math.tau * (j + 0.5 * h) / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + o * r * 0.55 + d * (34 + 38 * h) * H, W.unit(o + d * 0.75), W.unit(d * 0.9 - o), (r * 0.62, 6, r * 1.05), B if h < 2 else W.BLUE)
        w.plate(c + d * 146 * H, f, d, (9, 9, 24 * H), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    still(w)
    machine(w)
    boards(w)
    lamps(w)
    huts(w)
    ice(w)
    park(w)
    core(w)
    air.fill(w, "sledge", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "person", "boot", "scratch", "machine", "rail", "board", "bulb", "lamp", "awning", "hut", "wet", "ice", "tree", "mat", "snow", "core")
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
    "whole": look(UP * 1060 + S2 * 260, UP * 300, 104, S1),
    "machine": look(lay(0.02, 0.55, 640), lay(0.42, -0.1, 500), 104, lay(0.2, 0.3)),
    "behind": look(go(LANES[2], 0.50)[0] * 575, go(LANES[2], 0.64)[0] * 520, 104, go(LANES[2], 0.55)[0]),
    "boards": look(lay(-0.30, 0.30, 545), lay(-0.10, -0.62, 545), 104, lay(-0.2, -0.1)),
    "boots": look(go(0.10, 0.10)[0] * 575, go(-0.34, 0.155)[0] * 545, 104, go(0.0, 0.13)[0]),
    "far": look(S1 * 1080 + UP * 420, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Chairs", "membrane": "Bunting", "cytoplasm": ("Rink", "even"), "sky": "Fjord"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MuskOx", "Space", 2), ("Saiga", "Mass", 4), ("Mammuthus", "Charge", 2), ("Megaloceros", "Time", 2), ("Siskin", "Time", 4))]
HIVES = []
