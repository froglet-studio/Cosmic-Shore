"""A field of wheat being cut from the outside in, on the inside of a hoop, with everybody who lives in it in the last of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "smallereverytime"
SEED = 3820
NAME = "It Gets Smaller Every Time Round"
DESCRIPTION = "They cut it from the outside. The machine goes all the way round the edge, and then round again just inside that, and so on, and the bit in the middle gets smaller every time. It is quicker that way. It is not so good if you live there. The hares moved in a bit, and then the mice did, and there was a pheasant who said that it would never come to anything. That was this morning. Now there is not much left, and they are all in it, standing up quite close together, and they have begun to look at one another. The fox has just come in. He says that he is only here for the same reason as everybody else. There is a gap on the far side, look. If somebody goes first the rest of them will go too."
ORIGIN = {
    "maker": "a field, and a machine that starts at the edge",
    "today": "one long line, going in and in",
    "needs": "a fox, being polite",
}
G0 = 456.0
H = W.frame([0.12, 0.96, 0.26], [0.98, -0.06, -0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


DRUM, HALF = 960.0, 490.0
# the last of it: the middle of a long field that lies on the inside of the hoop
LAST = (0.0, 0.0, 0.62, 128.0)                                    # round, across, half as long, half as wide


def out_from(q, x):
    """0 at the edge of what is left, going up to 1 at the edge of the field."""
    a, b, L, H = LAST
    d = abs((q - a + math.pi) % math.tau - math.pi)
    k = ((max(0.0, d - L * 0.4) * 760) ** 2 + max(0.0, abs(x) - 0) ** 2) ** 0.5
    return k


def field(q, x, up=0.0):
    r = DRUM - 0.00022 * x * x - 9 * math.sin(3 * q) - 6 * math.sin(5 * q + x / 130)
    return frame(q)[0] * (r - up) + Y * x


ROW = 41.0


def rounds(w):
    """What has been cut lies in lines, and they are all one line."""
    m = round(2 * HALF / 41)
    for h in range(m):
        x = -HALF + 2 * HALF * (h + 0.5) / m
        n = 122
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            k = out_from(q, x)
            if k < LAST[3]:
                continue
            p = field(q, x)
            o, t = frame(q)
            turn = int((k - LAST[3]) / ROW)
            w.part = "stubble"
            w.plate(p, -o, t, (2 * HALF / m * 0.95, 10, math.tau * DRUM / n * 0.95), C if turn % 3 == 0 else W.BLUE)
            if h % 6 == 2 and i % 7 == 3:
                w.sow(p - o * 8, -o, (W.BED, W.CLIMB, W.LEDGE)[i // 7 % 3])
    w.part = "bale"
    for i in range(25):
        q = 1.15 + (math.tau - 2.3) * (i + 0.5) / 25
        x = 330 * math.sin(2.4 * i)
        c = field(q, x, 41)
        o, t = frame(q)
        for j in range(9):
            a = math.tau * j / 9
            e = o * math.cos(a) + t * math.sin(a)
            w.plate(c + e * 32, e, Y, (22, 9, 62), B if i % 2 else A)


def wheat(w):
    """The last of it, and it is still as high as it ever was."""
    w.part = "wheat"
    a, b, L, H = LAST
    for i in range(-22, 23):
        for j in range(-4, 5):
            q = a + 0.0335 * (i + 0.5 * (j % 2))
            x = b + 29 * j
            k = out_from(q, x)
            if k > H or any(abs((q - fq) * DRUM) < 44 and abs(x - fx) < 40 for fq, fx, *_ in LIVES):
                continue
            o, t = frame(q)
            lean = 0.16 * math.sin(2.1 * i + j)
            d = W.unit(-o + t * lean + Y * 0.12 * math.sin(i + 2.0 * j))
            p = field(q, x, 6)
            tall = 92 + 12 * math.sin(3 * i + j)
            w.plate(p + d * tall / 2, t, d, (10, 9, tall), A)
            w.plate(p + d * (tall + 22), t, d, (17, 14, 46), C)


#        round, across, who, which way
LIVES = ((-0.42, 10, "hare", 0.5), (-0.27, -48, "hare", 2.6), (-0.13, 40, "hare", 1.6), (0.00, -20, "bird", 0.2), (0.13, 52, "hare", 4.0), (0.24, -40, "mouse", 1.0), (0.31, 20, "mouse", 2.0), (0.46, -8, "fox", 3.1))


def animal(w, q, x, who, turn):
    o, t = frame(q)
    u = -o
    f = t * math.cos(turn) + Y * math.sin(turn)
    s = np.cross(u, f)
    c = field(q, x, 8)
    w.part = who
    if who == "hare":                                             # sitting up, with its ears up
        w.plate(c + u * 24 - f * 4, W.unit(f + u * 0.3), u, (32, 27, 46), B)
        w.plate(c + u * 60 + f * 4, f, u, (23, 25, 25), B)
        for z in (-1, 1):
            w.plate(c + u * 96 + s * z * 9 - f * 3, f, W.unit(u + s * z * 0.18), (10, 6, 50), B)
            w.plate(c + u * 8 + s * z * 15 + f * 8, u, f, (12, 11, 34), B)
            w.plate(c + u * 64 + s * z * 14 + f * 7, s, u, (8, 4, 8), C)
    elif who == "mouse":
        w.plate(c + u * 14, u, f, (22, 21, 34), W.BLUE)
        w.plate(c + u * 19 + f * 23, W.unit(f + u * 0.3), s, (14, 14, 14), W.BLUE)
        for z in (-1, 1):
            w.plate(c + u * 32 + f * 15 + s * z * 11, f, u, (15, 5, 15), C)
        w.plate(c + u * 8 - f * 36, u, f, (5, 5, 36), C)
    elif who == "bird":                                           # it would never come to anything
        w.plate(c + u * 40, u, f, (34, 32, 54), C)
        w.plate(c + u * 66 + f * 28, W.unit(f - u * 0.3), W.unit(u + f * 0.3), (15, 15, 38), A)
        w.plate(c + u * 91 + f * 36, u, f, (19, 18, 24), A)
        w.plate(c + u * 91 + f * 54, u, f, (8, 8, 13), C)
        for z in (-1, 0, 1):
            w.plate(c + u * (44 + 6 * abs(z)) - f * 78 + s * z * 9, u, W.unit(-f + s * z * 0.16), (9, 6, 100), B)
        for z in (-1, 1):
            w.plate(c + u * 10 + s * z * 9, s, u, (6, 6, 26), C)
    else:                                                         # and he is only here for the same reason
        w.plate(c + u * 34 - f * 6, W.unit(f + u * 0.5), W.unit(u - f * 0.2), (34, 30, 64), C)
        w.plate(c + u * 80 + f * 8, u, f, (32, 24, 30), C)
        w.plate(c + u * 76 + f * 32, u, f, (15, 13, 24), W.BLUE)
        w.plate(c + u * 78 + f * 47, f, u, (9, 6, 9), B)
        for z in (-1, 1):
            w.plate(c + u * 102 + s * z * 12, f, W.unit(u + s * z * 0.2), (13, 7, 24), B)
            w.plate(c + u * 17 + f * 17 + s * z * 9, s, u, (9, 9, 34), C)
        for j in range(4):
            w.plate(c + u * (12 + 3 * j) - f * (26 + 13 * j) + s * (16 + 17 * j), u, W.unit(s - f * 0.6), (22 + 3 * (j % 3), 20, 24), W.BLUE if j == 3 else C)


def cutter(w):
    """Coming round again."""
    q, x = 1.08, 62.0
    o, t = frame(q)
    u, f = -o, -t
    s = np.cross(u, f)
    c = field(q, x, 8)
    w.part = "cutter"
    for z in (-1, 1):
        w.plate(c + s * z * 42 + u * 78, s, f, (76, 9, 128), B)
        for j in range(9):
            a = math.tau * j / 9
            e = f * math.cos(a) + u * math.sin(a)
            w.plate(c + s * z * 60 + f * 34 + u * 39 + e * 32, e, np.cross(s, e), (24, 12, 23), W.BLUE)
            w.plate(c + s * z * 56 - f * 48 + u * 22 + e * 17, e, np.cross(s, e), (16, 9, 12), W.BLUE)
    w.plate(c + u * 120, u, f, (82, 9, 128), B)
    w.plate(c - f * 66 + u * 80, f, s, (72, 9, 80), B)
    w.plate(c + f * 58 + u * 150, u, f, (62, 48, 40), W.BLUE)
    w.plate(c + f * 58 + u * 180, u, f, (72, 8, 52), C)
    for j in range(8):                                            # the reel, going round
        a = math.tau * j / 8
        e = f * math.cos(a) + u * math.sin(a)
        w.plate(c + f * 146 + u * 56 + e * 44, e, s, (11, 8, 230), C)
    for z in (-1, 1):
        w.plate(c + f * 138 + s * z * 122 + u * 44, s, f, (76, 8, 110), B)
    w.plate(c + f * 104 + u * 14, u, s, (32, 10, 236), B)
    d = W.unit(s + u * 0.5)
    for j in range(3):
        w.plate(c - f * 20 + u * 134 + d * (58 + 50 * j), W.unit(np.cross(d, f)), d, (17, 17, 48), C)
    w.part = "people"
    person(w, c + f * 24 + u * 124, u, f, A, C, (1.3, 1.3), 0.62)


def hedge(w):
    """All round the edge, and a gate, and that is where they want to get to."""
    w.part = "hedge"
    for z in (-1, 1):
        n = 96
        for i in range(n):
            q = math.tau * i / n
            if z > 0 and abs(i - 7) < 2:
                continue
            o, t = frame(q)
            p = field(q, z * (HALF + 16), 30)
            w.plate(p, Y, t, (62 + 10 * math.sin(3 * i), 27, math.tau * DRUM / n * 0.94), A if i % 6 else B)
    for j in range(3):
        q = math.tau * 7 / 96
        o, t = frame(q)
        w.part = "gate"
        w.plate(field(q, HALF + 16, 16 + 22 * j) + Y * 0, Y, t, (10, 9, 170), C)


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


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 1.0 and int((lat + 1.6) * 8) % 3 else (B, 0))


def build(w):
    for L in LIVES:
        animal(w, *L)
    cutter(w)
    wheat(w)
    rounds(w)
    hedge(w)
    core(w)
    land.first(w, "people", "hare", "mouse", "bird", "fox", "cutter", "wheat", "bale", "gate", "hedge", "stubble", "core")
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
    "whole": look(eye(2.2, 760, 900), eye(0.0, 500, -80), 108, Y),
    "last": look(eye(0.42, 610, 210), eye(0.0, 940, 0), 100, -frame(0.1)[0]),
    "hares": look(field(-0.62, 60, 170), field(-0.2, 0, 50), 100, -frame(-0.4)[0]),
    "fox": look(field(0.63, 90, 120), field(0.42, 0, 60), 92, -frame(0.5)[0]),
    "cutter": look(field(0.80, 230, 210), field(1.06, 60, 70), 100, -frame(1.0)[0]),
    "bales": look(field(2.6, 0, 210), field(3.3, 60, 20), 106, -frame(2.9)[0]),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Harvesthome", "cytoplasm": ("Threshing", "layers"), "sky": "Longears"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Space", 4), ("SwordBill", "Time", 4), ("Equus", "Charge", 2), ("LeafInsect", "Mass", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
