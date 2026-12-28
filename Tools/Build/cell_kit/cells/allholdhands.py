"""A hundred people falling out of the sky and holding hands in the shape of a flower.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "allholdhands"
SEED = 4069
NAME = "Somebody Let Go"
DESCRIPTION = "They have got sixty seconds to hold hands, and one of them has an itchy nose."
ORIGIN = {
    "maker": "four aeroplanes, flying very close together",
    "today": "a hundred people, sixty seconds, and a drawing on the back of an envelope",
    "needs": "one more, who is nearly there",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.30], [0.88, 0.03, 0.47])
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


UP = Y                                                            # they are over the top of the world
S1, S2 = X, Z
R = 474.0
HIGH = 838.0


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def sag(p):
    """The edge of it always flies a little higher than the middle."""
    return HIGH + 0.00030 * (p @ p)


def diver(w, c, u, f, hue, K=0.62, arms=0.75):
    """On their front, arms out, knees bent, and their face pulled all the way back by the wind."""
    s = np.cross(u, f)
    w.part = "diver"
    w.plate(c, u, f, (30 * K, 17 * K, 46 * K), hue)
    w.plate(c + u * 15 * K - f * 2 * K, u, f, (25 * K, 11 * K, 34 * K), W.BLUE)
    w.plate(c + f * 35 * K + u * 4 * K, u, f, (18 * K, 18 * K, 19 * K), C if hue != C else A)
    for m in (-1, 1):
        v = W.unit(s * m + f * arms)
        w.plate(c + f * 17 * K + s * m * 17 * K + v * 22 * K, u, v, (11 * K, 10 * K, 46 * K), hue)
        w.plate(c - f * 43 * K + s * m * 15 * K, u, W.unit(-f + s * m * 0.35), (13 * K, 12 * K, 42 * K), hue)
        w.plate(c - f * 72 * K + s * m * 26 * K + u * 13 * K, s, W.unit(-f * 0.5 + u + s * m * 0.1), (11 * K, 10 * K, 34 * K), W.BLUE)


def flower(w):
    k = 0
    for r, n, hue in ((50, 8, C), (122, 16, B)):
        for j in range(n):
            b = math.tau * (j + 0.5 * (n == 16)) / n
            p = around(b) * r
            diver(w, p + UP * sag(p), UP, -around(b), hue)
    for m in range(8):                                            # eight petals, ten to a petal
        g = math.tau * m / 8
        q = around(g) * 258
        for j in range(10):
            if m == 5 and j == 3:                                 # it said ten
                continue
            b = g + math.pi + math.tau * j / 10
            p = q + around(b) * 74
            diver(w, p + UP * sag(p), UP, -around(b), A if m % 2 else C)
            k += 1
    g = math.tau * 5 / 8
    p = around(g) * 258 + around(g + math.pi + math.tau * 0.3) * 190
    diver(w, p + UP * (sag(p) + 66), W.unit(UP + around(g) * 0.3), W.unit(np.cross(np.cross(UP, around(g) * 258 - p), UP)), B, 0.8, 1.6)
    p = around(2.0) * 60                                          # and somebody has to take the picture
    c = p + UP * (HIGH + 176)
    diver(w, c, W.unit(UP + around(2.0) * 0.2), around(2.0), B, 0.8, 0.2)
    w.part = "camera"
    w.plate(c + around(2.0) * 28 + UP * 24, UP, around(2.0), (22, 20, 24), C)
    w.plate(c + around(2.0) * 40 + UP * 8, around(2.0), UP, (13, 13, 18), W.BLUE)


def plane(w, c, f, hue, jump):
    s = np.cross(UP, f)
    w.part = "plane"
    for i in range(5):
        x = (i - 2) * 40
        r = (15, 23, 24, 21, 13)[i]
        for j in range(6):
            if j == 0 and i in (1,):
                continue
            g = math.tau * j / 6
            o = s * math.cos(g) + UP * math.sin(g)
            w.plate(c + f * x + o * r, o, f, (r * 1.02, 6, 38), hue if i % 2 else W.BLUE)
    w.plate(c + f * 104, UP, f, (17, 17, 24), C)
    for m in (-1, 1):
        for j in range(3):
            w.plate(c + f * 14 + s * m * (44 + 42 * j) + UP * (20 + 2 * j), UP, s, (44 - 6 * j, 7, 40), hue if j % 2 else W.BLUE)
        w.plate(c + f * 32 + s * m * 60 + UP * 10, UP, f, (17, 17, 46), C)
        w.plate(c + f * 60 + s * m * 60 + UP * 10, f, W.unit(UP + s * 0.8 * m), (7, 4, 58), A)
        w.plate(c - f * 98 + s * m * 26 + UP * 18, UP, s, (26, 6, 44), hue)
    w.plate(c - f * 100 + UP * 40, s, UP, (30, 6, 48), C)
    for j in range(jump):                                         # one after another, out of the back
        p = c - f * (62 + 46 * j) - UP * (30 + 34 * j + 9 * j * j)
        diver(w, p + s * 13 * math.sin(2 * j), W.unit(UP - f * 0.5), W.unit(f + UP * 0.5), (A, B, C)[j % 3], 0.62)


def planes(w):
    f = W.unit(S1 * 0.9 + S2 * 0.44)
    s = np.cross(UP, f)
    for x, y, z, hue, jump in ((190, 0, 1050, A, 0), (20, -250, 1040, B, 0), (20, 250, 1040, A, 0), (-250, 400, 960, B, 4)):
        plane(w, UP * z + f * x + s * y, f, hue, jump)


def canopy(w, d, h, f, hue):
    """Some of them went early."""
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + h)
    w.part = "canopy"
    for j in range(9):
        g = (j - 4) * 0.21
        o = d * math.cos(g) + s * math.sin(g)
        w.plate(c - d * 62 + o * 134, W.unit(o + f * 0.12), f, (26, 10, 72), hue if j % 2 == 0 else W.BLUE)
        if j % 2 == 0:
            for m in (-1, 1):
                p, q = c - d * 62 + o * 126 + f * m * 27, c - d * 62 + s * (7 if g > 0 else -7)
                w.part = "line"
                w.plate((p + q) / 2, np.cross(s, W.unit(p - q)), W.unit(p - q), (3, 3, np.linalg.norm(p - q) * 0.94), B)
                w.part = "canopy"
    w.part = "person"
    person(w, c - d * 142, d, f, C, A, (2.8, 2.8), 0.78)


def canopies(w):
    for a, b, h, hue in ((0.92, 0.4, 330, C), (1.10, 1.7, 270, A), (0.98, 3.0, 380, B), (1.24, 4.1, 300, C), (1.02, 5.3, 260, A), (1.62, 2.4, 320, C), (1.70, 5.0, 280, B)):
        canopy(w, at(a, b), h, around(b + 1.2), hue)


def field(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        x, y = d @ S1, d @ S2
        if d @ UP > 0 and abs(y - 0.40) < 0.075 and abs(x) < 0.72:
            return ("runway", W.BLUE, False, 0)
        if a < 0.26:                                              # they were meant to land here
            q = int(a / 0.066)
            return ("cross", (C, W.BLUE)[q % 2], False, 0)
        u, v = int((math.atan2(y, x) + math.pi) / 0.42), int(a / 0.27)
        return ("field", (A, B, W.BLUE, B, C)[(u * 3 + v * 7) % 5], (i * 3 + h) % 6 == 0 and a > 0.5, 0)
    ground(w, lambda d: R, 46, paint)
    for k in range(9):                                            # dashes down the middle, so that you can see which way it goes
        x = -0.62 + 0.155 * k
        d = W.unit(S1 * x + S2 * 0.40 + UP * math.sqrt(1 - x * x - 0.16))
        f = turned(d, S1)
        w.part = "dash"
        w.plate(d * (R + 9), d, f, (13, 6, 44), C)
    for k in range(4):                                            # and four sheds
        x = -0.42 + 0.28 * k
        d = W.unit(S1 * x + S2 * 0.62 + UP * math.sqrt(1 - x * x - 0.3844))
        f = turned(d, -S2)
        s = np.cross(d, f)
        for j in range(7):
            g = math.pi * (j + 0.5) / 7
            o = s * math.cos(g) + d * math.sin(g)
            w.part = "shed"
            w.plate(d * (R + 2) + o * 56, o, f, (24, 7, 92), (A, W.BLUE, B)[k % 3])
    for k in range(17):                                           # everybody's mother
        b = math.tau * k / 17
        d = at(0.34, b)
        w.part = "person"
        person(w, d * (R + 5), d, turned(d, UP), (A, B, C)[k % 3], (B, C, A)[k % 3], (2.7, 0.5) if k % 2 else (2.2, 2.4), 0.85)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flower(w)
    planes(w)
    canopies(w)
    field(w)
    core(w)
    air.fill(w, "balloon", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "diver", "person", "camera", "line", "canopy", "plane", "dash", "shed", "cross", "runway", "field", "core")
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
    "whole": look(at(0.95, 1.1, 1130), UP * 700, 104, UP),
    "under": look(UP * 610 + around(0.6) * 50, UP * 900 + around(0.6) * 20, 104, S1),
    "above": look(UP * 1130 + around(2.4) * 60, UP * 700, 104, S1),
    "late": look(UP * 930 + around(math.tau * 5 / 8 - 0.5) * 420, UP * 850 + around(math.tau * 5 / 8) * 230, 104, UP),
    "canopy": look(at(0.60, 0.2, 760), at(1.05, 0.5, 720), 104, at(0.8, 0.3)),
    "far": look(S2 * 1080 + UP * 480, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Inthepalm", "cytoplasm": ("Airdrop", "streams"), "sky": "Comingdown"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Charge", 4), ("Spirobranchus", "Mass", 4), ("Ichneumon", "Space", 4), ("Tipula", "Time", 4), ("Tapejara", "Mass", 2))]
HIVES = []
