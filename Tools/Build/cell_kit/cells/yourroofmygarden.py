"""Three hundred and fifty concrete boxes piled up beside a harbour, with somebody living in every one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "yourroofmygarden"
SEED = 4167
NAME = "Your Roof Is My Garden"
DESCRIPTION = "An architect had a very good idea with some toy bricks, and nobody stopped him. Every house is the same box, and they are piled up any way at all, sticking out and leaning over, so that everybody's roof is the garden of whoever lives on top. No two are the same way round. You go home along a bridge, up some stairs, round the back of the Tremblays' kitchen and down again. The postman has a map. Go in through the holes in the middle, where the sky comes down, and see if you can find number two hundred and eight."
ORIGIN = {
    "maker": "somebody with a box of toy bricks",
    "today": "three hundred and fifty boxes, all the same, and a crane",
    "needs": "a map for the postman",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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
STEP = 0.205
H = 64.0


def box(w, c, u, f, col, k, garden):
    """they are all the same box"""
    s = np.cross(u, f)
    L, B2 = 97.0, 66.0
    w.part = "box"
    for m in (-1, 1):
        w.plate(c + s * m * (B2 / 2 - 4), s, f, (H - 13, 8, L * 0.98), col)
        w.plate(c + f * m * (L / 2 - 4) + u * 19, f, s, (14, 7, B2 - 20), col)
        w.part = "glass"
        w.plate(c + f * m * (L / 2 - 7) - u * 8, f, s, (33, 5, B2 - 26), A if (k + m) % 3 else W.BLUE)
        w.part = "box"
    w.plate(c - u * (H / 2 - 4), u, f, (B2 - 2, 7, L), col)
    w.plate(c + u * (H / 2 - 5), u, f, (B2 - 2, 7, L), W.BLUE if col is not W.BLUE else C)
    w.part = "glass"
    for m in (-1, 1):
        w.plate(c + s * m * (B2 / 2 + 2) + f * 22 * m, s, f, (24, 4, 27), A if (k * 3 + m) % 4 else C if col is not C else B)
    if garden:                                                    # that is somebody's garden, and somebody else's roof
        t = c + u * (H / 2)
        w.part = "garden"
        for m in (-1, 1):
            w.plate(t + s * m * 29 + u * 8, s, f, (16, 5, L * 0.9), W.BLUE)
        if k % 3 == 0:
            w.part = "tree"
            w.plate(t + u * 14 - f * 20, f, u, (7, 7, 27), W.BLUE)
            for j in range(5):
                g = math.tau * j / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(t + u * 38 - f * 20 + o * 13, W.unit(o + u * 0.4), W.unit(u - o * 0.4), (17, 7, 28), A if k % 2 else B)
        elif k % 3 == 1:
            w.part = "people"
            person(w, t + f * 14, u, turned(u, f if k % 2 else s), (C, A, B)[k % 3], W.BLUE, ((2.6, 0.6), (0.6, 0.6))[k % 2], 0.56)
        else:
            for j in range(4):
                w.plate(t + u * 9 + f * (j - 1.5) * 20, u, s, (13, 11, 44), A if j % 2 else B)


def pile(w):
    """any way at all"""
    N = 11
    k = 0
    FULL = set()
    for h in range(9):
        reach = N - h // 2 * 2
        for i in range(reach):
            for m in (-1, 1):
                x = i - (reach - 1) / 2
                j = math.sin(12.9 * i + 78.2 * h + 3.1 * m)
                if h > 2 and j > 0.72:                            # and holes, where the sky comes down
                    continue
                FULL.add((round(x * 2), h, m))
    for (x2, h, m) in sorted(FULL):
        x = x2 / 2
        j = math.sin(12.9 * x2 + 41.7 * h + 3.1 * m)
        b = LEAD + STEP * x * (0.96 if h < 5 else 0.93) + 0.012 * j
        y = m * (0.415 - 0.040 * h) + 0.012 * math.sin(7 * x2 + h)
        d = at(b, y)
        u = d
        f = turned(d, at(b + 0.1) - at(b))
        if (x2 + h) % 2 and h < 7:                                # that one is sideways
            pass
        c = d * (R + 34 + H * h)
        s = np.cross(u, f)
        way = f if (h + (x2 // 2)) % 2 == 0 else W.unit(s * m + f * 0.0)
        col = (W.BLUE, C, W.BLUE, B, C)[(x2 * 3 + h * 2 + m) % 5]
        up = any((x2 + q, h + 1, m) in FULL for q in (0,))
        box(w, c, u, way, col, k, not up)
        k += 1
    for h in (1, 3, 5):                                           # and you go home along here
        for i in range(22):
            q = (i - 10.5) * STEP * 0.42
            for m in (-1, 1):
                if (i + h) % 7 == 0:
                    continue
                y = m * (0.415 - 0.040 * h - 0.118)
                d = at(LEAD + q, y)
                f = turned(d, at(LEAD + q + 0.1) - at(LEAD + q))
                w.part = "path"
                w.plate(d * (R + 4 + H * h), d, f, (24, 7, 43), W.BLUE)
                if i % 5 == 2:
                    w.part = "people"
                    person(w, d * (R + 9 + H * h), d, f if i % 2 else -f, (A, C, B)[(i + h) % 3], (B, W.BLUE, A)[i % 3], (0.6, 0.6), 0.54)


def harbour(w):
    HERE.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        o = W.unit(e - UP * (e @ UP))
        near = o @ at(LEAD) > math.cos(1.45)
        if (near and abs(q) < 0.66) or any(e @ v > math.cos(0.30) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 3 == 0:                                            # big tins, for the wheat
            for t in (-1, 1):
                for h in range(4):
                    for j in range(6):
                        g = math.tau * (j + 0.5 * (h % 2)) / 6
                        v = f * math.cos(g) + s * math.sin(g)
                        w.part = "silo"
                        w.plate(c + s * t * 38 + e * (24 + 46 * h) + v * 29, v, e, (31, 7, 44), C if h % 2 else W.BLUE)
        elif n % 3 == 1:
            for i in range(6):
                w.part = "ship"
                w.plate(c + f * (i - 2.5) * 34 + e * (17 + 1.2 * (i - 2.5) ** 2), e, f, (48 - 5 * abs(i - 2.5), 26, 33), B)
                if 0 < i < 5:
                    for h in range(1 + (n + i) % 3):
                        w.plate(c + f * (i - 2.5) * 34 + e * (43 + 23 * h), e, f, (40, 21, 30), (C, A, W.BLUE)[(i + h + n) % 3])
        else:
            for i in range(3):
                for j in range(2):
                    w.part = "wave"
                    w.plate(c + e * 13 + s * (i - 1) * 42 + f * (j - 0.5) * 38, W.unit(e + f * 0.6 * (-1) ** j), s, (32, 8, 39), A if j else W.BLUE)

    def paint(e, i, h):
        q = lat(e)
        o = W.unit(e - UP * (e @ UP))
        if o @ at(LEAD) > math.cos(1.30) and abs(q) < 0.56:
            return ("quay", W.BLUE if (i + h) % 4 else B, False, 0)
        return ("sea", A if (i + 2 * h) % 5 else B, abs(q) > 0.5 and (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    pile(w)
    harbour(w)
    core(w)
    air.fill(w, "tree", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flower")
    land.first(w, "glass", "garden", "tree", "people", "path", "box", "silo", "ship", "wave", "quay", "sea", "core")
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
    "whole": look(at(LEAD - 0.75, 0.72, 1150), at(LEAD, 0.0, 650), 104, at(LEAD)),
    "in": look(at(LEAD - 1.50, 0.0, 640), at(LEAD - 0.7, 0.0, 630), 104, at(LEAD - 1.1)),
    "middle": look(at(LEAD - 0.45, 0.02, 560), at(LEAD + 0.2, 0.0, 670), 104, at(LEAD)),
    "roofs": look(at(LEAD - 0.52, 0.48, 940), at(LEAD, 0.18, 760), 104, at(LEAD - 0.2, 0.3)),
    "path": look(at(LEAD + 0.62, 0.17, R + 116), at(LEAD, 0.20, R + 120), 104, at(LEAD + 0.3)),
    "far": look(at(LEAD + 1.4, -0.75, 1150), at(LEAD + 0.6, 0.0, 560), 104, at(LEAD + 0.9)),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Itisforyou", "cytoplasm": ("Kitchengarden", "layers"), "sky": "Dockside"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Goose", "Mass", 3), ("Gallus", "Charge", 4), ("Micromys", "Time", 4), ("Triturus", "Space", 4))]
HIVES = []
