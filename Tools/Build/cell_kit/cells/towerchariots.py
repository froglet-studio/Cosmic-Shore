"""Two towers on wheels, dragged through the streets by everybody.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "towerchariots"
SEED = 3980
NAME = "Pull, and Do Not Stand Underneath"
DESCRIPTION = "Two chariots like towers, dragged round corners by crowds on ropes, leaning over the roofs with a man at the top."
ORIGIN = {
    "maker": "a tree, four wheels and the whole town",
    "today": "something as tall as a church, going round a corner",
    "needs": "brakes. There is a man with a wedge",
}
G0 = 456.0
H = W.frame([0.95, 0.23, 0.22], [-0.24, 0.96, 0.15])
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


FLOORS = 6


def rise(d):
    return 467 + 3 * math.sin(5 * (d @ X) + 1) + 2 * math.sin(8 * (d @ Y))


GREAT = W.unit(Z * 0.95 + X * 0.22 + Y * 0.10)
SMALL = W.unit(-Z * 0.80 - X * 0.28 + Y * 0.52)


def chariot(w, d, f, K, lean, hues):
    """There is a tree in the middle of it. Everything else is held on with cane."""
    g = np.cross(d, f)
    c = d * (rise(d) + 4)
    up = W.unit(d + g * lean)
    side = W.unit(g - up * (g @ up))
    for a in (-1, 1):                                             # wheels, solid, taller than anybody
        for b in (-1, 1):
            m = c + f * a * 78 * K + g * b * 74 * K + d * 50 * K
            for i in range(12):
                o = f * math.cos(math.tau * i / 12) + d * math.sin(math.tau * i / 12)
                w.part = "wheel"
                w.plate(m + o * 42 * K, o, np.cross(g, o), (19 * K, 15 * K, 22 * K), hues[0] if i % 2 else W.BLUE)
            for i in range(6):
                o = f * math.cos(math.tau * i / 6) + d * math.sin(math.tau * i / 6)
                w.plate(m + o * 18 * K, g, o, (18 * K, 10 * K, 28 * K), hues[1])
            q = m + g * b * 13 * K                                # each of them has an eye on it, to see the road
            w.part = "eye"
            w.plate(q, g, f, (17 * K, 7 * K, 26 * K), W.BLUE)
            w.plate(q + g * b * 6 * K, g, f, (9 * K, 6 * K, 9 * K), hues[2])
    for i in range(5):
        for b in (-1, 1):
            w.part = "beam"
            w.plate(c + d * 100 * K + f * (-104 + 52 * i) * K + g * b * 30 * K, d, f, (52 * K, 17 * K, 49 * K), hues[2] if (i + b) % 2 else W.BLUE)
    for i in range(6):                                            # and the front of it turns up, like a boot, with a face on
        t = i / 5
        w.part = "prow"
        w.plate(c + f * (140 + 74 * t) * K + d * (100 + 86 * t * t) * K, W.unit(d - f * 1.5 * t), W.unit(f + d * 1.5 * t), (44 * K * (1 - 0.35 * t), 19 * K, 31 * K), hues[0] if i % 2 else hues[2])
    m = c + d * 108 * K
    for h in range(FLOORS):
        R = (64 - 8.4 * h) * K
        z = 72 * h * K
        for i in range(4):
            e, s = ((f, side), (side, -f), (-f, -side), (-side, f))[i]
            for j in (-1, 1):
                w.part = "post"
                w.plate(m + up * (z + 33 * K) + e * R + s * j * R * 0.92, e, up, (10 * K, 10 * K, 60 * K), hues[0] if h % 2 else hues[1])
            w.part = "cloth"
            w.plate(m + up * (z + 21 * K) + e * (R + 1), e, up, (R * 1.5, 7 * K, 30 * K), hues[(h + 1) % 3] if i % 2 else W.BLUE)
            w.part = "roof"
            w.plate(m + up * (z + 67 * K) + e * (R + 9 * K), W.unit(up + e * 0.62), s, (40 * K, 7 * K, 2 * R + 26 * K), hues[2] if h % 2 else hues[0])
            for j in (-1, 0, 1):
                w.part = "bell"
                w.plate(m + up * (z + 46 * K) + e * (R + 29 * K) + s * j * R * 0.9, e, up, (9 * K, 9 * K, 13 * K), hues[1])
    t = m + up * 72 * FLOORS * K
    for h in range(3):
        w.part = "gold"
        w.plate(t + up * (6 + 22 * h) * K, f, up, ((30, 20, 9)[h] * K, (30, 20, 9)[h] * K, 21 * K), hues[2] if h != 1 else hues[0])
    return m, up, side, g


def men(w, d, f, K, lean, m, up, side, hues):
    for h in range(FLOORS):                                       # somebody on every floor, enjoying it to different degrees
        R = (64 - 8.4 * h) * K
        for i in range(2 if h < 4 else 1):
            e = (f, side)[(h + i) % 2] * (1 if (h // 2 + i) % 2 else -1)
            w.part = "people"
            person(w, m + up * (72 * h + 4) * K + e * R * 0.62, up, turned(up, e), (A, C, B)[(h + i) % 3], W.BLUE if h % 2 else A, ((2.8, 2.8), (0.5, 2.6), (1.5, 1.5), (2.9, 1.0))[(h + i) % 4], 0.52 * K)


def pull(w, d, f, K, rows, teams):
    """It takes about four hundred. It takes about four hundred at the back as well, to stop it."""
    g = np.cross(d, f)
    for way, count in ((1, rows), (-1, rows // 2)):
        for s in (-1, 0, 1) if way > 0 else (-1, 1):
            last = None
            for i in range(count + 1):
                a = (0.42 * K + 0.108 * i) * way
                e = W.unit(d * math.cos(a) + f * math.sin(a) + g * s * (0.13 + 0.011 * i))
                q = e * (rise(e) + 62)
                if i == 0:
                    last = d * (rise(d) + 100 * K) + f * way * 120 * K + g * s * 26 * K
                w.part = "rope"
                bar(w, last, q, 1, 9, C if way > 0 else B)
                last = q
                if i:
                    for t in (-1, 1):
                        p = W.unit(e + g * t * 0.052)
                        v = turned(p, f * way if way > 0 else f)
                        back = W.unit(p + v * (0.42 if way > 0 else -0.42))
                        w.part = "people"
                        person(w, p * (rise(p) + 4), back, turned(back, v if way < 0 else v), teams[(i + (t > 0) + s) % len(teams)], (A, C, B, W.BLUE)[(i + s) % 4], (1.4, 1.4), 0.82)


def great(w):
    f = turned(GREAT, X + Y * 0.3)
    hues = (C, A, B)
    m, up, side, g = chariot(w, GREAT, f, 1.0, 0.10, hues)
    men(w, GREAT, f, 1.0, 0.10, m, up, side, hues)


def small(w):
    """That is the other one. They have never got on."""
    f = turned(SMALL, Y - Z * 0.2)
    hues = (B, C, A)
    m, up, side, g = chariot(w, SMALL, f, 0.72, -0.20, hues)
    men(w, SMALL, f, 0.72, -0.20, m, up, side, hues)


def pulling(w):
    pull(w, GREAT, turned(GREAT, X + Y * 0.3), 1.0, 8, (A, B, W.BLUE))
    pull(w, SMALL, turned(SMALL, Y - Z * 0.2), 0.8, 5, (C, W.BLUE, A))


def houses(w):
    """Everybody is on the roof. It has taken the corner off that one twice."""
    fg, fs = turned(GREAT, X + Y * 0.3), turned(SMALL, Y - Z * 0.2)
    gg, gs = np.cross(GREAT, fg), np.cross(SMALL, fs)
    k = 0
    for i, d in enumerate(W.fibonacci(150)):
        if (abs(d @ gg) < 0.36 and (d @ fg > -0.72) and d @ GREAT > -0.55) or (abs(d @ gs) < 0.30 and d @ SMALL > 0.05) or d @ GREAT > 0.83:
            continue
        k += 1
        if k % 5 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[k // 5 % 3])
            continue
        x = turned(d, X * math.sin(1.7 * k) + Y * math.cos(1.7 * k) + Z * 0.2)
        y = np.cross(d, x)
        c = d * (rise(d) + 3)
        n = 1 + (k * 7) % 3
        for h in range(n):
            for s in (-1, 1):
                w.part = "brick"
                w.plate(c + d * (24 + 50 * h) + x * s * 33, x, d, (62, 9, 46), (C, B)[k % 2] if h % 2 == 0 else W.BLUE)
                w.plate(c + d * (24 + 50 * h) + y * s * 33, y, d, (54, 9, 46), (C, B)[k % 2])
                w.part = "shutter"
                w.plate(c + d * (27 + 50 * h) + y * s * 40, y, d, (20, 5, 26), A)
        for s in (-1, 1):
            w.part = "tiles"
            w.plate(c + d * (50 * n + 13) + x * s * 21, W.unit(d + x * s * 0.42), y, (50, 8, 88), B if k % 2 else C)
        if k % 2:
            w.part = "people"
            person(w, c + d * (50 * n + 27), d, x, (A, W.BLUE, C)[k // 2 % 3], C if k // 2 % 3 != 2 else A, ((2.8, 2.8), (2.9, 1.2), (0.6, 2.8))[k // 2 % 3], 0.66)


def wedge(w):
    """And that is the brake. His name is on the front of the paper most years."""
    f = turned(GREAT, X + Y * 0.3)
    g = np.cross(GREAT, f)
    d = W.unit(GREAT * 470 + f * 132 + g * 148)
    c = d * (rise(d) + 4)
    w.part = "people"
    person(w, c, W.unit(d + f * 0.25), turned(W.unit(d + f * 0.25), -f - g * 0.4), C, W.BLUE, (1.3, 1.3), 0.95)
    w.part = "wedge"
    w.plate(c - g * 60 - f * 4 + d * 14, W.unit(d + f * 0.5), g, (52, 22, 48), A)
    w.plate(c - g * 26 + d * 40, d, g, (8, 8, 54), B)


def floor(w):
    fg, fs = turned(GREAT, X + Y * 0.3), turned(SMALL, Y - Z * 0.2)
    gg, gs = np.cross(GREAT, fg), np.cross(SMALL, fs)

    def paint(d, i, h):
        if (abs(d @ gg) < 0.31 and d @ GREAT > -0.55) or (abs(d @ gs) < 0.26 and d @ SMALL > 0.05):
            return ("street", W.BLUE if i % 3 else A, False, 0)
        return ("yard", B if (i // 2 + h) % 2 else W.BLUE, False, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    great(w)
    small(w)
    wedge(w)
    pulling(w)
    houses(w)
    floor(w)
    core(w)
    air.fill(w, "drum", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "people", "wedge", "eye", "bell", "gold", "wheel", "prow", "beam", "post", "cloth", "roof", "rope", "shutter", "tiles", "brick", "street", "yard", "core")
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
    "whole": look(Z * 900 + X * 660 - Y * 560, Z * 640, 106, Z),
    "front": look(GREAT * 590 + turned(GREAT, X + Y * 0.3) * 430 + Y * 60, GREAT * 740, 106, Z),
    "up": look(GREAT * 530 - turned(GREAT, X + Y * 0.3) * 190 + Y * 230, GREAT * 840, 108, Z),
    "ropes": look(X * 760 + Z * 330 + Y * 160, X * 420 + Z * 480, 104, Z),
    "other": look(SMALL * 800 + X * 420 + Y * 200, SMALL * 640, 104, SMALL),
    "far": look(-X * 900 - Y * 300 + Z * 420, Z * 260, 108, Z),
}
PARTS = {"nucleus": "Village", "membrane": "Dragonsiege", "cytoplasm": ("Cartload", "streams"), "sky": "Errantry"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Earwig", "Charge", 4), ("WeaverBird", "Mass", 4), ("Dryocopus", "Space", 4), ("Dachshund", "Charge", 4))]
HIVES = []
