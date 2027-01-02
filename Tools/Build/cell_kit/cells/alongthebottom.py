"""A ship letting one long telephone cable down on to the bottom of the sea, over all the hills that nobody knew were there.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alongthebottom"
SEED = 3940
NAME = "Hello, Can You Hear Me Over There"
DESCRIPTION = "It is as thick as a wrist and as long as a sea. They wound it up in the ship, round and round and round, and it took a month, and men walked in a circle on it in their socks. Now it is going out of the back. It goes down and down, and it is two hours before it gets to the mud. There are mountains down there. It has got to go over them and not hang, and you must not stop. The first one broke. The second one broke. They went back with a hook on a rope and felt about for a week, in the dark, two miles down, and they found it. Then a man sat with one end, in a hut, and a queen said good morning, and it took sixteen hours. There is a fish that has a look at it and goes on. You can hear everybody in there. They are mostly saying, what."
ORIGIN = {
    "maker": "somebody a long way away",
    "today": "a very long hello",
    "needs": "someone to say pardon",
}
G0 = 456.0
H = W.frame([0.11, 0.98, 0.14], [0.98, -0.12, 0.14])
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


TOP = 1000.0
START, END = 0.42, 3.75


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def along(t):
    """Round the bottom, from under the ship to a hut on the other side."""
    d = Y * math.cos(t) + X * math.sin(t)
    return d, X * math.cos(t) - Y * math.sin(t)


ISLE = along(END)[0]


def rise(d):
    """All the hills that nobody knew were there."""
    x, y, z = d @ X, d @ Y, d @ Z
    h = 490 + 34 * math.sin(4.1 * x + 1.2) * math.sin(3.7 * y) + 26 * math.sin(6.3 * y + 2 * z) * math.cos(4.4 * z)
    r = abs(math.sin(2.6 * math.atan2(x, y) + 0.8 * math.sin(3 * z)))
    return max(470.0, h + 88 * (1 - r) ** 2 * smooth(0.95, 0.5, abs(z)))


def line(w):
    n = 74
    pts = []
    for i in range(11):                                           # two hours, before it gets to the mud
        q = i / 10
        d = W.unit(along(0.20 + (START - 0.20) * q ** 1.7)[0])
        pts.append(d * (TOP - 6 + (rise(along(START)[0]) + 9 - TOP) * q ** 0.9))
    for i in range(1, n + 1):
        d = along(START + (END - 0.24 - START) * i / n)[0]
        d = W.unit(d + Z * 0.035 * math.sin(0.5 * i))
        near = max(rise(W.unit(d + v)) for v in (Z * 0, along(START)[1] * 0.05, -along(START)[1] * 0.05))
        pts.append(d * (near + 12))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        w.part = "cable"
        m = W.unit((a + b) / 2)
        w.plate((a + b) / 2, W.unit(m - v * (m @ v)), v, (19, 19, np.linalg.norm(b - a) * 0.93), C if i % 6 else A)
    for t, z in ((1.25, 0.42), (2.35, -0.40)):                    # the first one broke, and the second one broke
        for side in (-1, 1):
            p = None
            for k in range(8):
                d = W.unit(along(t + side * (0.07 + 0.075 * k))[0] + Z * z + Z * 0.05 * math.sin(k))
                c = d * (rise(d) + 11 + (26 if k == 0 else 0))
                if p is not None:
                    w.part = "old"
                    w.plate((p + c) / 2, W.unit(p + c), W.unit(c - p), (13, 13, np.linalg.norm(c - p) * 0.93), B)
                p = c
    d = W.unit(along(1.25)[0] + Z * 0.42)                         # a hook on a rope, feeling about in the dark
    c = d * (rise(d) + 48)
    f = along(1.25)[1]
    w.part = "hook"
    for j in range(4):
        a = math.tau * j / 4
        o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
        w.plate(c + o * 17, np.cross(d, o), W.unit(o - d * 0.3), (10, 10, 32), A)
        w.plate(c + o * 36 + d * 12, np.cross(d, o), W.unit(d + o * 0.2), (9, 9, 26), A)
    for h in range(9):
        w.part = "rope"
        w.plate(c + d * (24 + 38 * h), f, d, (7, 7, 35), W.BLUE)


def ship(w):
    """They walked round and round on it in their socks."""
    f, u = X, Y
    s = np.cross(u, f)
    c = Y * (TOP - 18)
    P = lambda x, y, z: c - f * x + u * y + s * z
    beam = (40, 58, 64, 64, 60, 42, 18)
    for i in range(6):
        x0, x1 = -180 + 60 * i, -120 + 60 * i
        b0, b1 = beam[i], beam[i + 1]
        for z in (-1, 1):
            for h in range(2):
                a, b = P(x0, 14 + 32 * h, z * (b0 - 12 * (1 - h))), P(x1, 14 + 32 * h, z * (b1 - 12 * (1 - h)))
                v = W.unit(b - a)
                w.part = "hull"
                w.plate((a + b) / 2, W.unit(np.cross(v, u) * (1 if np.cross(v, u) @ (s * z) > 0 else -1) - u * 0.25), v, (31, 9, np.linalg.norm(b - a) * 0.97), C if h else B)
        if i != 2 and i != 3:
            w.part = "deck"
            w.plate(P((x0 + x1) / 2, 60, 0), u, f, ((b0 + b1) * 0.9, 8, 56), W.BLUE)
    w.part = "hull"
    w.plate(P(-184, 32, 0), f, s, (60, 9, 76), C)
    for k in range(3):                                            # wound up, round and round and round
        for j in range(12 - 3 * k):
            a = math.tau * j / (12 - 3 * k)
            o = f * math.cos(a) + s * math.sin(a)
            r = 48 - 15 * k
            for h in range(2):
                w.part = "coil"
                w.plate(P(0, 34 + 16 * h, 0) + o * r, u, np.cross(u, o), (13, 14, math.tau * (r - 6) / (12 - 3 * k) * 0.94), C if (k + h) % 2 else A)
    for j in range(10):                                           # and out of the back
        a = math.tau * j / 10
        o = f * math.cos(a) + u * math.sin(a)
        w.part = "wheel"
        w.plate(P(-196, 70, 0) + o * 30, o, s, (17, 8, 26), A)
    for z in (-1, 1):
        w.plate(P(-180, 56, z * 20), s, f, (16, 8, 62), B)
    for h in range(2):
        for z in (-1, 1):
            w.part = "bridge"
            w.plate(P(96, 78 + 28 * h, z * 27), s, f, (26, 7, 50), W.BLUE if h else A)
            w.plate(P(96 + z * 27, 78 + 28 * h, 0), f, s, (26, 7, 48), W.BLUE if h else A)
    w.plate(P(96, 124, 0), u, f, (66, 7, 66), C)
    for j in range(7):
        a = math.tau * j / 7
        o = f * math.cos(a) + s * math.sin(a)
        for h in range(2):
            w.part = "funnel"
            w.plate(P(56, 84 + 38 * h, 0) + o * 13, o, u, (12, 6, 36), C if h else B)
    w.part = "people"
    for x, z in ((-120, 24), (-120, -24), (140, 0)):
        person(w, P(x, 65, z), u, s if z else -f, (A, B, C)[z % 3], W.BLUE, (2.0, 0.7), 0.55)


def surface(w):
    """The top of it, only just round the ship and the island, so that you can see down."""
    for c, R, hole in ((Y, 0.40, 0.0), (ISLE, 0.42, 0.17)):
        x, y = W.tangent_pair(c)
        for k in range(5):
            t = 0.10 + hole + 0.062 * k
            if t > R:
                break
            n = round(math.tau * math.sin(t) * TOP / 88)
            for i in range(n):
                a = math.tau * (i + 0.5 * (k % 2)) / n
                o = x * math.cos(a) + y * math.sin(a)
                d = W.unit(c * math.cos(t) + o * math.sin(t))
                if c is Y and abs(d @ Z) * TOP < 92 and abs(d @ X) * TOP < 236:
                    continue
                w.part = "wave"
                w.plate(d * (TOP + 5 * math.sin(3 * a + k)), W.unit(d + o * 0.18 * (-1) ** i), np.cross(c, o), (28, 7, 70), A if (i + k) % 3 else W.BLUE)


def island(w):
    """A man, in a hut. What, he says."""
    x, y = W.tangent_pair(ISLE)
    rows = 13
    base = 486.0
    for h in range(rows):
        q0, q1 = h / rows, (h + 1) / rows
        R = lambda q: 206 * (1 - q) ** 0.75 + 88
        a0, a1 = R(q0), R(q1)
        y0, y1 = base - 40 + (TOP + 14 - base + 40) * q0, base - 40 + (TOP + 14 - base + 40) * q1
        n = max(9, round(math.tau * (a0 + a1) / 2 / 62))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = x * math.cos(a) + y * math.sin(a)
            r = (a0 + a1) / 2 * (1 + 0.09 * math.sin(3 * a + 0.4 * h))
            v = W.unit(ISLE * (y1 - y0) - o * (a0 - a1))
            m = np.cross(np.cross(ISLE, o), v)
            m = m if m @ o > 0 else -m
            w.part = "rock"
            w.plate(ISLE * (y0 + y1) / 2 + o * r, m, v, (math.tau * r / n * 0.95, 14, np.linalg.norm(ISLE * (y1 - y0) - o * (a0 - a1)) * 0.94), (B, W.BLUE, B, A)[h % 4])
            if h in (3, 7, 10) and i % 3 == 0:
                w.sow(ISLE * (y0 + y1) / 2 + o * (r + 9), m, (W.LEDGE, W.CLIMB)[i // 3 % 2])
    for r, m in ((22, 5), (62, 11)):
        for i in range(m):
            a = math.tau * i / m
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "grass"
            w.plate(ISLE * (TOP + 16) + o * r, ISLE, np.cross(ISLE, o), (38, 11, math.tau * r / m * 0.93), B)
    cottage(w, ISLE * (TOP + 23), ISLE, x, 0.8, C, A)
    w.part = "people"
    person(w, ISLE * (TOP + 23) + y * 56, ISLE, y, A, C, (2.4, 0.5), 0.8)
    round_tree(w, ISLE * (TOP + 23) - y * 58, ISLE, 0.55, A)


def deep(w):
    def paint(d, i, h):
        if d @ ISLE > 0.90:
            return None
        r = rise(d)
        return ("mountain" if r > 540 else "mud", C if r > 556 else B if r > 516 else (A if (i + h) % 3 == 0 else W.BLUE), (i + 2 * h) % 6 == 0, 0)
    ground(w, rise, 34, paint)
    for i in range(13):                                           # somebody has a look at it, and goes on
        t = START + 0.28 + 0.22 * i
        d, g = along(t)
        d = W.unit(d + Z * (0.11 if i % 2 else -0.12))
        g = W.unit(g - d * (g @ d)) * (1 if i % 3 else -1)
        s = np.cross(d, g)
        c = d * (rise(d) + 66 + 12 * (i % 3))
        K = 1.0 + 0.5 * ((i * 0.618) % 1)
        w.part = "fish"
        for z in (-1, 1):
            for x, b in ((16, 32), (-10, 27), (-33, 15)):
                w.plate(c + (g * x + s * z * b * 0.25) * K, W.unit(s * z + g * 0.15), g, (b * K, 6 * K, 23 * K), (C, A, B)[i % 3])
            w.plate(c + (-g * 54 + d * z * 10) * K, s, W.unit(-g + d * z * 0.8), (12 * K, 5 * K, 24 * K), (C, A, B)[i % 3])
        w.plate(c + (g * 22 + d * 28) * K, s, W.unit(g + d * 0.7), (4 * K, 4 * K, 26 * K), W.BLUE)
        w.part = "light"                                          # they bring their own
        w.plate(c + (g * 36 + d * 38) * K, g, d, (10 * K, 10 * K, 10 * K), C if i % 3 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    line(w)
    ship(w)
    island(w)
    deep(w)
    surface(w)
    core(w)
    air.fill(w, "fish", "shoal", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="anchor")
    land.first(w, "people", "light", "hook", "rope", "cable", "old", "fish", "coil", "wheel", "funnel", "bridge", "deck", "hull", "house", "roof", "trunk", "leaf", "wave", "rock", "grass", "mountain", "mud", "core")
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
    "whole": look(along(0.75)[0] * 1060 + Z * 420, along(0.6)[0] * 520, 106, Y),
    "ship": look(Y * 1090 + X * 330 + Z * 230, Y * 1010 + X * 30, 104, Y),
    "down": look(along(0.62)[0] * 760 + Z * 90, along(0.30)[0] * 820, 108, along(0.6)[0]),
    "bottom": look(along(1.5)[0] * 640 + Z * 70, along(1.95)[0] * 540, 108, along(1.7)[0]),
    "hook": look(W.unit(along(1.0)[0] + Z * 0.55) * 720, W.unit(along(1.25)[0] + Z * 0.42) * 580, 104, along(1.2)[0]),
    "far": look(along(END + 0.5)[0] * 1080 + Z * 260, ISLE * 760, 106, ISLE),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Captainsbeard", "cytoplasm": ("Moorings", "layers"), "sky": "Leaningonit"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Charge", 2), ("Mola", "Mass", 2), ("Chimaera", "Space", 4), ("Torpedo", "Time", 4), ("Firefish", "Charge", 4))]
HIVES = []
