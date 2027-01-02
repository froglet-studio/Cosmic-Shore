"""A rope being made, out of three strands that are all trying to undo themselves.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "undoitself"
SEED = 3470
NAME = "It Is Trying to Undo Itself"
DESCRIPTION = "This is how you make a rope. You twist some yarn to the right until it wants to undo itself. You do that three times, so that you have three strands and they all want to undo themselves. Then you let go of them, all together, and they do try, and they wind round each other to the left, and there is your rope. It is still trying. It will go on trying for a hundred years, and the harder it tries the tighter it gets. The man who makes it has to walk backwards the whole time, all of the way along the shed, and there are four hundred steps, and there is a cat. Fly in between the strands where they are still apart, and stay with them until they close."
ORIGIN = {
    "maker": "a ropemaker who walks backwards",
    "today": "three strands that all want to undo themselves",
    "needs": "a ship with a great many sails",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.95, -0.17, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


HUES = (A, B, C)
MID = 772.0
LAID = 4.55                       # how far round the rope is finished, in radians
END = 6.05                        # where the hooks are
APART = 172.0


def spine(q):
    """The middle of the rope, which rises and falls a little on its way round."""
    return at(q, MID, 0.30 * math.sin(q - 0.6))


def ways(q):
    p = spine(q)
    f = W.unit(spine(q + 0.004) - spine(q - 0.004))
    u = W.unit(p - f * (p @ f))
    return p, f, u, np.cross(u, f)


def strand(k, q):
    """The middle of one strand. They wind round each other until the cone, and then they open out to the hooks."""
    p, f, u, s = ways(q)
    if q < LAID:
        r, turn = 62.0, q * 5.2
    else:
        g = (q - LAID) / (END - LAID)
        r, turn = 62 + (APART - 62) * min(1, 1.35 * g) ** 0.8, LAID * 5.2 + 0.4 * g
    a = turn + math.tau * k / 3
    return p + r * (u * math.cos(a) + s * math.sin(a))


def strands(w):
    w.part = "strand"
    for k in range(3):
        n = 124
        q = np.linspace(0.12, END - 0.03, n + 1)
        P = [strand(k, x) for x in q]
        for i in range(n):
            a, b = P[i], P[i + 1]
            f = b - a
            L = np.linalg.norm(f)
            f = f / L
            u = W.unit(a - f * (a @ f))
            s = np.cross(u, f)
            m = 9
            R = 50.0 if q[i] < LAID else 46.0
            for j in range(m):                                    # the yarn goes the other way round
                c = math.tau * j / m - i * 0.135
                o = u * math.cos(c) + s * math.sin(c)
                along = W.unit(f - (s * math.cos(c) - u * math.sin(c)) * 0.34)
                w.plate((a + b) / 2 + o * R, o, along, (math.tau * R / m * 0.84, 11, L * 1.02), HUES[k] if j % 9 != 4 else W.BLUE)


def cone(w):
    """The wooden thing with three grooves that keeps them apart until it is time."""
    q = LAID + 0.13
    p, f, u, s = ways(q)
    w.part = "cone"
    for g in range(5):
        R = 20 + 15 * g
        n = 9
        for j in range(n):
            a = math.tau * j / n
            if j % 3 == 0:
                continue
            o = u * math.cos(a) + s * math.sin(a)
            w.plate(p + f * (g * 27 - 40) + o * R, W.unit(o - f * 0.5), f, (math.tau * R / n * 0.8, 10, 30), W.BLUE)
    p, f, u, s = ways(END)                                        # the board with the three hooks, and its wheel
    w.part = "jack"
    for k in range(3):
        c = strand(k, END)
        for j in range(12):
            a = math.tau * j / 12
            o = u * math.cos(a) + s * math.sin(a)
            w.plate(c + f * 18 + o * 74, o, s * math.cos(a) - u * math.sin(a), (22, 16, 36), HUES[k])
            if j % 3 == 0:
                w.plate(c + f * 18 + o * 38, f, o, (13, 11, 50), W.BLUE)
        w.plate(c + f * 5, f, u, (28, 28, 28), HUES[k])
    for j in range(20):
        a = math.tau * j / 20
        o = u * math.cos(a) + s * math.sin(a)
        w.plate(p + f * 52 + o * 236, o, s * math.cos(a) - u * math.sin(a), (30, 20, 70), W.BLUE if j % 5 else C)


def shed(w):
    """Posts and beams over the way, open at the sides."""
    w.part = "shed"
    n = 22
    for i in range(n):
        q = 0.12 + (END - 0.24) * i / (n - 1)
        p, f, u, s = ways(q)
        H, X = 205.0, 226.0
        for z in (-1, 1):
            for h in range(3):
                w.plate(p + s * z * X + u * (-150 + 112 * (h + 0.5)), s, u, (18, 18, 108), W.BLUE)
            w.plate(p + s * z * X * 0.5 + u * (H + 36), W.unit(u + s * z * 0.42), W.unit(s * z - u * 0.42), (20, 15, 240), C if i % 2 else B)
        w.plate(p + u * (H - 14), u, s, (15, 13, 2 * X - 24), W.BLUE)


def walk(w):
    w.part = "walk"
    n = 96
    for i in range(n):
        q = 0.12 + (END - 0.24) * (i + 0.5) / n
        p, f, u, s = ways(q)
        if (p - u * 168) @ (p - u * 168) < (G0 + 24) ** 2:
            continue
        for z in (-1, 0, 1):
            w.plate(p - u * 168 + s * z * 68, u, f, (64, 9, (END - 0.24) * MID / n * 0.94), A if z == 0 else W.BLUE)
        if i % 8 == 3:
            w.sow(p - u * 160 + s * 96, u, (W.BED, W.CLIMB, W.LEDGE)[i // 8 % 3])


def folk(w):
    w.part = "people"
    for i, (q, z, back, arms, size) in enumerate(((LAID - 0.22, 128, 1, (1.4, 1.4), 1.0), (END - 0.2, -150, 1, (1.5, 2.6), 1.0), (2.2, 132, -1, (0.3, 2.8), 0.95), (0.6, -140, 1, (0.4, 0.4), 0.95))):
        p, f, u, s = ways(q)
        person(w, p + s * z - u * 162, u, -f * back if i else -s, (B, C, A, B)[i], (C, A, B, A)[i], arms, size)
    p, f, u, s = ways(3.2)                                        # the cat, going the other way
    c = p - u * 162 - s * 134
    w.part = "cat"
    w.plate(c + u * 27, u, f, (21, 21, 56), C)
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(c + f * x * 21 + s * z * 7 + u * 9, s, u, (8, 7, 17), C)
    w.plate(c + f * 36 + u * 44, f, s, (21, 18, 23), C)
    for z in (-1, 1):
        w.plate(c + f * 36 + s * z * 8 + u * 59, f, u, (8, 6, 11), B)
    for g in range(3):
        w.plate(c - f * (33 + 5 * g) + u * (42 + 19 * g), f, u, (8, 8, 18), C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(3 * q + 7 * lat) < 0.5 else (A, 0))


def build(w):
    folk(w)
    cone(w)
    strands(w)
    walk(w)
    shed(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "cat", "cone", "jack", "strand", "walk", "shed", "core")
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
    "whole": look(at(5.2, 1160, 0.75), at(4.9, 300, 0.0), 106, Y),
    "strands": look(ways(5.75)[0], strand(0, 5.0) * 0.4 + ways(5.0)[0] * 0.6, 106, at(5.4, 1, 0)),
    "close": look(ways(5.1)[0] + ways(5.1)[2] * 170, ways(4.45)[0], 104, at(4.8, 1, 0)),
    "rope": look(ways(3.3)[0] - ways(3.3)[3] * 185 + ways(3.3)[2] * 40, ways(2.75)[0], 104, at(3.0, 1, 0)),
    "shed": look(ways(1.4)[0] + ways(1.4)[2] * 145, ways(0.8)[0], 108, at(1.1, 1, 0)),
    "under": look(at(2.4, 1040, -0.5), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Prisonbreak", "cytoplasm": ("Splinter", "even"), "sky": "Highwire"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Space", 4), ("Yi", "Time", 4), ("Tapejara", "Mass", 2), ("Nyctosaurus", "Charge", 4), ("Owlfly", "Mass", 4))]
HIVES = []
