"""A volcano at night with blue fire running down the inside of it, and people carrying yellow rocks up the path.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wearthewetscarf"
SEED = 4281
NAME = "Put a Wet Scarf Over Your Mouth"
DESCRIPTION = "The gas comes up out of the cracks so hot that it catches light, and it burns blue, and it is only there to be seen in the dark. Then it cools into yellow rock, and people break it up with iron bars and carry it out in two baskets on a stick, up a path with hundreds of steps, past the lake that would melt your boots. Fly in over the rim, down the path past the baskets, and between the blue flames along the edge of the lake"
ORIGIN = {
    "maker": "something hot, a long way down",
    "today": "gas, a crack, and a dark night",
    "needs": "a path, and two baskets on a stick",
}
G0 = 456.0
H = W.frame([0.94, 0.22, 0.30], [0.20, 0.92, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


HIGH = 330.0


def rim(a):
    return 0.80 + 0.05 * math.sin(3 * a + 0.5) + 0.03 * math.sin(7 * a)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    e = rim(a)
    if q < e:
        return R + 6 + HIGH * smooth(0.34, e, q) * (1 + 0.04 * math.sin(9 * a))
    return R + 6 + HIGH * (1 - smooth(e, 1.75, q)) * (1 + 0.04 * math.sin(9 * a)) + 9 * math.sin(11 * a) * smooth(0.9, 1.3, q) * (1 - smooth(1.6, 2.2, q))


def tilted(d, v=None):
    m = 0.02
    s = turned(d, np.cross(UP, d)) if abs(d @ UP) < 0.999 else F
    g = np.cross(s, d)
    u = W.unit(d - g * (rise(W.unit(d + g * m)) - rise(W.unit(d - g * m))) / (2 * m * rise(d)) - s * (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * rise(d)))
    return u


def trail(k):
    # up and over, and there are hundreds of steps
    q = 0.40 + 1.42 * k
    return spot(0.55 + 0.62 * math.sin(9.5 * k), q)


def path(w):
    n = 66
    w.part = "path"
    for i in range(n):
        d, e = trail(i / n), trail((i + 1) / n)
        u = tilted(d)
        v = e * rise(e) - d * rise(d)
        v = W.unit(v - u * (v @ u))
        w.plate(d * (rise(d) + 12), u, v, (56, 11, 0.95 * float(np.linalg.norm(e * rise(e) - d * rise(d)))), W.BLUE if i % 2 else C)
    m = 26
    for i in range(m):
        k = (i + 0.5) / m
        d = trail(k)
        up = i % 4 != 0                                           # and empty on the way back in
        e = trail(k + (0.012 if up else -0.012))
        f = turned(d, e - d)
        s = np.cross(d, f)
        c = d * (rise(d) + 19) + s * 9 * (-1) ** i
        person(w, c, d, f, (A, B, W.BLUE)[i % 3], (B, C, A)[i % 3], (2.4, 0.5), 1.0)
        w.part = "yoke"
        w.plate(c + d * 80, d, f, (9, 7, 132), W.BLUE)
        for g in (-1, 1):
            w.part = "load"
            b = c + f * g * 62 + d * 26
            if up:
                w.plate(b + d * 26, W.unit(d + f * 0.4), W.unit(s + f * 0.3), (27, 22, 29), C)
                w.plate(b + d * 42 + s * 5, W.unit(d - s * 0.5), f, (17, 17, 19), C)
            w.part = "basket"
            hoop(w, b + d * 6, d, f, 17, 6, 25, 6, (B,), -0.2)
            stick(w, b + d * 18, c + f * g * 60 + d * 78, 4, 4, W.BLUE)


def flames(w):
    # it burns blue, and only in the dark
    n = 0
    for k in range(7):
        a0 = 2.0 + 0.62 * k
        for i in range(10):
            q = 0.40 + 0.036 * i
            a = a0 + 0.20 * math.sin(3 * i * 0.4 + k)
            if q > rim(a) - 0.05:
                break
            d = spot(a, q)
            u = tilted(d)
            f = turned(u, UP)
            s = np.cross(u, f)
            c = d * (rise(d) + 8)
            n += 1
            w.part = "flame"
            for j in range(4):
                g = math.tau * j / 4 + i
                o = f * math.cos(g) + s * math.sin(g)
                big = (38, 72, 30, 54)[(j + i) % 4]
                v = W.unit(W.unit(d + u) + o * 0.22 + s * 0.18 * math.sin(n))
                w.plate(c + o * 15 + v * big * 0.5, W.unit(np.cross(v, np.cross(o, v))), v, (17, 7, big), A if (j + i) % 4 else W.BLUE)
                if big > 50:
                    w.plate(c + o * 15 + v * (big + 11), W.unit(np.cross(v, np.cross(o, v))), W.unit(v + s * 0.4), (8, 5, 27), W.BLUE)
    for i in range(34):                                           # and that is it when it has cooled down
        a = 1.75 + 4.3 * ((i * 0.618) % 1.0)
        q = 0.39 + 0.33 * ((i * 0.7549) % 1.0)
        d = spot(a, q)
        u = tilted(d)
        f = turned(u, F * math.cos(i) + S * math.sin(i))
        w.part = "sulphur"
        c = d * (rise(d) + 14)
        w.plate(c, W.unit(u + f * 0.4), W.unit(np.cross(u, f)), (44, 32, 50), C)
        w.plate(c + u * 19 + f * 14, W.unit(u - f * 0.5), f, (27, 22, 32), C)
        if i % 3 == 0:
            e = W.unit(d + turned(d, UP) * 0.09)
            if e @ UP < 0.93:
                g = turned(e, d - e)
                person(w, e * (rise(e) + 9), e, g, B, A, (2.0, 2.0), 1.0)
                w.part = "bar"
                stick(w, e * (rise(e) + 112) - g * 14, e * (rise(e) + 34) + g * 42, 6, 6, W.BLUE)


def smoke(w):
    for k in range(3):
        a = 2.6 + 1.25 * k
        d = spot(a, 0.62)
        c = d * (rise(d) + 40)
        for j in range(7):
            v = W.unit(UP + 0.3 * F * math.sin(0.8 * j + k) + 0.3 * S * math.cos(0.7 * j + 2 * k))
            c = c + v * (30 + 4 * j)
            w.part = "smoke"
            hoop(w, c, v, W.unit(F + S * 0.3), 17 + 7 * j, 6 + j // 2, 22 + 2 * j, 7, (W.BLUE,) if j % 3 else (B,), 0.15)


def below(w):
    made = []
    n = 0
    for i in range(300):
        z = 0.10 - 1.06 * (i + 0.5) / 300
        d = spot(2.399963 * i, math.acos(z))
        if any(d @ e > 0.957 for e in made) or min(1 - d @ trail(j / 30) for j in range(31)) < 0.02:
            continue
        made.append(d)
        n += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if n % 6 == 0:
            w.part = "hut"
            for m in (-1, 1):
                w.plate(c + f * m * 30 + d * 24, f, s, (46, 8, 74), W.BLUE)
                w.plate(c + s * m * 38 + d * 24, s, f, (46, 8, 50), W.BLUE)
                w.plate(c + f * m * 20 + d * 60, W.unit(d + f * m * 0.8), s, (54, 8, 96), C)
            w.plate(c + f * 35 + d * 20, f, d, (22, 6, 36), A)
            w.part = "sacks"                                      # they weigh it here
            for j in range(4):
                w.plate(c + f * 62 + s * (24 * j - 36) + d * (12 + 18 * (j % 2)), d, s, (26, 19, 22), C)
        else:
            w.part = "tree"
            stick(w, c, c + d * (30 + 10 * (n % 3)), 11, 11, W.BLUE)
            for h in range(3):
                hoop(w, c + d * (44 + 27 * h + 10 * (n % 3)), d, f, 31 - 8 * h, 7 - h, 30, 8, (B, A) if n % 2 else (B,), 0.7)


def mountain(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        e = rim(a)
        if q < 0.36:
            return ("lake", A, False, 0)
        if q < 0.43:
            return ("shore", C, False, 0)
        if q < e + 0.02:
            v = math.sin(5 * a + 2 * math.sin(6 * q))
            return ("inside", C if v > 0.55 else B if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0 and q > 0.6, 0)
        v = math.sin(11 * a)
        return ("outside", (W.BLUE if v > 0.3 else B) if q < 1.75 else (A if (i + 2 * h) % 3 == 0 else W.BLUE), (i + 2 * h) % 2 == 0 and q > 1.0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    path(w)
    flames(w)
    smoke(w)
    below(w)
    mountain(w)
    core(w)
    air.fill(w, "lamp", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "bar", "yoke", "load", "basket", "man", "flame", "sulphur", "hut", "sacks", "tree", "smoke", "path", "lake", "shore", "inside", "outside", "core")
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
    "whole": look(F * 420 + S * 260 + UP * 1080, UP * 520 - F * 60, 104, F),
    "over": look(spot(0.6, 0.95) * (R + 560), UP * (R + 40), 104, UP),
    "lake": look(UP * (R + 130) + F * 150 + S * 60, spot(3.4, 0.60) * (R + 190), 104, UP),
    "path": look(spot(0.9, 0.42) * (R + 220), spot(0.4, 0.72) * (R + 290), 104, UP),
    "flames": look(spot(2.3, 0.36) * (R + 150), spot(3.6, 0.56) * (R + 150), 104, UP),
    "far": look(-F * 900 + S * 420 + UP * 560, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Campfires", "membrane": "Firemountain", "cytoplasm": ("Cinders", "streams"), "sky": "Volcanoes"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Egret", "Mass", 4), ("Manatee", "Space", 2), ("Anhinga", "Charge", 4), ("Betta", "Mass", 4))]
HIVES = []
