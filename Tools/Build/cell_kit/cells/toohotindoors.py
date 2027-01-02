"""A street of tall brick houses on a hot night, with iron fire escapes zigzagging down every wall and everybody asleep on them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "toohotindoors"
SEED = 4023
NAME = "It Was Too Hot Indoors"
DESCRIPTION = "There is no air at all. So everybody has pulled the mattress out of the window and on to the fire escape, all the way up the street, and somebody has opened the hydrant."
ORIGIN = {
    "maker": "a street that kept the heat in",
    "today": "everybody's bed, on the outside of the house",
    "needs": "an ice cube",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.80, 0.0, -0.60])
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


UP = Y                                                            # the street goes round the middle
S1, S2 = X, Z
R = 474.0
N = 13                                                            # houses on each side
FL = 62.0


def spot(a, y=0.0, h=0.0):
    d = S1 * math.cos(a) + S2 * math.sin(a)
    return W.unit(d * R + UP * y) * (R + h)


def frame_(a, y=0.0):
    d = spot(a, y) / R
    f = turned(d, spot(a + 0.05, y) - spot(a, y))
    return d, f, turned(d, UP)


def place(i, z):
    a = math.tau * (i + (0.5 if z > 0 else 0.0)) / N
    d, f, s = frame_(a, z * 142)
    return a, spot(a, z * 142) - d * 6, d, f, s * z              # s is away from the street


def floors(i, z):
    return 4 + (i * 5 + (z > 0) * 2) % 3


def houses(w):
    for i in range(N):
        for z in (-1, 1):
            a, c, d, f, s = place(i, z)
            n = floors(i, z)
            hue = (C, B, W.BLUE)[(i + (z > 0)) % 3]
            for h in range(n):
                q = c + d * (FL * (h + 0.5))
                for x in range(4):
                    lit = (i * 3 + h * 5 + x * 7) % 4 == 0
                    window = x in (1, 2)
                    w.part = "window" if window and lit else "wall"
                    w.plate(q - s * 52 + f * (x - 1.5) * 48, s, d, (45, 9, FL * 0.93), A if window and lit else W.BLUE if window else hue)
                    w.part = "back"
                    if h % 2 == 0 and x % 2 == 0:
                        w.plate(q + d * FL / 2 + s * 52 + f * (x - 1) * 48, s, d, (92, 9, FL * 1.9), hue if x else W.BLUE)
                w.part = "back"
                for m in (-1, 1):
                    if h % 2 == 0:
                        w.plate(q + d * FL / 2 + f * m * 92, f, d, (94, 9, FL * 1.9), W.BLUE if m > 0 else hue)
            q = c + d * (FL * n + 6)
            w.part = "top"
            for x in (-1, 1):
                w.plate(q + f * x * 48, d, s, (92, 7, 104), W.BLUE)
            for x in (-1, 0, 1):
                w.plate(q - s * 60 + d * 7 + f * x * 66, W.unit(s - d * 0.3), f, (20, 8, 62), A if hue == C else C)
            if (i + (z > 0)) % 2:                                 # there is water in it, and one pigeon
                p = q + s * 6 + f * 30 * (-1) ** i
                for j in range(4):
                    b = math.tau * (j + 0.5) / 4
                    o = f * math.cos(b) + s * math.sin(b)
                    w.plate(p + o * 23 + d * 23, o, d, (6, 6, 38), W.BLUE)
                w.part = "tank"
                drum(w, "tank", p + d * 46, p + d * 100, 30, 29, 9, C)
                drum(w, "tank", p + d * 104, p + d * 124, 32, 6, 9, B)


def escapes(w):
    """You are not supposed to keep anything on it."""
    for i in range(N):
        for z in (-1, 1):
            a, c, d, f, s = place(i, z)
            n = floors(i, z)
            for h in range(1, n):
                q = c + d * (FL * h + 3) - s * 76
                w.part = "iron"
                w.plate(q, d, f, (36, 4, 142), W.BLUE)
                w.plate(q - s * 19 + d * 22, s, f, (4, 5, 142), A)
                for x in (-70, -35, 0, 35, 70):
                    w.plate(q - s * 19 + d * 11, s, d, (4, 4, 18), A) if False else w.plate(q - s * 19 + d * 11 + f * x, s, d, (4, 4, 17), A)
                x = (-1) ** h                                     # the steps, one way and then the other
                p0, p1 = q + f * x * 52 - s * 7 + d * 5, q - f * x * 14 - s * 7 + d * (FL - 6)
                v = W.unit(p1 - p0)
                w.part = "steps"
                if h < n - 1:
                    w.plate((p0 + p1) / 2, W.unit(np.cross(v, s)), v, (17, 5, np.linalg.norm(p1 - p0)), A)
                k = (i * 3 + h * 5 + (z > 0)) % 6
                if k == 5:                                        # a plant that nobody has watered
                    w.part = "pot"
                    drum(w, "pot", q - f * x * 46 + d * 3, q - f * x * 46 + d * 19, 8, 11, 6, C)
                    for j in range(5):
                        b = math.tau * j / 5
                        o = f * math.cos(b) + s * math.sin(b)
                        w.plate(q - f * x * 46 + d * 32 + o * 9, W.unit(o + d * 0.4), W.unit(d + o * 0.6), (9, 4, 26), A)
                    continue
                w.part = "sleeper"                                # and a mattress
                g = f * (-1) ** (k + h)
                p = q - f * x * 30 + s * 5
                w.plate(p + d * 7, d, f, (28, 8, 80), (C, B, W.BLUE)[k % 3])
                w.plate(p + d * 17 - g * 4, d, f, (20, 11, 32), (A, C, A, B, C)[k])
                w.plate(p + d * 17 + g * 22, d, f, (15, 14, 15), W.BLUE)
                w.plate(p + d * 15 - g * 31 + s * 4, d, f, (8, 8, 20), W.BLUE)
                if k % 2:
                    w.plate(p + d * 16 - s * 12 + g * 6, d, W.unit(f + s * 0.4), (7, 7, 27), W.BLUE)
            w.part = "ladder"                                     # it only comes down if you are on it
            q = c - s * 76 - f * (-1) ** 1 * 60
            for m in (-1, 1):
                w.plate(q + f * m * 7 + d * 34, s, d, (4, 4, 48), C)
            for j in range(4):
                w.plate(q + d * (17 + 12 * j), s, f, (4, 4, 9), C)


def road(w):
    n = 60
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        d, f, s = frame_(a)
        w.part = "road"
        for z in (-1, 1):
            w.plate(d * (R - 5) + s * z * 25, d, f, (47, 9, math.tau * R / n * 0.95), W.BLUE if (i + (z > 0)) % 3 else B)
        if i % 2:
            w.part = "line"
            w.plate(d * R, d, f, (6, 6, 26), C)
    d, f, s = frame_(1.12)                                        # she had a very big spanner, and nobody asked
    c = d * R + s * 38
    w.part = "hydrant"
    drum(w, "hydrant", c, c + d * 32, 11, 10, 7, C)
    drum(w, "hydrant", c + d * 34, c + d * 45, 12, 5, 7, A)
    w.part = "water"
    for k in range(5):
        for j in range(9):
            t0, t1 = j / 9, (j + 1) / 9
            y = lambda t: c + d * (24 + (150 + 20 * k) * t - (170 + 22 * k) * t * t) - s * (12 + 34 * t) + f * ((k - 2) * 14 * t + (190 + 16 * k) * t * (1 if k % 2 else 0.92))
            v = W.unit(y(t1) - y(t0))
            w.plate((y(t0) + y(t1)) / 2, W.unit(np.cross(v, s)), v, (9 + 7 * t0, 5, np.linalg.norm(y(t1) - y(t0)) * 0.94), A)
    for j in range(9):
        a = 1.12 + 0.055 * (j + 1)
        d, f, s = frame_(a, -30 + 60 * ((j * 5) % 9) / 8)
        w.part = "child"
        person(w, d * R, d, f * (-1) ** j, (C, B, A)[j % 3], W.BLUE, (2.5, 2.7), 0.66)
    for j in range(8):                                            # and a car that has not been able to get past since six
        a = 2.4 + 0.52 * j
        d, f, s = frame_(a)
        c = d * R + s * 27 * (-1) ** j
        w.part = "car"
        w.plate(c + d * 16, d, f, (36, 18, 88), (C, A, B)[j % 3])
        w.plate(c + d * 33 - f * 5, d, f, (32, 14, 46), W.BLUE)
        for x in (-28, 28):
            for m in (-1, 1):
                w.plate(c + d * 9 + f * x + s * m * 23, s, f, (15, 6, 17), B)


def washing(w):
    for i in range(N):
        a, c, d, f, s = place(i, -1)
        a2, c2, d2, f2, s2 = place(i, 1)
        h = FL * min(floors(i, -1), floors(i, 1)) - 22
        p, q = c + d * h - s * 58, c2 + d2 * h - s2 * 58
        n = 8
        pts = [p + (q - p) * t / n - W.unit(p + q) * 30 * math.sin(math.pi * t / n) for t in range(n + 1)]
        for j, (g, e) in enumerate(zip(pts, pts[1:])):
            v = W.unit(e - g)
            u = W.unit(g + e)
            m = W.unit(np.cross(u, v))
            w.part = "line"
            w.plate((g + e) / 2, m, v, (4, 4, np.linalg.norm(e - g) * 0.95), W.BLUE)
            if (j + i) % 4:
                w.part = "washing"
                w.plate((g + e) / 2 - W.unit(np.cross(v, m)) * 22 * (1 if np.cross(v, m) @ u > 0 else -1), m, v, (34, 4, np.linalg.norm(e - g) * 0.72), (A, C, B)[(i + j) % 3])


def roofs(w):
    def paint(d, i, h):
        y = abs(d @ UP)
        if y < 0.12:
            return None
        if y > 0.78:
            return ("river", A if (h + i // 4) % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        return ("block", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4], (i * 2 + h) % 4 == 0, 0)
    ground(w, lambda d: 464 + (0 if abs(d @ UP) > 0.78 else 8), 34, paint)
    for z in (-1, 1):
        for k in range(11):                                       # the river was no better
            b = 2.4 * k
            d = W.unit(UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * 0.16 * math.sqrt(k))
            w.part = "child"
            person(w, d * (464 - 34), d, turned(d, S1 * math.cos(3 * b) + S2 * math.sin(3 * b)), (C, B)[k % 2], W.BLUE, (2.2, 1.6), 0.8)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    escapes(w)
    washing(w)
    road(w)
    houses(w)
    roofs(w)
    core(w)
    air.fill(w, "chair", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="pillow")
    land.first(w, "child", "sleeper", "pot", "washing", "water", "hydrant", "ladder", "steps", "iron", "car", "line", "tank", "window", "top", "wall", "back", "road", "river", "block", "core")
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
    "whole": look(spot(0.9) * 1.55 + UP * 640, UP * 20, 104, UP),
    "street": look(spot(0.98, 0, 150), spot(1.55, 0, 60), 104, spot(1.2)),
    "asleep": look(spot(math.tau * 3 / N + 0.16, 44, 206), spot(math.tau * 3 / N - 0.07, -90, 130), 100, spot(math.tau * 3 / N)),
    "up": look(spot(2.9, 0, 30), spot(3.3, 0, 260), 108, spot(3.6)),
    "tanks": look(spot(4.0, 330, 420), spot(4.6, 40, 270), 104, spot(4.3)),
    "far": look(-spot(0.9) * 1.7 - UP * 470, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Slowtown", "cytoplasm": ("Scrumping", "even"), "sky": "Downtown"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heloderma", "Charge", 4), ("Solifuge", "Time", 4), ("Armadillo", "Mass", 4), ("Warthog", "Space", 4), ("Ceratotherium", "Charge", 2))]
HIVES = []
