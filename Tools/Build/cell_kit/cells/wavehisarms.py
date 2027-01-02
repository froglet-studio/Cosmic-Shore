"""A line of towers over the hills with great wooden arms on top, each one copying the one before.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wavehisarms"
SEED = 4135
NAME = "He Is Not Waving at You"
DESCRIPTION = "There is a tower on every hill, and on every tower there is a beam with an arm at each end, and there is a man underneath with a telescope. When the arms on the last tower move he pulls the ropes until his are the same. Then the next one does. He has no idea what it says. It goes from the sea to the king in twelve minutes. In the ninth tower they have been copying it wrong since Tuesday. Go along the line from tower to tower, and in under the arms."
ORIGIN = {
    "maker": "a long way from the sea to the king",
    "today": "a tower on every hill, and a man with a telescope in each of them",
    "needs": "somebody to notice that the ninth one has got it wrong",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.94, 0.0, -0.34])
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


N = 12
FIRST = 0.5


def rise(d):
    """a hill under every one of them"""
    a = math.atan2(d @ S2, d @ S1)
    q = (math.cos(N * (a - FIRST)) + 1) / 2
    return R - 4 + 40 * q ** 1.4 * math.exp(-(lat(d) / 0.34) ** 2) + 26 * math.exp(-((abs(lat(d)) - 0.95) / 0.3) ** 2) * (0.5 + 0.5 * math.sin(5 * a))


def foot(k):
    b = FIRST + math.tau * k / N
    u = W.unit(at(b))
    f = turned(u, at(b + 0.1) - at(b))
    return u * (R + 32), u, f, np.cross(u, f)


def sign(k):
    """what it says. From the ninth one on it says something else"""
    return (0.62, 1.95, -0.85) if k < 8 else (-0.62, 0.55, 2.35)


def arms(w):
    for k in range(N):
        p, u, f, s = foot(k)
        t, a, b = sign(k)
        c = p + u * 356
        v = s * math.cos(t) + u * math.sin(t)
        w.part = "beam"
        for i in range(6):
            w.plate(c + f * 26 + v * (i - 2.5) * 45, f, v, (27, 9, 43), C)
        for m, g in ((-1, a), (1, b)):                            # and an arm on each end, any way he likes
            e = c + f * 40 + v * m * 128
            q = s * math.cos(g) + u * math.sin(g)
            w.part = "arm"
            for i in range(4):
                w.plate(e + q * (20 + 33 * i), f, q, (33 - 2 * i, 8, 31), A if k < 8 else B)
            w.plate(e - q * 24, f, q, (15, 11, 31), W.BLUE)
        w.part = "mast"
        for i in range(4):
            w.plate(p + u * (222 + 45 * i), f, u, (17, 17, 43), W.BLUE)
        for m in (-1, 1):
            w.part = "rope"
            q0, q1 = p + u * 190 + s * m * 23 + f * 6, c + v * m * 116 + f * 12
            for i in range(4):
                w.plate(q0 + (q1 - q0) * (i + 0.5) / 4, turned(W.unit(q1 - q0), f), W.unit(q1 - q0), (4, 4, np.linalg.norm(q1 - q0) / 4 * 0.9), W.BLUE)


def towers(w):
    for k in range(N):
        p, u, f, s = foot(k)
        for h in range(4):
            r = 58 - 4 * h
            for j in range(8):
                g = math.tau * (j + 0.5) / 8
                o = f * math.cos(g) + s * math.sin(g)
                if h == 0 and j in (1, 6) or h == 2 and j % 2 == 0:
                    continue
                w.part = "tower"
                w.plate(p + o * r + u * (15 + 40 * h), o, u, (math.tau * r / 8 * 0.88, 10, 38), (W.BLUE, W.BLUE, C if k % 3 == 0 else W.BLUE, B)[h])
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "tower"
            w.plate(p + o * 36 + u * 163, u, o, (32, 9, 48), B)
            w.plate(p + o * 60 + u * 182, o, u, (8, 8, 30), W.BLUE)
        for m, who in ((-1, A), (1, C)):                          # one looks and one pulls
            w.part = "man"
            person(w, p + s * m * 23 + u * 170, u, f * (1 if m > 0 else -1), who, B, ((1.6, 1.6), (2.9, 2.5))[(m + 1) // 2], 0.44)
        q = W.unit(-f - u * 0.06)
        w.part = "telescope"
        w.plate(p - s * 23 - f * 28 + u * 206, u, q, (9, 9, 33), C)
        w.plate(p - s * 23 - f * 61 + u * 204, u, q, (13, 13, 30), B)


def travellers(w):
    """a man with the same message on a horse, who left yesterday"""
    for k in range(N):
        b = FIRST + math.tau * (k + 0.5) / N
        d = W.unit(at(b, 0.10))
        f = turned(d, at(b + 0.1) - at(b))
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        if k % 3 == 0:
            K = 1.5
            w.part = "horse"
            w.plate(c + d * 34 * K, d, f, (18 * K, 20 * K, 48 * K), B)
            w.plate(c + d * 53 * K + f * 28 * K, W.unit(f - d * 0.6), W.unit(d + f * 0.6), (12 * K, 13 * K, 30 * K), B)
            w.plate(c + d * 66 * K + f * 45 * K, W.unit(d + f * 0.5), W.unit(f - d * 0.5), (11 * K, 11 * K, 24 * K), W.BLUE)
            w.plate(c + d * 33 * K - f * 33 * K, s, W.unit(d - f * 0.8), (7 * K, 7 * K, 26 * K), C)
            for m in (-1, 1):
                for e in (-1, 1):
                    w.plate(c + s * m * 7 * K + f * e * (21 + 5 * m) * K + d * 12 * K, s, W.unit(d - f * e * 0.5), (6 * K, 6 * K, 25 * K), W.BLUE)
            w.part = "man"
            person(w, c + d * 44 * K, d, f, C, A, (1.7, 1.7), 0.5)
        else:
            for i in range(3):
                g = 2.1 * i + k
                e = W.unit(d * 9 + (f * math.cos(g) + s * math.sin(g)) * 1.0)
                h = turned(e, f * math.cos(3 * g) + s * math.sin(3 * g))
                q = e * (rise(e) + 5)
                w.part = "sheep"
                w.plate(q + e * 22, e, h, (25, 22, 35), W.BLUE)
                w.plate(q + e * 29 + h * 24, W.unit(h - e * 0.4), e, (11, 13, 17), B)
                for m in (-1, 1):
                    w.plate(q + np.cross(e, h) * m * 7 + e * 5, h, e, (6, 20, 12), B)


def country(w):
    SEEN.clear()
    for k in range(240):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.36 or any(e @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (rise(e) + 2)
        if n % 3 == 0:
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 27 + e * 22, f, s, (42, 7, 70), W.BLUE)
                w.plate(c + s * m * 38 + e * 22, s, f, (42, 7, 46), W.BLUE)
                w.part = "roof"
                w.plate(c + f * m * 17 + e * 57, W.unit(e + f * m * 0.8), s, (43, 7, 84), C if n % 2 else B)
            w.plate(c + s * 27 + e * 86, f, e, (16, 16, 32), W.BLUE)
        else:
            for h in range(4):
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    o = f * math.cos(g) + s * math.sin(g)
                    r = 34 - 8 * h
                    w.part = "tree"
                    w.plate(c + e * (45 + 32 * h) + o * r * 0.8, W.unit(o + e * 0.5), W.unit(e - o * 0.5), (r * 1.05, 6, 36), A if n % 2 else B)
            w.plate(c + e * 13, f, e, (12, 12, 28), W.BLUE)
    for i in range(100):                                          # the road to the king, for anybody who has the time
        b = math.tau * i / 100
        d = W.unit(at(b, 0.20 + 0.03 * math.sin(7 * b)))
        f = turned(d, at(b + 0.1) - at(b))
        w.part = "road"
        w.plate(d * (rise(d) + 7), d, f, (34, 8, math.tau * R / 100 * 0.92), C)

    def paint(e, i, h):
        q = rise(e)
        return ("hill", (A if (i // 2 + h) % 3 else W.BLUE) if abs(lat(e)) < 0.30 else (B, W.BLUE, C, W.BLUE)[(i // 3 + h // 2) % 4], abs(lat(e)) > 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    arms(w)
    towers(w)
    travellers(w)
    country(w)
    core(w)
    air.fill(w, "windmill", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "telescope", "man", "rope", "arm", "beam", "mast", "horse", "sheep", "tower", "house", "roof", "tree", "road", "hill", "core")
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
    "whole": look(at(FIRST + 0.8, -0.62, 1150), at(FIRST + 0.8, 0.0, 560), 104, at(FIRST + 0.8)),
    "line": look(at(FIRST - 0.62, 0.10, 900), at(FIRST + 0.5, 0.0, 780), 104, at(FIRST)),
    "man": look(foot(3)[0] + foot(3)[1] * 236 + foot(3)[2] * 175 + foot(3)[3] * 60, foot(3)[0] + foot(3)[1] * 200, 104, foot(3)[1]),
    "arms": look(foot(1)[0] + foot(1)[1] * 330 + foot(1)[2] * 330, foot(1)[0] + foot(1)[1] * 330, 104, foot(1)[1]),
    "wrong": look(at(FIRST + math.tau * 7.0 / N - 0.40, -0.42, 860), at(FIRST + math.tau * 7.7 / N, 0.0, 740), 104, at(FIRST + math.tau * 7.5 / N)),
    "far": look(UP * 1080 + at(0.4) * 0.5, at(0.4) * 0.2, 104, at(2)),
}
PARTS = {"nucleus": "Mills", "membrane": "Clocktower", "cytoplasm": ("Overthehills", "layers"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tyrannosaurus", "Space", 2), ("Aurelia", "Charge", 4), ("Euprymna", "Mass", 4), ("Styracosaurus", "Time", 2), ("Llama", "Time", 2))]
HIVES = []
