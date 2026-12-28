"""A whole house going down the river on a barge under the biggest floating crane there is, with the curtains still up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "movedthehouse"
SEED = 3933
NAME = "Mind the Chimney"
DESCRIPTION = "She said she would not move, so they moved the house. It was on a hill that was falling into the sea, one step of the garden at a time. So they put steel under it, and that big crane came, that lives on a ship and does bridges, and it picked it up. It did not even spill the milk. Now it is going down the river, with the curtains up, and the washing out, and smoke coming out of the chimney, and she is on the front step in her slippers with her arms folded. The cat is on the roof. It is not pleased. They have had to take down four telephone wires and a flag. Everybody on the bridge is waving, and she is counting them. The postman has got a boat. There is a new hill. It is a very good hill. She says that it is too far from the shops."
ORIGIN = {
    "maker": "a garden that kept getting shorter",
    "today": "a house that has gone on holiday",
    "needs": "a level bit",
}
G0 = 456.0
H = W.frame([0.18, 0.96, -0.21], [0.96, -0.12, 0.25])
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


HOME, SHIP = 0.75, -0.42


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


def spot(q, r, y=0.0):
    e, s = frame(q)
    return e * r + Y * y


def home(w):
    """With the curtains still up."""
    d, f = frame(HOME)
    s = np.cross(d, f)
    c = d * 590
    P = lambda x, y, z: c + f * x + d * y + s * z
    for z in (-62, 0, 62):                                        # steel, under it
        w.part = "steel"
        w.plate(P(0, -14, z), d, f, (15, 17, 250), C)
    for x in (-88, 88):
        w.plate(P(x, -31, 0), d, s, (15, 15, 196), C)
    for h in range(4):
        for z in (-1, 1):
            for i in range(5):
                x = -80 + 40 * i
                w.part = "curtain" if h in (1, 3) and i in (1, 3) else "wall"
                if h in (1, 3) and i in (1, 3):
                    for g in (-1, 1):
                        w.plate(P(x + g * 13, 22 + 39 * h, z * 70), s, d, (12, 5, 36), A)
                elif not (z > 0 and i == 2 and h < 2):
                    w.plate(P(x, 20 + 39 * h, z * 72), s, f, (37, 9, 38), B if h != 2 else W.BLUE)
            for i in range(3):
                w.part = "wall"
                w.plate(P(z * 100, 20 + 39 * h, -44 + 44 * i), f, s, (37, 9, 42), W.BLUE if h % 2 else B)
    w.part = "door"
    w.plate(P(0, 38, 71), s, d, (30, 7, 70), C)
    w.plate(P(0, 3, 92), d, f, (30, 9, 56), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        for h in range(3):
            for i in range(4):
                w.plate(P(-87 + 58 * i, 170 + 24 * h, z * (76 - 27 * h)), W.unit(s * z * 0.67 + d * 0.74), f, (34, 9, 56), C if (h + i) % 2 else W.BLUE)
    w.part = "chimney"
    for h in range(3):
        w.plate(P(-62, 218 + 27 * h, 22), f, d, (24, 26, 26), B if h % 2 else C)
    for k in range(5):
        for j in range(6):
            o = f * math.cos(math.tau * j / 6 + k) + s * math.sin(math.tau * j / 6 + k)
            w.part = "smoke"
            w.plate(P(-66 - 9 * k * k, 300 + 25 * k, 22) + o * (9 + 5 * k), W.unit(o + d * 0.2), d, ((9 + 5 * k) * 0.95, 5, 20), W.BLUE)
    w.part = "cat"                                                # it is not pleased
    w.plate(P(52, 238, 0), f, d, (17, 15, 30), A)
    w.plate(P(61, 260, 0), f, d, (15, 15, 14), A)
    w.plate(P(38, 236, 4), s, W.unit(d - f * 0.7), (6, 6, 44), A)
    w.part = "people"
    person(w, P(0, 8, 96), d, s, A, C, (1.2, 1.2), 0.95)
    for z, x in ((-1, 150),):                                     # and the washing out
        w.part = "line"
        w.plate(P(x + 6, 62, -30), f, d, (7, 7, 124), W.BLUE)
        w.plate(P(128, 118, -30), s, f, (4, 4, 50), W.BLUE)
        for i in range(2):
            w.part = "washing"
            w.plate(P(118 + 22 * i, 96, -30), s, d, (17, 4, 40), (C, A)[i])


def barge(w):
    d, f = frame(HOME)
    s = np.cross(d, f)
    c = d * 500
    P = lambda x, y, z: c + f * x + d * y + s * z
    w.part = "barge"
    for i in range(5):
        x = -152 + 76 * i
        for z in (-1, 1):
            w.plate(P(x, 6, z * 112), W.unit(s * z - d * 0.2), f, (44, 10, 73), A)
        w.plate(P(x, 29, 0), d, f, (212, 9, 72), W.BLUE if i % 2 else B)
    for z in (-1, 1):
        w.plate(P(z * 192, 8, 0), W.unit(f * z - d * 0.5), s, (48, 10, 214), A)
        for x in (-90, 90):                                       # it is only just touching
            w.part = "block"
            w.plate(P(x, 44, z * 74), d, f, (24, 20, 24), C)
    w.part = "people"
    for i in range(4):
        person(w, P(-150 + 100 * i, 34, 96 if i % 2 else -96), d, s if i % 2 == 0 else -s, C, W.BLUE, (2.5, 1.0), 0.72)
    d2, f2 = frame(HOME + 0.50)                                   # the postman has got a boat
    for z in (-1, 1):
        w.part = "boat"
        w.plate(d2 * 487 + Y * (z * 17 + 40), W.unit(Y * z - d2 * 0.4), f2, (21, 6, 84), C)
    w.part = "people"
    person(w, d2 * 484 + Y * 40, d2, -f2, B, B, (2.4, 0.5), 0.75)


def crane(w):
    """It lives on a ship, and does bridges."""
    d, f = frame(SHIP)
    s = np.cross(d, f)
    c = d * 488
    P = lambda x, y, z: c + f * x + d * y + s * z
    for i in range(6):
        x = -175 + 66 * i
        t = 0.35 if i == 0 else 0
        for z in (-1, 1):
            w.part = "hull"
            w.plate(P(x, 16, z * (96 - 40 * t)), W.unit(s * z - d * 0.25), f, (56, 11, 63), C)
        w.part = "deck"
        w.plate(P(x, 46, 0), d, f, (180, 9, 62), W.BLUE)
    for z in (-1, 1):
        w.part = "hull"
        w.plate(P(z * 192 - 10, 18, 0), W.unit(f * z - d * 0.4), s, (58, 11, 176), C)
    for h in range(3):
        for z in (-1, 1):
            w.part = "bridge"
            w.plate(P(-160, 66 + 34 * h, z * (44 - 8 * h)), s, f, (32, 8, 70 - 12 * h), W.BLUE if h % 2 else B)
            w.plate(P(-160 + z * (36 - 6 * h), 66 + 34 * h, 0), f, s, (32, 8, 78 - 16 * h), B)
    hook = spot(HOME, 1040)
    for z in (-1, 1):                                             # two jibs, all struts
        a, b = P(110, 54, z * 74), hook + s * z * 40
        v = W.unit(b - a)
        L = np.linalg.norm(b - a)
        o = W.unit(d - v * (d @ v))
        n = 13
        for h in range(n):
            p = a + v * L * (h + 0.5) / n
            g = 13 + 15 * math.sin(math.pi * (h + 0.5) / n)
            for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                w.part = "jib"
                w.plate(p + o * i * g + s * j * g, o, v, (9, 9, L / n * 0.96), C if h % 2 else B)
            for j in (-1, 1):
                w.plate(p + s * j * g, s, W.unit(v * L / n + o * g * 2 * (-1) ** h), (6, 6, math.hypot(L / n, 2 * g) * 0.8), W.BLUE)
        m = P(-70, 330, z * 60)                                   # what stops it falling on its face
        for p, q, k, g in ((P(-70, 54, z * 74), m, 6, 17), (m, a + v * L * 0.93, 9, 7), (m, P(-185, 52, z * 70), 6, 7)):
            t = W.unit(q - p)
            for h in range(k):
                w.part = "mast" if g > 10 else "stay"
                w.plate(p + (q - p) * (h + 0.5) / k, np.cross(t, s), t, (g, g, np.linalg.norm(q - p) / k * 0.95), B if g > 10 else W.BLUE)
    w.part = "hook"
    w.plate(hook, frame(HOME)[0], s, (30, 26, 108), C)
    e, g = frame(HOME)
    for x in (-1, 1):
        for z in (-1, 1):
            a, b = hook - e * 16 + s * z * 30, e * 574 + g * x * 120 + s * z * 88
            for h in range(7):
                w.part = "sling"
                w.plate(a + (b - a) * (h + 0.5) / 7, s, W.unit(b - a), (7, 7, np.linalg.norm(b - a) / 7 * 0.94), A)


def banks(w):
    for i in range(30):                                           # everybody's houses, that are staying where they are
        q = math.tau * i / 30
        z = 1 if i % 2 else -1
        d = dirn(q, z * (0.47 + 0.07 * math.sin(3 * i)))
        g = W.unit(frame(q)[1] - d * (frame(q)[1] @ d))
        if 0.35 < (q - HOME) % math.tau < 0.0:
            continue
        if i % 5 == 3:
            round_tree(w, d * 478, d, 1.0, (A, B)[i % 2])
        else:
            cottage(w, d * 477, d, g, 0.95, (B, C, A)[i % 3], (C, B, B)[i % 3])
        if i % 2 == 0:
            u = dirn(q + 0.1, z * 0.80)
            w.sow(u * 482, u, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])
    for q in (HOME + 1.15, HOME + 3.3):                           # a bridge, and she is counting them
        e, s = frame(q)
        n = 13
        for i in range(n):
            a = -1 + 2 * (i + 0.5) / n
            y, r = 186 * a, 478 + 92 * (1 - a * a)
            slope = W.unit(Y * 186 - e * 184 * a)
            w.part = "bridge"
            w.plate(e * r + Y * y, np.cross(slope, s) * (1 if np.cross(slope, s) @ e > 0 else -1), slope, (72, 11, 30), B if i % 2 else W.BLUE)
            for z in (-1, 1):
                w.plate(e * (r + 24) + Y * y + s * z * 36, s, slope, (7, 6, 29), C)
            if i % 2 and 1 < i < n - 2:
                w.part = "people"
                person(w, e * (r + 8) + Y * y - s * 14, e, -s, (A, C)[i // 2 % 2], W.BLUE, (2.9, 2.6), 0.75)
        for z in (-1, 1):
            w.part = "bridge"
            w.plate(e * 492 + Y * z * 178, Y, e, (74, 20, 62), B)
    for i in range(13):                                           # four wires had to come down, and a flag
        q = HOME + 1.7 + 0.31 * i
        d = dirn(q, 0.29)
        g = frame(q)[1]
        w.part = "pole"
        w.plate(d * 540, g, d, (9, 9, 128), W.BLUE)
        w.plate(d * 594, d, W.unit(np.cross(d, g)), (8, 8, 56), C)
        if i < 12:
            for z in (-1, 1):
                a, b = d * 600 + W.unit(np.cross(d, g)) * z * 22, dirn(q + 0.31, 0.29) * 600 + W.unit(np.cross(d, g)) * z * 22
                for h in range(3):
                    P = lambda t: a + (b - a) * t + W.unit(a + b) * (-14 + 0 * t)
                    w.part = "wire"
                    w.plate(P((h + 0.5) / 3), d, W.unit(b - a), (4, 4, np.linalg.norm(b - a) / 3 * 0.93), W.BLUE)


def old_hill(w):
    """One step of the garden at a time."""
    d = -Y
    for h in range(8):
        r = 250 - 27 * h
        n = max(7, round(math.tau * r / 60))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e, s = frame(a)
            if math.cos(a - 1.0) > 0.45 and (h + i) % 3:          # this is the part that is not there any more
                continue
            w.part = "cliff"
            w.plate(e * r - Y * (430 + 32 * h), W.unit(e - Y * 0.3), s, (33, 13, math.tau * r / n * 0.95), B if h % 2 else W.BLUE)
            w.plate(e * (r - 20) - Y * (448 + 32 * h), -Y, s, (34, 9, math.tau * (r - 20) / n * 0.92), A)
    e, s = frame(3.6)
    for i in range(5):                                            # the gate is still there, and the path goes to it
        w.part = "fence"
        w.plate(e * 30 + s * (i - 2) * 23 - Y * 716, e, Y, (13, 7, 46), C)
    w.plate(e * 30 - Y * 722, e, s, (8, 9, 116), C)
    round_tree(w, frame(4.6)[0] * 36 - Y * 688, -Y, 0.8, A)


def rise(d):
    a = abs(d @ Y)
    return 462 + 14 * smooth(0.27, 0.36, a) + (5 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z)) if a > 0.36 else 3 * math.sin(16 * (d @ X)) * math.sin(15 * (d @ Z)))


def river(w):
    def paint(d, i, h):
        a = abs(d @ Y)
        if a < 0.29:
            return ("water", A if (2 * i + h) % 5 < 2 else W.BLUE, False, 0)
        if a < 0.36:
            return ("bank", C, False, 0)
        return ("grass", B if h % 2 else W.BLUE, a > 0.5 and (i + 3 * h) % 9 == 0, 0)
    ground(w, rise, 30, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    home(w)
    barge(w)
    crane(w)
    banks(w)
    old_hill(w)
    river(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "people", "cat", "curtain", "door", "washing", "line", "smoke", "chimney", "roof", "wall", "steel", "block", "boat", "barge", "hook", "sling", "jib", "mast", "stay", "bridge", "hull", "deck", "wire", "pole", "house", "trunk", "leaf", "fence", "cliff", "bank", "water", "grass", "core")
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
    "whole": look(Y * 760 + frame(0.12)[0] * 760, frame(0.3)[0] * 640, 106, frame(0.3)[0] + Y * 0.2),
    "house": look(frame(HOME)[0] * 730 + Y * 440 + frame(HOME)[1] * 190, frame(HOME)[0] * 680, 100, frame(HOME)[0]),
    "bridge": look(frame(HOME + 1.32)[0] * 660 - Y * 20, frame(HOME + 0.2)[0] * 640, 106, frame(HOME + 0.9)[0]),
    "crane": look(frame(SHIP - 0.35)[0] * 720 + Y * 250, frame(HOME)[0] * 760, 106, frame(0.2)[0]),
    "old": look(-Y * 780 + frame(1.0)[0] * 560, -Y * 560, 104, -Y),
    "far": look(eye(4.1, 960, 380), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Hecametostay", "cytoplasm": ("Moorings", "layers"), "sky": "Goingupslowly"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hydrochoerus", "Mass", 4), ("Tadpole", "Space", 4), ("Jacana", "Time", 4), ("Gerris", "Charge", 4), ("Caddis", "Charge", 4))]
HIVES = []
