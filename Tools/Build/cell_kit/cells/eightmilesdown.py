"""A village at the bottom of a canyon as deep as a mountain, and the post goes down to it on mules.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "eightmilesdown"
SEED = 4184
NAME = "It Is All Downhill Till You Have to Come Back"
DESCRIPTION = "There is no road. There is only a path, and it goes down the wall of the canyon back and forward and back and forward, eight miles of it, with a drop on one side. Every morning except Sunday ten mules set off from the top in a string with the letters, and somebody's new washing machine, and the bread and the ice cream. It takes them three hours. They walk on the outside edge on purpose, and nobody knows why. At the bottom there is a waterfall the colour of a swimming pool, and a very small post office with its own special stamp. Go down the path behind the last mule, look over the edge, and finish up in the pool."
ORIGIN = {
    "maker": "a river, and a very long time",
    "today": "ten mules in a string, and one of them has got the ice cream",
    "needs": "a stamp with a mule on it",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, -0.03, 0.39])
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
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
DEEP = 336.0
LEGS = 6
SPAN = 0.92


def wall(h):
    """how far out the wall is, this far up. It goes down in steps"""
    return 0.245 + 0.030 * math.floor(h / 84.0) + 0.018 * h / DEEP


def bearing(e):
    return math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))


def path(t):
    """0 is at the top, and 1 is at the post office"""
    k = min(LEGS - 1, int(t * LEGS))
    x = t * LEGS - k
    b = LEAD + SPAN * ((x - 0.5) if k % 2 == 0 else (0.5 - x))
    h = DEEP * (1 - t)
    y = wall(h) - 0.052
    return at(b, y) * (R + h), at(b, y)


def trail(w):
    n = 100
    for i in range(n):
        p, d = path((i + 0.5) / n)
        q, _ = path((i + 0.62) / n)
        f = W.unit(q - p)
        u = W.unit(d - f * (d @ f))
        w.part = "path"
        w.plate(p, u, f, (40, 11, LEGS * SPAN * (R + 200) / n * 0.98), W.BLUE if i % 2 else A)


def mule(w, p, u, f, k):
    s = np.cross(u, f)
    col = (B, W.BLUE)[k % 2]
    w.part = "mule"
    w.plate(p + u * 34, u, f, (20, 21, 48), col)
    w.plate(p + u * 52 + f * 28, s, W.unit(f + u * 1.3), (13, 15, 27), col)
    w.plate(p + u * 62 + f * 45, s, W.unit(f - u * 0.5), (13, 13, 27), W.BLUE)
    for m in (-1, 1):
        w.plate(p + u * 77 + f * 33 + s * m * 5, s, u, (6, 5, 20), col)
        for e in (-1, 1):
            w.plate(p + u * 12 + f * e * 17 + s * m * 6, f, u, (8, 8, 24), W.BLUE)
        w.part = "post"                                           # letters, and bread, and a washing machine
        w.plate(p + u * 36 + s * m * 20, s, f, (24, 16, 30), C)
        w.part = "mule"
    w.part = "post"
    w.plate(p + u * 57 - f * 3, u, f, (30, 15, 32), (A, C)[k % 2])


def string(w):
    for k in range(10):
        t = 0.105 + 0.0245 * k + 0.30 * (k > 4)
        p, d = path(t)
        q, _ = path(t + 0.004)
        f = W.unit(q - p)
        u = W.unit(d - f * (d @ f))
        mule(w, p + u * 7, u, f, k)


def walls(w):
    for m in (-1, 1):
        for h in range(8):
            z = 42 * h + 21
            y = wall(z - 1) * m
            n = round(math.tau * math.cos(y) * (R + z) / 62)
            for i in range(n):
                b = math.tau * (i + 0.5 * (h % 2)) / n
                j = 0.012 * math.sin(5 * b + 1.3 * h) + 0.010 * math.sin(11 * b + 2 * h)
                e = at(b, y + m * max(-0.006, j))
                if m < 0 and abs((b - LEAD - 0.86 + math.pi) % math.tau - math.pi) < 0.075:
                    continue                                      # this is where the water comes over
                v = W.unit(UP * -m + e * 0.12)
                f = W.unit(np.cross(v, e))
                w.part = "cliff"
                w.plate(e * (R + z), v, f, (40, 15, 60), (C, C, W.BLUE, B, C, W.BLUE, B, A)[h])


def bottom(w):
    b0 = LEAD + 0.86
    for j in range(3):                                            # the colour of a swimming pool
        for h in range(10):
            e = at(b0 + (j - 1) * 0.045, -0.30 - 0.03 * (h // 2) / 2)
            v = W.unit(UP + e * 0.1)
            w.part = "fall"
            w.plate(e * (R + 26 + 35 * h) + UP * 8 * (h % 2), v, e, (26, 8, 33), A if (h + j) % 3 else W.BLUE)
    for i in range(9):
        g = math.tau * i / 9
        e = at(b0 + 0.13 * math.cos(g), -0.13 + 0.10 * math.sin(g))
        w.part = "pool"
        w.plate(e * (R + 9), e, turned(e, e - at(b0, -0.13)), (44, 7, 42), A)
    for i in range(18):                                           # and a very small post office
        b = LEAD + 1.35 + 0.20 * (i // 2)
        m = 1 if i % 2 else -1
        d = at(b, m * 0.135)
        f = turned(d, -UP * m)
        s = np.cross(d, f)
        c = d * R
        col = C if i == 6 else (B, W.BLUE)[(i // 2) % 2]
        for e in (-1, 1):
            w.part = "house"
            w.plate(c + d * 22 + s * e * 28, s, f, (40, 7, 48), col)
        w.plate(c + d * 22 + f * 24, f, s, (40, 7, 48), col)
        w.part = "window"
        w.plate(c + d * 24 + f * 30, f, s, (19, 4, 21), A)
        for e in (-1, 1):
            w.part = "roof"
            w.plate(c + d * 53 + f * e * 15, W.unit(d + f * e * 0.55), s, (37, 7, 68), W.BLUE if i == 6 else C)
    for i in range(13):
        b = LEAD - 0.9 + 0.17 * i
        p, u, f, s = seat(b, 0.05 * (-1) ** i)
        if i % 3 == 0:
            person(w, p + u * 2, u, f, (A, C, B)[i % 3], C, (0.6, 2.6), 0.55)
            continue
        for h in range(2):                                        # cottonwoods
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(p + u * (50 + 27 * h) + o * (25 - 7 * h), W.unit(o + u * 0.6 * h), W.unit(np.cross(u, o)), (29, 7, 31 - 8 * h), A)
        w.plate(p + u * 18, f, u, (10, 10, 34), W.BLUE)


def rim(w):
    HERE.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = abs(lat(e))
        if q < 0.60 or any(e @ v > math.cos(0.26) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP)
        s = np.cross(e, f)
        c = e * (R + DEEP)
        for i in range(5):                                        # cactus
            w.part = "cactus"
            if i < 3:
                w.plate(c + e * (22 + 38 * i), f, e, (22, 22, 36), B if n % 2 else A)
            else:
                m = 1 if i == 3 else -1
                w.plate(c + e * (54 + 10 * m) + s * m * 27, e, s, (14, 14, 32), B if n % 2 else A)
                w.plate(c + e * (76 + 10 * m) + s * m * 38, s, e, (14, 14, 32), B if n % 2 else A)

    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.36:
            return ("floor", (W.BLUE, A, W.BLUE)[(i + h) % 3] if q < 0.07 else (B, W.BLUE)[(i + h) % 2], False, 0)
        return ("mesa", (C, W.BLUE, C, B)[(i // 2 + h) % 4], q > 0.55 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + (DEEP if abs(lat(e)) > 0.40 else 0), 54, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    string(w)
    trail(w)
    bottom(w)
    walls(w)
    rim(w)
    core(w)
    land.first(w, "post", "mule", "window", "pool", "fall", "path", "roof", "house", "tree", "cactus", "cliff", "floor", "mesa", "core")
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
    "whole": look(at(LEAD - 0.45, -0.22, 1140), at(LEAD, 0.12, 640), 104, at(LEAD)),
    "path": look(at(LEAD - 0.42, -0.10, 720), at(LEAD, 0.27, 660), 104, at(LEAD)),
    "mules": look(at(LEAD - 0.46, 0.17, 790), at(LEAD + 0.05, 0.27, 745), 104, at(LEAD)),
    "fall": look(at(LEAD + 1.42, 0.02, 540), at(LEAD + 0.86, -0.20, 620), 104, at(LEAD + 1.1)),
    "village": look(at(LEAD + 1.15, 0.0, 545), at(LEAD + 2.1, 0.0, 530), 104, at(LEAD + 1.6)),
    "far": look(at(LEAD + 0.9, 0.55, 1140), at(LEAD + 0.75, 0.0, 600), 104, at(LEAD + 0.6)),
}
PARTS = {"nucleus": "Post", "membrane": "Strata", "cytoplasm": ("Mailroom", "streams"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Orycteropus", "Charge", 4), ("Vulture", "Time", 2), ("Geococcyx", "Space", 4), ("Cordylus", "Mass", 4))]
HIVES = []
