"""Somebody swimming across the whole sea from one country to the next, with a small boat alongside.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfwayacross"
SEED = 4031
NAME = "France Is That One"
DESCRIPTION = "It is thirty-three kilometres, and she has greased herself all over like a cake tin. There is somebody in the boat with some soup on the end of a pole."
ORIGIN = {
    "maker": "a beach, and a very stupid idea",
    "today": "one person, a long way from either side",
    "needs": "another country, in about nine hours",
}
G0 = 456.0
H = W.frame([-0.22, 0.92, 0.32], [0.50, 0.30, 0.81])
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
S1, S2 = X, Z                                                     # she is going along S1
R = 474.0


def spot(t, y=0.0):
    d = UP * math.cos(t) + S1 * math.sin(t)
    return W.unit(d * R + S2 * y)


def swell(d):
    """Three lots of waves, and none of them have been told about the others."""
    return 9 * math.sin(d @ S1 * 21 + 1.6 * math.sin(3 * (d @ S2))) + 5 * math.sin((d @ S1 + 0.8 * (d @ S2)) * 33) + 3 * math.sin((d @ S2) * 41 - d @ UP * 9)


def sea(w):
    m = 40
    for h in range(m):
        lat = -math.pi / 2 + math.pi * (h + 0.5) / m
        n = max(5, round(math.tau * R * math.cos(lat) / 46))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = S2 * math.sin(lat) + (UP * math.cos(a) + S1 * math.sin(a)) * math.cos(lat)
            if d @ S1 > 0.86 or d @ S1 < -0.86:
                continue
            e = turned(d, np.cross(S2, d))
            g = np.cross(d, e)
            z = swell(d)
            de = (swell(W.unit(d + e * 0.03)) - swell(W.unit(d - e * 0.03))) / (0.06 * R)
            dg = (swell(W.unit(d + g * 0.03)) - swell(W.unit(d - g * 0.03))) / (0.06 * R)
            w.part = "sea"
            c = d * (R + z)
            nrm = W.unit(d - e * de - g * dg)
            w.plate(c, nrm, e, (math.pi * R / m * 0.95, 10, math.tau * R * math.cos(lat) / n * 0.95), A if z > 5 else W.BLUE if z > -6 else B)
            if (i * 3 + h) % 17 == 0:
                w.sow(c + nrm * 6, nrm, W.BED)


def swimmer(w):
    """Do not talk to her about sharks."""
    d, f, s = UP, S1, S2
    c = UP * (R + 24)
    K = 2.1
    P = lambda x, y, z: c + (f * x + s * y + d * z) * K
    w.part = "swimmer"
    w.plate(P(0, 0, 0), d, f, (32 * K, 16 * K, 44 * K), C)
    w.plate(P(-34, 0, -2), d, f, (28 * K, 15 * K, 22 * K), C)
    w.plate(P(34, 3, 2), W.unit(d + s * 0.5), f, (20 * K, 20 * K, 21 * K), A)          # turned to breathe
    w.plate(P(33, 12, 5), W.unit(s + d * 0.5), f, (9 * K, 5 * K, 15 * K), B)
    w.plate(P(14, 21, 17), s, W.unit(d + f * 0.5), (10 * K, 10 * K, 28 * K), W.BLUE)
    w.plate(P(32, 23, 34), s, W.unit(f - d * 0.05), (9 * K, 9 * K, 28 * K), W.BLUE)
    w.plate(P(51, 23, 31), d, f, (11 * K, 5 * K, 12 * K), W.BLUE)
    w.plate(P(38, -20, -5), d, f, (10 * K, 10 * K, 50 * K), W.BLUE)
    for m in (-1, 1):
        w.plate(P(-60, m * 8, -2 + 4 * m), d, W.unit(f - d * 0.12 * m), (12 * K, 12 * K, 30 * K), W.BLUE)
        w.plate(P(-87, m * 8, -2 + 7 * m), d, W.unit(f + d * 0.14 * m), (10 * K, 9 * K, 24 * K), W.BLUE)
    for k in range(20):                                           # where she has been
        for m in (-1, 1):
            t = -0.44 - 0.035 * k
            e = spot(t, m * (22 + 5.4 * k))
            g = turned(e, spot(t + 0.02, m * (22 + 5.4 * k)) - e)
            w.part = "foam"
            w.plate(e * (R + swell(e) + 15), e, W.unit(g + np.cross(e, g) * -0.25 * m), (15, 7, 24), A if k % 2 else W.BLUE)
    for k in range(9):
        b = 2.4 * k
        w.part = "foam"
        w.plate(P(-104, 0, 6) + (d * abs(math.cos(b)) + s * math.sin(b)) * 7 * math.sqrt(k) * K * 0.9, W.unit(d + s * math.sin(b)), f, (13, 13, 13), A)


def boat(w):
    """It is chicken."""
    y = 185
    d = spot(0.05, y)
    f = turned(d, S1)
    s = np.cross(d, f)
    s = s if s @ S2 > 0 else -s
    c = d * (R + 6)
    n = 8
    for i in range(n):
        x = -112 + 224 * (i + 0.5) / n
        b = 44 * (1 - max(0.0, (x - 20) / 100) ** 1.7) if x > 20 else 44
        for m in (-1, 1):
            for h in range(2):
                w.part = "boat"
                w.plate(c + f * x + s * m * (b - 5 + 5 * h) + d * (13 + 25 * h + max(0, x - 40) * 0.14), W.unit(s * m - d * 0.25), W.unit(f - s * m * (0.0 if x < 20 else 0.34 + 0.003 * x)), (24, 7, 27), C if h else W.BLUE)
        w.part = "boat"
        w.plate(c + f * x + d * 10, d, f, (2 * b - 22, 6, 26), W.BLUE)
    w.plate(c - f * 114 + d * 24, f, s, (46, 7, 80), C)
    w.part = "cabin"
    for m in (-1, 1):
        w.plate(c - f * 8 + s * m * 26 + d * 58, s, f, (58, 6, 58), A)
        w.plate(c - f * 8 + f * m * 32 + d * 58, f, s, (58, 6, 44), W.BLUE)
    w.plate(c - f * 8 + d * 92, d, f, (66, 7, 80), B)
    bar(w, c - f * 20 + d * 98, c - f * 20 + d * 206, 3, 7, W.BLUE)
    w.plate(c - f * 42 + d * 186, s, f, (30, 4, 38), C)
    q = c + f * 48 + d * 26
    w.part = "crew"
    person(w, q, d, -s, B, A, (1.6, 1.6), 0.95)
    person(w, c - f * 78 + d * 18, d, -s, A, C, (2.7, 0.8), 0.95)
    p0, p1 = q + d * 66 - s * 22, UP * (R + 96) + S1 * 96 + S2 * 58
    w.part = "pole"
    bar(w, p0, p1, 4, 6, A)
    drum(w, "pole", p1 - UP * 30, p1 - UP * 6, 10, 15, 7, C)


def others(w):
    for k, (t, y, z, long) in enumerate(((0.95, 110, 1, 330), (-0.75, -270, -1, 300), (2.3, 60, 1, 330), (-2.5, 120, -1, 280))):
        d = spot(t, y)                                            # they do not stop. They cannot
        f = turned(d, S2 * z)
        s = np.cross(d, f)
        c = d * (R + 2)
        n = 7
        for i in range(n):
            x = long * ((i + 0.5) / n - 0.5)
            q = W.unit(c + f * x)
            g = turned(q, f)
            e = np.cross(q, g)
            b = 38 if i < n - 1 else 20
            for m in (-1, 1):
                w.part = "ship"
                w.plate(q * (R + 30) + e * m * b, e, g, (56, 9, long / n * 0.95), (C, B, C, B)[k])
            w.plate(q * (R + 60), q, g, (2 * b - 4, 7, long / n * 0.94), W.BLUE)
            if 0 < i < n - 1:
                for h in range(1 + (i * 3 + k) % 3):
                    for m in (-1, 1):
                        w.part = "box"
                        w.plate(q * (R + 78 + 29 * h) + e * m * 18, q, g, (32, 27, long / n * 0.88), (A, B, C, W.BLUE)[(i + h + (m > 0) + k) % 4])
            elif i == 0:
                w.part = "cabin"
                w.plate(q * (R + 106), g, e, (86, 24, 66), W.BLUE)
                w.plate(q * (R + 156), q, e, (30, 12, 88), A)
    for k in range(10):                                           # and jellyfish
        t = 0.42 + 0.0 * k
        d = spot(0.30 + 0.075 * k, -95 - 38 * math.sin(2.1 * k))
        x, y = W.tangent_pair(d)
        c = d * (R + 34)
        w.part = "jelly"
        w.plate(c + d * 11, d, x, (19, 7, 19), B)
        for j in range(6):
            b = math.tau * j / 6
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(c + o * 16, W.unit(o + d * 0.6), np.cross(d, o), (17, 6, 16), B if j % 2 else A)


def countries(w):
    for z in (-1, 1):
        u = S1 * z
        x, y = UP, S2
        m = 24
        for j in range(m):
            b = math.tau * j / m
            o = x * math.cos(b) + y * math.sin(b)
            r = 246 + 14 * math.sin(3 * b + z) + 8 * math.sin(7 * b)
            base = math.sqrt(R * R - r * r)
            if z < 0:                                             # white cliffs. It was there that it seemed like a good idea
                for h in range(3):
                    w.part = "cliff"
                    w.plate(u * (base + 6 + 40 * h) + o * (r - 4 * h), o, np.cross(u, o), (38, 10, math.tau * r / m * 0.95), W.BLUE if (j + h) % 5 else A)
            else:                                                 # and that is the other one. It has got a beach
                w.part = "beach"
                w.plate(u * (base + 12) + o * (r - 14), W.unit(o + u * 1.6), np.cross(u, o), (64, 9, math.tau * r / m * 0.95), C)
        flat = math.sqrt(R * R - 246 * 246) + (126 if z < 0 else 34)
        for ring, k in ((22, 5), (64, 11), (107, 17), (150, 23), (194, 30)) if z < 0 else ((22, 5), (64, 11), (107, 17), (150, 23), (190, 28)):
            for j in range(k):
                b = math.tau * j / k
                o = x * math.cos(b) + y * math.sin(b)
                w.part = "land"
                hue = (W.BLUE, B)[(j + ring) % 2] if z < 0 else (W.BLUE, A)[(j + ring) % 2]
                w.plate(u * flat + o * ring, u, np.cross(u, o), (39, 9, math.tau * ring / k * 0.94), hue)
                if ring > 60 and (j * 3 + ring) % 4 == 0:
                    w.sow(u * (flat + 6) + o * ring, u, W.CLIMB)
        if z < 0:                                                 # her mother, with a flask, and everybody
            for j in range(9):
                b = -0.9 + 0.22 * j
                o = x * math.cos(b) + y * math.sin(b)
                w.part = "crew"
                person(w, u * (flat + 6) + o * 212, u, o, (C, A, B)[j % 3], W.BLUE, (2.7 if j % 2 else 0.5, 2.6), 0.92)
            drum(w, "light", u * (flat + 5) - y * 60, u * (flat + 105) - y * 60, 30, 24, 10, C, W.BLUE)
            drum(w, "light", u * (flat + 108) - y * 60, u * (flat + 206) - y * 60, 24, 19, 10, W.BLUE, C)
            drum(w, "light", u * (flat + 209) - y * 60, u * (flat + 240) - y * 60, 21, 21, 8, A)
            drum(w, "light", u * (flat + 243) - y * 60, u * (flat + 268) - y * 60, 25, 4, 8, C)
        else:
            for m in range(4):                                    # there is a tower. She will know it by the tower
                b = math.tau * (m + 0.5) / 4
                o = x * math.cos(b) + y * math.sin(b)
                pts = [u * (flat + 6 + 300 * q) + o * (92 * (1 - q) ** 2.1 + 7) for q in (0, 0.14, 0.29, 0.45, 0.62, 0.8, 1.0)]
                for g, e in zip(pts, pts[1:]):
                    v = W.unit(e - g)
                    w.part = "tower"
                    w.plate((g + e) / 2, turned(v, o), v, (15, 13, np.linalg.norm(e - g) * 0.95), C)
            for q, r in ((0.15, 62), (0.38, 34)):
                for m in range(4):
                    b = math.tau * m / 4
                    o = x * math.cos(b) + y * math.sin(b)
                    w.part = "tower"
                    w.plate(u * (flat + 6 + 300 * q) + o * r * 0.70, u, np.cross(u, o), (15, 11, r * 1.15), A)
            for j in range(8):
                b = -0.8 + 0.23 * j
                o = x * math.cos(b) + y * math.sin(b)
                w.part = "crew"
                person(w, u * (flat - 18) + o * 252, W.unit(u + o * 0.45), turned(W.unit(u + o * 0.45), o), (B, C, A)[j % 3], A, (2.6, 2.6 if j % 2 else 0.6), 0.92)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    swimmer(w)
    boat(w)
    others(w)
    countries(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="spoon")
    land.first(w, "swimmer", "crew", "pole", "foam", "jelly", "cabin", "box", "boat", "ship", "light", "tower", "cliff", "beach", "land", "sea", "core")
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
    "whole": look(UP * 900 + S2 * 640 - S1 * 120, UP * 240, 104, UP),
    "her": look(UP * 640 + S1 * 270 + S2 * -130, UP * 500 + S2 * 30, 100, UP),
    "soup": look(UP * 700 - S1 * 170 + S2 * 20, UP * 520 + S1 * 40 + S2 * 110, 100, UP),
    "there": look(spot(0.75, -30) * 640, S1 * 600 + UP * 60, 104, spot(0.9)),
    "ship": look(spot(0.72, -150) * 600, spot(0.98, 130) * 540, 104, spot(0.9)),
    "back": look(-S1 * 960 + UP * 420 - S2 * 260, -S1 * 300 + UP * 100, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Scrapyard", "cytoplasm": ("Overboard", "layers"), "sky": "Tallships"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Space", 2), ("Physalia", "Charge", 4), ("Chiton", "Mass", 4), ("Mola", "Time", 2), ("Eunice", "Time", 4))]
HIVES = []
