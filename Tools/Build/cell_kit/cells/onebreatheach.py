"""Women who dive for shellfish with a float, a net and no air tank, and whistle when they come up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onebreatheach"
SEED = 4071
NAME = "One Breath Each"
DESCRIPTION = "The best of them is seventy-eight. She says the water is the only place that her knees do not hurt."
ORIGIN = {
    "maker": "an island where the fields were no good",
    "today": "twenty-four divers, and not one tank of air between them",
    "needs": "an octopus who has seen it all before",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.88, 0.04, -0.47])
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
R = 466.0                                                         # the bottom of the sea
TOP = 868.0                                                       # and the top of it


def dot(k, n, off=0.0):
    z = 1 - 2 * (k + 0.5) / n
    b = 2.399963 * k + off
    return UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)


SEAS = [W.unit(v) for v in (UP * 1.0 + S1 * 0.12, S1 * 0.95 + UP * 0.05 + S2 * 0.35, -S1 * 0.62 + S2 * 0.80 + UP * 0.1, -S1 * 0.55 - S2 * 0.85 + UP * 0.02, S1 * 0.2 - UP * 0.98 + S2 * 0.1)]


def rock(d):
    x, y, z = d @ S1, d @ UP, d @ S2
    return 46 * max(0.0, math.sin(5 * x + 1) * math.sin(4 * y + 2) + math.sin(6 * z - x) * 0.6) + 8 * math.sin(11 * x + 7 * z)


def rise(d):
    return R + rock(d)


def diver(w, p, v, n, hue, K=0.92):
    """Going the way of v, with a hook in one hand and a net in the other."""
    v = W.unit(v)
    n = W.unit(n - v * (n @ v))
    s = np.cross(n, v)
    w.part = "diver"
    w.plate(p, n, v, (28 * K, 16 * K, 44 * K), hue)
    w.plate(p - v * 28 * K, n, v, (25 * K, 15 * K, 14 * K), W.BLUE)
    w.plate(p + v * 34 * K, n, v, (17 * K, 17 * K, 19 * K), hue)
    w.plate(p + v * 35 * K + n * 10 * K, n, s, (9 * K, 6 * K, 15 * K), C)
    for m in (-1, 1):
        a = W.unit(v + s * m * 0.5)
        w.plate(p + v * 14 * K + s * m * 18 * K + a * 24 * K, n, a, (9 * K, 9 * K, 48 * K), hue)
        k = W.unit(-v + s * m * 0.16 + n * 0.3 * m)
        w.plate(p - v * 33 * K + s * m * 8 * K + k * 24 * K, s, k, (11 * K, 11 * K, 46 * K), hue)
        k2 = W.unit(-v + n * 0.5 * m)
        w.plate(p - v * 33 * K + s * m * 8 * K + k * 48 * K + k2 * 20 * K, W.unit(np.cross(s, k2)), k2, (19 * K, 5 * K, 40 * K), C)
    a = p + v * 66 * K + s * 32 * K
    w.plate(a, n, v, (4, 4, 34 * K), W.BLUE)


def line(w, p, q, bow, hue, n):
    s = W.unit(np.cross(q - p, p))
    f = lambda t: p + (q - p) * t + s * bow * math.sin(math.pi * t)
    for i in range(n):
        a, b = f(i / n), f((i + 1) / n)
        v = W.unit(b - a)
        w.part = "line"
        w.plate((a + b) / 2, W.unit(np.cross(v, s)), v, (4, 4, np.linalg.norm(b - a) * 0.92), hue)


def tub(w, d, f):
    """The float. It has a net under it, and that is how much there is so far."""
    c = d * (TOP + 6)
    f = turned(d, f)
    s = np.cross(d, f)
    w.part = "tub"
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(c + o * 22, W.unit(o + d * 0.3 * (-1) ** j), np.cross(d, o), (22, 14, 18), C)
    for j in range(6):
        g = math.tau * j / 6
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "net"
        w.plate(c - d * 32 + o * 17, o, W.unit(d + o * 0.25), (6, 4, 48), B)
    for j in range(5):
        w.part = "shell"
        w.plate(c - d * (38 + 5 * (j % 3)) + f * 9 * math.cos(2.4 * j) + s * 9 * math.sin(2.4 * j), W.unit(d + f * math.sin(j)), s, (13, 7, 16), W.BLUE if j % 2 else A)


def divers(w):
    k = 0
    for i, u in enumerate(SEAS):
        f = turned(u, S1 * 0.3 + S2 + UP * 0.2)
        s = np.cross(u, f)
        for j in range(5):
            g = math.tau * j / 5 + i
            d = W.unit(u + (f * math.cos(g) + s * math.sin(g)) * (0.19 + 0.05 * (j % 2)))
            o = turned(d, u * -1.0)
            tub(w, d, o)
            q = (0.10, 0.36, 0.60, 0.84, 0.02)[j]
            e = W.unit(d + o * 0.05 * j)
            z = TOP - 60 - (TOP - 60 - rise(e) - 78) * q
            p = e * z
            if j == 4:                                            # just come up. That is what the whistling is
                w.part = "person"
                x = W.unit(d - o * 0.055)
                person(w, x * (TOP - 62), x, o, W.BLUE, C, (2.0, 2.0), 0.95)
                continue
            up = j == 1
            diver(w, p, W.unit(e * (1 if up else -1) + o * 0.45 * math.sin(k)), o, (B, W.BLUE)[k % 2])
            line(w, p + e * 20, d * (TOP - 6), 26, C, 9)
            for b in range(6 if up else 3):
                x = p + e * (52 + 26 * b) + s * 11 * math.sin(2 * b) if not up else p - e * (90 + 24 * b) + s * 11 * math.sin(2 * b)
                w.part = "bubble"
                w.plate(x, e, turned(e, s), (13 - b, 13 - b, 13 - b), A)
            k += 1


def tops(w):
    """The top of the sea, from the wrong side."""
    for i, u in enumerate(SEAS):
        f = turned(u, S1 * 0.3 + S2 + UP * 0.2)
        s = np.cross(u, f)
        for r in range(1, 8):
            a = 0.047 * r
            n = max(6, round(math.tau * r * 0.84))
            for j in range(n):
                g = math.tau * (j + 0.5 * (r % 2)) / n
                o = f * math.cos(g) + s * math.sin(g)
                d = W.unit(u + o * math.tan(a))
                w.part = "wave"
                w.plate(d * (TOP + 9 * math.sin(2.1 * r + 3 * math.sin(g))), W.unit(d + o * 0.24 * math.cos(2.1 * r)), turned(d, np.cross(u, o)), (0.047 * TOP * 0.93, 7, math.tau * math.sin(a) * TOP / n * 0.93), W.BLUE if (j + r) % 4 == 0 else A)
        c = u * (TOP + 16)
        for x in range(4):                                        # and the boat that will take them home
            for m in (-1, 1):
                wd = (15, 25, 25, 14)[x]
                w.part = "boat"
                w.plate(c + f * (x - 1.5) * 42 + s * m * wd + u * 8, W.unit(s * m - u * 0.55), f, (44, 7, 40), C if x % 2 else B)
        w.plate(c - u * 14, u, f, (24, 7, 150), B)
        w.plate(c + u * 48 - f * 22, u, f, (36, 34, 44), W.BLUE)
        w.plate(c + u * 70 - f * 22, u, f, (46, 7, 56), C)
        w.part = "person"
        person(w, c + f * 38 + u * 6, u, f, B, C, (0.6, 2.5), 0.72)


def octopus(w):
    d = W.unit(SEAS[0] + S2 * 0.36 - S1 * 0.05)
    f = turned(d, SEAS[0])
    s = np.cross(d, f)
    c = d * (rise(d) + 26)
    w.part = "octopus"
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(c + d * 40 + o * 21, W.unit(o + d * 0.3), W.unit(d - o * 0.3), (18, 7, 40), C)
        w.plate(c + d * 70 + o * 12, W.unit(d + o * 0.7), W.unit(o - d * 0.7), (13, 7, 26), C)
        p = c + o * 20 + d * 8
        v = W.unit(o + d * 0.15)
        for i in range(6):
            q = p + v * 27
            w.plate((p + q) / 2, W.unit(np.cross(v, np.cross(d, v))), v, (15 - 2 * i, 12 - 1.6 * i, 26), C if i % 2 else B)
            p = q
            x = np.cross(d, v)
            v = W.unit(v + x * 0.42 * (1 if j % 2 else -1) + d * (0.32 if i > 2 else -0.05))
    for m in (-1, 1):
        w.plate(c + d * 36 + f * 30 + s * m * 12, f, d, (13, 8, 11), W.BLUE)


def bottom(w):
    def paint(d, i, h):
        z = rock(d)
        if z > 14:
            return ("rock", B if (i + h) % 4 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("sand", W.BLUE, (i * 5 + h) % 7 == 0, 0)
    ground(w, rise, 42, paint)
    for k in range(90):                                           # what they came for, if you can see it. They are holding on tight
        d = dot(k, 90, 0.3)
        if rock(d) < 16:
            continue
        f = turned(d, dot(k + 1, 90))
        w.part = "shell"
        w.plate(d * (rise(d) + 11), d, f, (26, 12, 34), A if k % 3 else C)
        w.plate(d * (rise(d) + 21) - f * 4, d, f, (15, 8, 19), W.BLUE)
    for k in range(44):                                           # weed
        d = dot(k, 44, 1.1)
        if rock(d) > 20 or any(np.linalg.norm(d - W.unit(SEAS[0] + S2 * 0.36)) < 0.25 for _ in (0,)):
            continue
        f = turned(d, S1 + S2 * 0.4)
        s = np.cross(d, f)
        n = 5 + k % 5
        for i in range(n):
            x = 13 * math.sin(0.9 * i + k)
            w.part = "weed"
            c = d * (rise(d) + 18 + 31 * i) + f * x
            w.plate(c, s, W.unit(d + f * 0.42 * math.cos(0.9 * i + k)), (9, 6, 32), C)
            w.plate(c + s * 14 * (-1) ** i, d, W.unit(s * (-1) ** i + d * 0.6), (14, 4, 27), C if i % 2 else A)


def fish(w):
    u = SEAS[1]
    for k in range(70):                                           # and these are not interested
        g = 0.09 * k
        r = 640 + 42 * math.sin(1.7 * k)
        d = W.unit(UP * math.sin(0.45 * math.sin(g * 0.5) + 0.05 * math.sin(2.3 * k)) + S1 * math.cos(g) + S2 * math.sin(g))
        f = W.unit(-S1 * math.sin(g) + S2 * math.cos(g))
        f = turned(d, f)
        w.part = "fish"
        w.plate(d * r, np.cross(d, f), f, (13, 6, 25), A if k % 3 else W.BLUE)
        w.plate(d * r - f * 18, np.cross(d, f), d, (8, 4, 15), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    octopus(w)
    divers(w)
    tops(w)
    fish(w)
    bottom(w)
    core(w)
    air.fill(w, "shell", "shoal", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "diver", "person", "line", "bubble", "shell", "octopus", "tub", "net", "boat", "fish", "wave", "weed", "rock", "sand", "core")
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
    "whole": look(UP * 900 + S1 * 560 + S2 * 520, UP * 420, 104, UP),
    "below": look(SEAS[0] * 575 + S2 * 60, SEAS[0] * 860 - S2 * 40, 104, S1),
    "octopus": look(SEAS[0] * 640 + S2 * 40 - S1 * 60, W.unit(SEAS[0] + S2 * 0.36) * 530, 104, SEAS[0]),
    "dive": look(SEAS[1] * 650 + UP * 150, SEAS[1] * 620 - UP * 60, 104, SEAS[1]),
    "bottom": look(W.unit(SEAS[2] + UP * 0.35) * 580, SEAS[2] * 590, 104, SEAS[2]),
    "far": look(-UP * 640 + S1 * 900, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Scallops", "membrane": "Submarinecut", "cytoplasm": ("Backflip", "layers"), "sky": "Shallows"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SandDollar", "Time", 4), ("Euprymna", "Charge", 4), ("FanWorm", "Mass", 4), ("Enhydra", "Space", 4), ("Megaptera", "Charge", 2))]
HIVES = []
