"""Giant concrete arrows across a desert, each with a light on a tower, and a small plane full of letters finding its way by them at night.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "followthearrows"
SEED = 4170
NAME = "Follow the Arrows and Hope"
DESCRIPTION = "There is no radio, and no map that is any good, and it is dark. So they have put a concrete arrow on the ground every ten miles, all the way across the country, seventy feet long and painted yellow, and a tower with a light on it that goes round. Each arrow points to the next one. You are sitting in the open, on top of the post, in two pairs of trousers. If there is fog you come down in a field and take the letters on by train. Fly low from one arrow to the next, over the mountains, until you see the town."
ORIGIN = {
    "maker": "a very wide country with nothing in the middle of it",
    "today": "concrete, yellow paint, and a sack of letters",
    "needs": "somebody to leave the light on",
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
N = 11


def arrows(w):
    for k in range(N):
        b = LEAD + math.tau * k / N
        y = 0.05 * math.sin(3 * k)
        d = at(b, y)
        f = turned(d, at(b + math.tau / N, 0.05 * math.sin(3 * (k + 1))) - d)
        s = np.cross(d, f)
        for i in range(6):                                        # seventy feet of it, and it is yellow
            q = W.unit(d * R + f * (i - 4) * 31)
            w.part = "arrow"
            w.plate(q * (R + 9), q, f, (46, 13, 30), C)
        for h in range(4):
            n = 4 - h
            for j in range(n):
                q = W.unit(d * R + f * (71 + 27 * h) + s * (j - (n - 1) / 2) * 34)
                w.part = "arrow"
                w.plate(q * (R + 9), q, f, (33, 13, 26), C)
        t = W.unit(d * R - f * 20 + s * 88)                       # a tower, and the light goes round
        g = turned(t, f)
        e = np.cross(t, g)
        for h in range(6):
            r = 24 - 2.6 * h
            for a, z in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                w.part = "tower"
                w.plate(t * (R + 22 + 40 * h) + (g * a + e * z) * r, g, W.unit(t * 40 - (g * a + e * z) * 2.6), (6, 6, 39), W.BLUE)
            for z in (-1, 1):
                w.plate(t * (R + 22 + 40 * h) + e * z * r, e, W.unit(t * 40 + g * 1.7 * r * (-1) ** h), (5, 5, 48), B)
        top = t * (R + 266)
        w.part = "lamp"
        w.plate(top, t, g, (30, 26, 30), A)
        w.plate(top + t * 20, t, g, (40, 7, 40), C)
        v = W.unit(f * math.cos(0.9 * k) + s * math.sin(0.9 * k) + d * 0.06)
        e1 = turned(v, t)
        e2 = np.cross(v, e1)
        for m in (1, -1):
            for i in range(5):
                for j in range(5):
                    q = math.tau * j / 5
                    o = e1 * math.cos(q) + e2 * math.sin(q)
                    w.part = "beam"
                    w.plate(top + v * m * (44 + 36 * i) + o * (10 + 8 * i), o, W.unit(v * m + o * 0.22), (5, 4, 32), A)
        c = W.unit(d * R - f * 60 - s * 92)                       # and a hut, with the number on the roof
        g = turned(c, f)
        e = np.cross(c, g)
        for m in (-1, 1):
            w.part = "hut"
            w.plate(c * (R + 18) + g * m * 26, g, e, (34, 7, 44), W.BLUE)
            w.plate(c * (R + 18) + e * m * 24, e, g, (34, 7, 46), W.BLUE)
            w.plate(c * (R + 44) + e * m * 15, W.unit(c + e * m * 0.8), g, (38, 6, 64), B)


def biplane(w, c, u, f, K, col, trim):
    s = np.cross(u, f)
    w.part = "plane"
    for i in range(5):
        r = (13, 17, 20, 19, 9)[4 - i] if False else (9, 14, 18, 20, 19)[i]
        for j in range(6):
            g = math.tau * (j + 0.5) / 6
            o = s * math.cos(g) + u * math.sin(g)
            if i == 2 and math.sin(g) > 0.8:
                continue
            w.plate(c + (f * (i * 34 - 92) + o * r) * K, o, f, (r * 1.02 * K, 6, 32 * K), col)
    for m in (-1, 1):
        for h in (0, 1):
            for i in range(4):
                w.part = "wing"
                w.plate(c + (f * (34 + 9 * h) + u * (62 * h - 17) + s * m * (20 + 38 * i)) * K, u, s, (45 * K, 6, 36 * K), trim if i % 2 else col)
        for i in (1, 3):
            w.part = "strut"
            w.plate(c + (f * 38 + u * 14 + s * m * (14 + 38 * i)) * K, s, u, (6, 6, 52 * K), W.BLUE)
        w.part = "wing"
        w.plate(c + (f * -98 + u * 6 + s * m * 24) * K, u, s, (30 * K, 6, 42 * K), trim)
        w.part = "wheel"
        w.plate(c + (f * 42 - u * 52 + s * m * 27) * K, s, f, (24 * K, 8, 24 * K), B)
        w.plate(c + (f * 42 - u * 34 + s * m * 19) * K, f, W.unit(u - s * m * 0.4), (6, 6, 30 * K), W.BLUE)
    w.part = "wing"
    w.plate(c + (f * -100 + u * 26) * K, s, W.unit(u - f * 0.4), (32 * K, 6, 38 * K), C if col is not C else A)
    w.part = "pilot"                                              # two pairs of trousers
    w.plate(c + (f * -28 + u * 26) * K, f, u, (20 * K, 17 * K, 26 * K), C if col is not C else B)
    w.plate(c + (f * -28 + u * 47) * K, f, u, (17 * K, 17 * K, 17 * K), W.BLUE)
    w.plate(c + (f * -50 + u * 45) * K, W.unit(u + f * 0.2), f, (9 * K, 4, 34 * K), A if col is not A else C)
    w.part = "sack"
    w.plate(c + (f * 8 + u * 24) * K, u, f, (28 * K, 20 * K, 32 * K), W.BLUE)
    w.part = "strut"
    for j in range(3):
        g = math.tau * j / 3 + 0.4
        o = s * math.cos(g) + u * math.sin(g)
        w.plate(c + (f * 68 + o * 23) * K, f, o, (9 * K, 5, 36 * K), W.BLUE)


def planes(w):
    b = LEAD - 0.17
    d = at(b, 0.02)
    f = turned(d, at(b + 0.1, 0.02) - d)
    biplane(w, d * (R + 178), W.unit(d + 0.18 * UP), f, 1.35, A, W.BLUE)
    b = LEAD + 2.62                                               # that was fog
    d = at(b, 0.30)
    f = turned(d, at(b + 0.1, 0.36) - d)
    biplane(w, d * (R + 66), W.unit(d - f * 0.12), W.unit(f - d * 0.12), 1.15, B, C)


def country(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.52 or any(e @ v > math.cos(0.36) for v in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        r = 92.0
        for h in range(3 + n % 3):                                # flat on the top, and striped
            r = 92 - 13 * h
            m = round(math.tau * r / 50)
            for j in range(m):
                g = math.tau * (j + 0.5 * h) / m
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "mesa"
                w.plate(c + e * (19 + 38 * h) + o * r, W.unit(o + e * 0.3), W.unit(np.cross(e, o)), (39, 11, math.tau * r / m * 0.94), (C, B, C, W.BLUE, C)[h])
        for j in range(4):
            w.part = "mesa"
            g = math.tau * j / 4
            w.plate(c + e * (38 * (3 + n % 3) + 1) + (f * math.cos(g) + s * math.sin(g)) * r * 0.5, e, f, (r * 0.66, 9, r * 0.66), W.BLUE)
    for k in range(80):
        b = math.tau * k * 0.618
        y = (0.24 + 0.17 * ((k * 0.37) % 1.0)) * (-1) ** k
        d = at(b, y)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "cactus"
        w.plate(d * (R + 27), f, d, (13, 13, 54), A)
        w.plate(d * (R + 32) + s * 14, d, s, (9, 9, 17), A)
        w.plate(d * (R + 45) + s * 23, f, d, (9, 9, 26), A)

    def paint(e, i, h):
        q = abs(lat(e))
        return ("sand", W.BLUE if q < 0.34 and (i + h) % 5 else (B, W.BLUE, B, A)[(i // 2 + h) % 4] if q > 0.34 else B, q > 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    planes(w)
    arrows(w)
    country(w)
    core(w)
    air.fill(w, "lamp", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="letter")
    land.first(w, "pilot", "sack", "strut", "wheel", "wing", "plane", "lamp", "beam", "tower", "hut", "arrow", "cactus", "mesa", "sand", "core")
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
    "whole": look(at(LEAD - 0.55, 0.66, 1130), at(LEAD, 0.0, 560), 104, at(LEAD)),
    "behind": look(at(LEAD - 0.80, 0.03, 735), at(LEAD + 0.1, 0.0, 560), 104, at(LEAD - 0.4)),
    "arrow": look(at(LEAD + 0.62, 0.0, 620), at(LEAD + 1.25, 0.03, 480), 104, at(LEAD + 0.9)),
    "wing": look(at(LEAD + 0.12, 0.26, 740), at(LEAD - 0.2, 0.0, 635), 104, at(LEAD)),
    "lamp": look(at(LEAD + 1.70, 0.40, 800), at(LEAD + 1.75, 0.12, 690), 104, at(LEAD + 1.7, 0.2)),
    "far": look(at(LEAD + 2.7, -0.70, 1150), at(LEAD + 2.5, 0.0, 480), 104, at(LEAD + 2.6)),
}
PARTS = {"nucleus": "Signposts", "membrane": "Lasttoleave", "cytoplasm": ("Volley", "streams"), "sky": "Couldifitried"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Hedgehog", "Mass", 2), ("Heloderma", "Space", 4), ("Solifuge", "Charge", 4), ("Watusi", "Charge", 2))]
HIVES = []
