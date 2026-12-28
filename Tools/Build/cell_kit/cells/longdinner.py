"""One table laid for a whole village, down the middle of the road.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "longdinner"
SEED = 3977
NAME = "Pass the Salt Along, Would You"
DESCRIPTION = "A table a mile long with everybody at it, and the salt has a long way to come."
ORIGIN = {
    "maker": "every table in the village, end to end",
    "today": "a very long lunch",
    "needs": "the salt",
}
G0 = 456.0
H = W.frame([0.95, 0.27, 0.16], [-0.28, 0.95, 0.12])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

PLACES = 92


def street(t):
    """The high street goes all the way round and comes back in at the other end of itself, one lane over."""
    a = math.tau * 1.72 * t + 0.2
    z = 0.80 - 1.52 * t + 0.10 * math.sin(3 * a)
    m = math.sqrt(1 - z * z)
    return X * m * math.cos(a) + Y * m * math.sin(a) + Z * z


LINE = [street((i + 0.5) / 200) for i in range(200)]


def rise(d):
    return 470 + 5 * math.sin(4 * (d @ X) + 1) + 3 * math.sin(6 * (d @ Y))


def here(t):
    d, e = street(t), street(t + 0.004)
    f = turned(d, e - d)
    return d * (rise(d) + 3), d, f, np.cross(d, f)


def chair(w, c, u, f, K, hue):
    g = np.cross(u, f)
    w.plate(c + u * 32 * K, u, f, (34 * K, 6 * K, 34 * K), hue)
    w.plate(c - f * 19 * K + u * 60 * K, f, u, (34 * K, 6 * K, 50 * K), hue)
    for s in (-1, 1):
        w.plate(c + g * s * 14 * K + u * 14 * K, g, u, (28 * K, 5 * K, 27 * K), hue)


def table(w):
    n = 100
    for i in range(n):
        c, d, f, g = here((i + 0.5) / n)
        L = np.linalg.norm(here((i + 1) / n)[0] - here(i / n)[0])
        w.part = "cloth"
        for s in (-1, 1):
            w.plate(c + d * 62 + g * s * 24, d, f, (46, 7, L * 0.97), W.BLUE)
            w.plate(c + d * 48 + g * s * 52, W.unit(g * s + d * 0.25), f, (26, 5, L * 0.93), A if i % 2 else W.BLUE)
        if i % 3 == 1:
            w.part = "leg"
            for s in (-1, 1):
                w.plate(c + g * s * 32 + d * 28, f, d, (9, 9, 56), B)


def dinner(w):
    """Soup, and then the other thing, and then nobody will be able to stand up."""
    for k in range(PLACES):
        t = (k + 0.5) / PLACES
        c, d, f, g = here(t)
        s = 1 if k % 2 else -1
        w.part = "plate"
        w.plate(c + d * 69 + g * s * 28, d, f, (26, 5, 26), A if k % 3 else C)
        what = k % 9
        m = c + d * 68
        w.part = "food"
        if what == 0:                                             # a jelly
            for h in range(3):
                w.plate(m + d * (9 + 15 * h), d, W.unit(f + g * 0.5 * h), (34 - 7 * h, 14, 34 - 7 * h), B if h % 2 else C)
        elif what == 2:                                           # a pie with somebody's initials on it
            for i in range(8):
                o = f * math.cos(math.tau * i / 8) + g * math.sin(math.tau * i / 8)
                w.plate(m + o * 17 + d * 9, W.unit(d + o * 0.4), np.cross(d, o), (18, 13, 13), C)
        elif what == 4:                                           # candles
            for j in (-1, 0, 1):
                w.plate(m + f * 13 * j + d * (23 + 9 * (j == 0)), f, d, (7, 7, 40), W.BLUE)
                w.plate(m + f * 13 * j + d * (52 + 9 * (j == 0)), f, d, (6, 6, 13), C)
        elif what == 6:                                           # a fish, looking up
            for i in range(4):
                w.plate(m + f * (-24 + 16 * i) + d * 10, d, f, ((10, 20, 18, 9)[i], 12, 14), A)
            w.plate(m + f * 38 + d * 11, d, f, (24, 5, 11), A)
        elif what == 8:                                           # a jug
            for h in range(3):
                w.plate(m + d * (12 + 18 * h), f, d, ((25, 20, 14)[h], (25, 20, 14)[h], 17), B if h != 1 else W.BLUE)
            w.plate(m + f * 19 + d * 25, g, d, (9, 6, 28), B)


def village(w):
    for k in range(PLACES):
        t = (k + 0.5) / PLACES
        c, d, f, g = here(t)
        s = 1 if k % 2 else -1
        q = W.unit(c + g * s * 88)
        p = q * (rise(q) + 3)
        look = turned(q, -g * s)
        hue = (C, B, A, C, B)[k % 5]
        w.part = "chair"
        chair(w, p, q, look, 0.95, W.BLUE if k % 3 else B)
        if k in (23, 57):                                         # he has gone to see about the salt
            continue
        w.part = "people"
        arms = ((1.4, 1.4), (0.6, 2.1), (1.6, 0.9), (2.7, 1.4), (1.0, 1.0))[(k * 3) % 5]
        person(w, p + q * 7 + look * 2, q, look, hue, (A, C, B)[k % 3] if (A, C, B)[k % 3] != hue else W.BLUE, arms, 0.80)


def salt(w):
    """It is up at that end. It has been asked for down here since the soup."""
    c, d, f, g = here(0.012)
    m = c + d * 72
    w.part = "salt"
    for h in range(4):
        for i in range(8):
            o = f * math.cos(math.tau * i / 8) + g * math.sin(math.tau * i / 8)
            R = (27, 31, 28, 19)[h]
            w.plate(m + o * R + d * (16 + 30 * h), W.unit(o + d * (0, 0, 0.2, 0.8)[h]), d - o * (0, 0, 0.2, 0.8)[h] * (o @ o), (math.tau * R / 8 * 0.93, 7, 29), C if h == 2 else W.BLUE)
    w.plate(m + d * 131, d, f, (28, 8, 28), C)
    for k in range(15):                                           # and this is where it was asked for
        t = 0.98 - 0.058 * k
        c, d, f, g = here(t)
        w.part = "asking"
        p = c + d * (205 + 12 * math.sin(2 * k))
        for s in (-1, 1):
            w.plate(p + g * s * 12, d, W.unit(-f - g * s * 0.8), (10, 6, 36), A if k % 2 else W.BLUE)


def bunting(w):
    n = 15
    for k in range(n):
        c, d, f, g = here((k + 0.5) / n)
        tops = []
        for s in (-1, 1):
            q = W.unit(c + g * s * 158)
            p = q * rise(q)
            w.part = "post"
            bar(w, p, p + q * 235, 5, 11, B, C)
            tops.append(p + q * 228)
        for i in range(10):
            u = (i + 0.5) / 10
            p = tops[0] * (1 - u) + tops[1] * u - d * 60 * math.sin(math.pi * u) + d * 30
            v = W.unit(tops[1] - tops[0] - d * 60 * math.pi * math.cos(math.pi * u))
            w.part = "flag"
            w.plate(p - d * 13, f, W.unit(d - v * (d @ v)), (21, 4, 28), (C, A, B)[(i + k) % 3])


def homes(w):
    k = 0
    for i, d in enumerate(W.fibonacci(260)):
        near = min(np.linalg.norm(d - p) for p in LINE)
        if near < 0.42:
            continue
        k += 1
        c = d * (rise(d) + 3)
        if k % 3 == 0:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[k // 3 % 3])
        elif k % 3 == 1:
            to = min(LINE, key=lambda p: np.linalg.norm(d - p))
            cottage(w, c, d, turned(d, to - d), 1.2, W.BLUE, (B, C)[k // 3 % 2])
        else:
            round_tree(w, c, d, 1.0, A)


def floor(w):
    def paint(d, i, h):
        q = min(np.linalg.norm(d - p) for p in LINE)
        if q < 0.33:
            return ("street", B if q < 0.25 else C, False, 0)
        return ("grass", A if (i + h) % 3 else W.BLUE, False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    salt(w)
    dinner(w)
    village(w)
    table(w)
    bunting(w)
    homes(w)
    floor(w)
    core(w)
    air.fill(w, "chair", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "people", "salt", "food", "plate", "asking", "chair", "flag", "post", "cloth", "leg", "house", "roof", "trunk", "leaf", "street", "grass", "core")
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
    "whole": look(X * 860 + Z * 560 - Y * 420, Y * 0, 106, Z),
    "down": look(here(0.30)[0] + here(0.30)[1] * 190, here(0.40)[0] + here(0.40)[1] * 60, 106, here(0.33)[1]),
    "salt": look(here(0.06)[0] + here(0.06)[1] * 200, here(0.012)[0] + here(0.012)[1] * 110, 100, here(0.03)[1]),
    "over": look(here(0.55)[0] + here(0.55)[1] * 330 + here(0.55)[3] * 200, here(0.55)[0], 104, here(0.55)[2]),
    "flags": look(here(0.70)[0] + here(0.70)[1] * 290, here(0.78)[0] + here(0.78)[1] * 160, 108, here(0.73)[1]),
    "far": look(-Z * 860 - X * 480 + Y * 200, Y * 0, 108, X),
}
PARTS = {"nucleus": "Village", "membrane": "Notsomuchmustard", "cytoplasm": ("Teatime", "even"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Time", 4), ("Greyhound", "Charge", 4), ("Dryocopus", "Mass", 4), ("Musca", "Space", 4), ("Dachshund", "Time", 4))]
HIVES = []
