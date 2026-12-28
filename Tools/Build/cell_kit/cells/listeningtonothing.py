"""A radio dish as wide as a valley, with a cabin hung over it on three wires, listening for anybody at all.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "listeningtonothing"
SEED = 3932
NAME = "Hello, Is Anybody There"
DESCRIPTION = "They looked for a hole that was already round, and then they put a lid in it. It is a bowl as wide as thirty football pitches, and you could have your breakfast in it every day for ever and not use all of it. It does not move. The world turns round and points it at things. That little house in the middle is hanging on wires, and it goes along very slowly to where the sound comes out. Once a year somebody has to walk about on the bowl in special shoes like dinner plates. It can hear a telephone on another planet. Nobody there has got one. Fifty years ago they sent a message, to say who we are and how many arms, and it has got twenty five thousand years to go. A lady listens every night with her feet on the desk. There was a noise once. It was the microwave."
ORIGIN = {
    "maker": "a hole that was already round",
    "today": "an ear as wide as a valley",
    "needs": "somebody to say something",
}
G0 = 456.0
H = W.frame([0.13, 0.97, 0.19], [0.97, -0.10, -0.20])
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


CENTRE, BEND = 1112.0, 604.0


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


def dish(r):
    return CENTRE - math.sqrt(BEND ** 2 - r * r)


def bowl(w):
    """Thirty-eight thousand panels, or it feels like it."""
    for k in range(10):
        r0, r1 = 22 + 42 * k, 22 + 42 * (k + 1)
        r = (r0 + r1) / 2
        n = max(6, round(math.tau * r / 46))
        for i in range(n):
            e, s = frame(math.tau * (i + 0.5 * (k % 2)) / n)
            v = W.unit(e * (r1 - r0) + Y * (dish(r1) - dish(r0)))
            m = np.cross(v, s)
            m = m if m @ Y > 0 else -m
            w.part = "panel"
            w.plate(e * r + Y * dish(r), m, v, (math.tau * r0 / n * 0.97 if k else 26, 9, math.hypot(r1 - r0, dish(r1) - dish(r0)) * 0.95), (A, W.BLUE, A, W.BLUE, A, C, A, W.BLUE, A, W.BLUE)[k])
    for i in range(48):
        e, s = frame(math.tau * (i + 0.5) / 48)
        w.part = "rim"
        w.plate(e * 456 + Y * (dish(442) + 8), W.unit(e + Y * 0.4), s, (44, 12, 57), C if i % 4 else B)
        if i % 2 == 0:                                            # what holds it up, out of the leaves
            for r in (452, 300):
                e, s = frame(math.tau * i / 48 + (0.06 if r == 300 else 0))
                y0, y1 = math.sqrt(max(0, 480 ** 2 - r * r)) if r < 470 else 100, dish(min(r, 440)) - 14
                w.part = "post"
                w.plate(e * r + Y * (y0 + y1) / 2, e, Y, (11, 11, (y1 - y0) * 0.95), B)
    for i in range(20):
        e, s = frame(math.tau * (i + 0.5) / 20)
        w.sow(e * 482 + Y * 690, e, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def towers(w):
    """Three, and a house in the middle that hangs on them."""
    T = Y * 866
    for k in range(3):
        e, s = frame(math.tau * k / 3 + 0.5)
        base, top = e * 512 + Y * 40, e * 500 + Y * 930
        n = 12
        for h in range(n):
            c = base + (top - base) * (h + 0.5) / n
            b = 34 - 16 * h / n
            L = np.linalg.norm(top - base) / n
            for x, z in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                w.part = "tower"
                w.plate(c + e * x * b + s * z * b, e, Y, (12, 12, L * 0.96), C if h % 2 else B)
            w.plate(c + Y * L * 0.48, Y, e, (b * 1.7, 8, b * 1.7), W.BLUE)
        w.plate(top + Y * 14, Y, e, (52, 18, 52), C)
        for z in (-1, 1):                                         # wire, and more wire down the back
            for a, b, m, g in ((top + s * z * 16, T + e * 128 + s * z * 30, 7, 9), (top + s * z * 16, e * 700 + s * z * 170 - Y * 40, 8, 9)):
                w.part = "wire"
                for h in range(m):
                    p, q = (h + 0.06) / m, (h + 0.94) / m
                    P = lambda t: a + (b - a) * t - Y * 60 * t * (1 - t)
                    w.plate((P(p) + P(q)) / 2, W.unit(np.cross(b - a, s)), W.unit(P(q) - P(p)), (g, 6, np.linalg.norm(P(q) - P(p))), W.BLUE if h % 2 else C)
    for k in range(3):                                            # the platform
        a, b = frame(math.tau * k / 3 + 0.5)[0] * 128, frame(math.tau * (k + 1) / 3 + 0.5)[0] * 128
        v = W.unit(b - a)
        for y in (-13, 13):
            w.part = "platform"
            w.plate(T + (a + b) / 2 + Y * y, W.unit(a + b), v, (10, 10, np.linalg.norm(b - a) * 0.93), B)
        for h in range(5):
            w.plate(T + a + (b - a) * (h + 0.5) / 5, W.unit(a + b), W.unit(v + Y * (0.8 if h % 2 else -0.8)), (7, 7, 34), C)
    for i in range(16):                                           # a track that goes round
        e, s = frame(math.tau * i / 16)
        w.part = "platform"
        w.plate(T - Y * 27 + e * 52, Y, s, (15, 9, 19), W.BLUE)
    e, s = frame(1.1)
    for h in range(15):                                           # and the bow that it slides along
        a = -1.0 + 2.0 * h / 14
        c = T - Y * 40 + e * 132 * math.sin(a) + Y * (92 - 132 * math.cos(a)) * 1.0
        v = W.unit(e * math.cos(a) + Y * math.sin(a))
        w.part = "bow"
        for z in (-1, 1):
            w.plate(c + s * z * 15, W.unit(np.cross(v, s)), v, (9, 13, 17), C)
    a = 0.42
    c = T - Y * 40 + e * 132 * math.sin(a) + Y * (92 - 132 * math.cos(a)) - Y * 42
    for h in range(3):
        for j in range(8):
            o, t = frame(math.tau * j / 8)
            r = (31, 34, 20)[h]
            w.part = "cabin"
            w.plate(c + o * r + Y * (6 - 23 * h), W.unit(o - Y * (0, 0.2, 1.1)[h]), t, (22, 7, math.tau * r / 8 * 0.95), A if h % 2 else W.BLUE)


def visitors(w):
    e, s = frame(2.6)
    for r, z in ((210, 0), (330, 60)):                            # special shoes, like dinner plates
        c = e * r + s * z
        q = math.hypot(r, z)
        u = W.unit(Y * CENTRE - c - Y * dish(q))
        g = c + Y * dish(q) + u * 9
        f = W.unit(s - u * (s @ u))
        for t in (-1, 1):
            w.part = "shoe"
            w.plate(g + np.cross(u, f) * t * 16 + f * 9 * t, u, f, (29, 5, 29), C)
        w.part = "people"
        person(w, g + u * 4, u, f, B, C, (1.7, 0.5), 0.85)
    d = dirn(0.3, -0.12)                                          # a lady with her feet on the desk
    f = frame(0.3)[1]
    f = W.unit(f - d * (f @ d))
    s = np.cross(d, f)
    c = d * 500
    w.part = "office"
    w.plate(c + d * 4, d, f, (190, 9, 230), W.BLUE)
    for z in (-1, 1):
        w.plate(c + s * z * 95 + d * 58, s, f, (100, 8, 226), C if z > 0 else W.BLUE) if z > 0 else None
        w.plate(c + f * z * 114 + d * 58, f, s, (100, 8, 178), C)
    w.plate(c + d * 116, d, f, (206, 9, 246), B)
    w.part = "desk"
    w.plate(c + d * 40 - s * 34, d, f, (46, 7, 130), B)
    for x in (-40, 0, 40):
        w.plate(c + d * 62 - s * 20 + f * x, s, f, (30, 7, 34), A)
    w.part = "people"
    person(w, c + d * 8 - s * 78, d, s, A, W.BLUE, (1.5, 1.5), 0.85)
    w.part = "microwave"
    w.plate(c + d * 58 + f * 88 + s * 40, s, f, (28, 26, 42), C)
    w.plate(c + d * 24 + f * 88 + s * 40, s, d, (30, 30, 38), W.BLUE)


def rise(d):
    if d @ Y > 0.55:
        return 478.0
    b = 0
    for p, h in HILLS:
        t = math.acos(max(-1, min(1, float(d @ p)))) * 490 / 88
        if t < 1.35:
            b = max(b, h * (1 - (t / 1.35) ** 2.6))
    return 474 + b


HILLS = [(W.unit(X * v[0] + Y * v[1] + Z * v[2]), 60 + 74 * ((i * 0.618) % 1)) for i, v in enumerate(W.fibonacci(30)) if v[1] < 0.30 and W.unit(np.array(v)) @ np.array([math.cos(0.3), -0.1, math.sin(0.3)]) < 0.86]


def forest(w):
    """Hills like eggs in a box, and a frog that is louder than anything."""
    ground(w, rise, 34, lambda d, i, h: ("floor", W.BLUE, False, 0) if d @ Y > 0.55 else ("hill", B if rise(d) > 505 else (A if (i + h) % 2 else W.BLUE), (i + 2 * h) % 9 == 0, 0))
    for i, (p, h) in enumerate(HILLS):
        round_tree(w, p * (rise(p) + 7), p, 0.95 + 0.3 * ((i * 0.38) % 1), (A, C, A)[i % 3])
        x, y = W.tangent_pair(p)
        for j in range(2):
            a = 2.4 * i + 3 * j
            d = W.unit(p * 490 + (x * math.cos(a) + y * math.sin(a)) * 92)
            if d @ Y < 0.5 and rise(d) < 520:
                round_tree(w, d * (rise(d) + 6), d, 0.62, (B, A)[j])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    visitors(w)
    towers(w)
    bowl(w)
    forest(w)
    core(w)
    air.fill(w, "palm", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "people", "microwave", "desk", "office", "shoe", "cabin", "bow", "wire", "platform", "tower", "rim", "post", "panel", "house", "roof", "trunk", "leaf", "hill", "floor", "core")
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
    "whole": look(eye(0.9, 960, 620), Y * 380, 106, Y),
    "in": look(Y * 1080 + X * 190, Y * 600 - X * 60, 104, X),
    "under": look(frame(2.4)[0] * 560 + Y * 420, frame(1.4)[0] * 260 + Y * 540, 106, Y),
    "walk": look(frame(2.4)[0] * 400 + Y * 760, frame(2.75)[0] * 160 + Y * 600, 106, Y),
    "lady": look(dirn(0.3, -0.12) * 600 - np.cross(dirn(0.3, -0.12), frame(0.3)[1]) * 290, dirn(0.3, -0.12) * 540, 100, dirn(0.3, -0.12)),
    "far": look(eye(4.0, 1010, 60), Y * 230, 106, Y),
}
PARTS = {"nucleus": "Lamp", "membrane": "Canopy", "cytoplasm": ("Spaceflight", "disc"), "sky": "Listeners"}
FLORA = [
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Babirusa", "Space", 4), ("StarMole", "Time", 4), ("Musca", "Mass", 4), ("Poodle", "Charge", 4), ("Macrotermes", "Mass", 4))]
HIVES = []
