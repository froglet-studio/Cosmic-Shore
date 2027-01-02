"""Behind the scenes of a theatre, with the backs of painted trees held up by sticks and a great curtain all the way round.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlythefront"
SEED = 3850
NAME = "They Can Only See the Front of It"
DESCRIPTION = "From out there it is a forest at midnight, and people have cried. From in here it is some wood. Every tree is flat, and it has a number on the back, and a stick to hold it up, and a bag of sand to hold the stick. All those ropes go up to a floor made of slots that nobody in the audience knows about, and every rope has got something on the end, a palace, or a storm, or half a ship. That big sheet of tin is the thunder. You take hold of the corner and shake it. The moon is a real one, though, they could not get a wooden one to look right. Two people are standing in the dark being the back end of a dragon, and one of them has just remembered that they left the oven on."
ORIGIN = {
    "maker": "a forest, seen from the wrong side",
    "today": "a rope for everything",
    "needs": "a sheet of tin",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.96, -0.14, -0.24])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


STAGE, GRID = -430.0, 700.0


def curtain(w):
    """All the way round, in folds, and somebody is looking through the gap."""
    n = 150
    for h in range(8):
        y0, y1 = STAGE + 30 + 122 * h, STAGE + 30 + 122 * (h + 1)
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            y = (y0 + y1) / 2
            R = min(1000.0, math.sqrt(1120 ** 2 - max(abs(y0), abs(y1)) ** 2))
            gap = abs((q - 1.2 + math.pi) % math.tau - math.pi)
            if gap < 0.05 * (1 - h / 5):
                continue
            fold = 25 * (1 if i % 2 else -1)
            a, b = at_(R - fold, q - math.pi / n), at_(R + fold, q + math.pi / n)
            f = W.unit(b - a)
            w.part = "curtain"
            w.plate((a + b) / 2 + Y * y, W.unit(np.cross(f, Y)), Y, (np.linalg.norm(b - a) * 0.93, 9, 117), (C if i % 2 else W.BLUE) if h else B)


def at_(r, q):
    return frame(q)[0] * r


def boards(w):
    w.part = "board"
    for g in range(10):
        r = 432 + 57 * g
        n = round(math.tau * r / 104)
        for i in range(n):
            q = math.tau * (i + 0.5 * (g % 2)) / n
            if g in (4, 5) and abs(q - 4.4) < 0.075:              # a trap
                continue
            o, t = frame(q)
            w.plate(o * r + Y * (STAGE - 8), Y, t, (54, 10, math.tau * r / n * 0.97), W.BLUE if (g + i) % 4 else A)
            if g == 2 and i % 2 == 0:
                w.sow(o * r + Y * STAGE, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def flat(w, q, r, kind, hue, size):
    """A tree or a tower or a wave, as thin as anything. The colour is on the far side of it."""
    o, t = frame(q)
    c = o * r + Y * STAGE
    k = size
    rows = []
    if kind == "tree":
        rows = [(-0, 44, 6)] * 5 + [(0, 190, 1), (18, 270, 1), (-14, 300, 1), (10, 270, 1), (-6, 190, 1), (0, 100, 1)]
    elif kind == "fir":
        rows = [(0, 40, 1)] * 2 + [(0, 260, 1), (0, 200, 1), (0, 140, 1), (0, 220, 1), (0, 150, 1), (0, 90, 1), (0, 130, 1), (0, 70, 1), (0, 26, 1)]
    else:                                                         # a castle
        rows = [(0, 250, 1)] * 6 + [(0, 270, 1), (0, 270, 1)] + [(0, 0, 0)]
    H = 46.0 * k
    for h, (x, wide, _) in enumerate(rows):
        if not wide:
            for j in range(-2, 3):
                w.part = "scene"
                w.plate(c + Y * (H * (h + 0.4)) + t * j * 60 * k, o, t, (H * 0.8, 7, 34 * k), hue)
            continue
        m = max(1, round(wide * k / 72))
        for j in range(m):
            z = (x + wide * ((j + 0.5) / m - 0.5)) * k
            w.part = "scene"
            if kind == "castle" and h == 4 and j in (1, m - 2):
                continue
            w.plate(c + Y * (H * (h + 0.5)) + t * z, o, t, (H * 0.95, 7, wide * k / m * 0.95), hue)
    w.part = "brace"                                              # and round the back
    for z in (-1, 1):
        a, b = c + t * z * 15 * k + Y * H * 5.4 - o * 7, c + t * z * 34 * k - o * 138 + Y * 6
        d = W.unit(b - a)
        L = np.linalg.norm(b - a)
        for i in range(4):
            w.plate(a + d * L * (i + 0.5) / 4, W.unit(np.cross(d, t)), d, (11, 9, L / 4 * 0.97), W.BLUE)
        w.part = "bag"
        w.plate(b + Y * 14, Y, t, (34, 25, 34), B if hue != B else A)
        w.part = "brace"
    for h in (2.0, 5.0):
        w.plate(c - o * 10 + Y * H * h, o, t, (13, 9, 36 * k if kind != "castle" else 230 * k), W.BLUE)


def scenery(w):
    for i in range(11):
        q = math.tau * (i + 0.25) / 11
        flat(w, q, 850 + 34 * math.sin(2.4 * i), ("tree", "fir", "castle")[(i * 2) % 3 if i % 4 else 0], (A, B, A)[i % 3], 1.0 + 0.16 * math.sin(1.7 * i))


def above(w):
    """The floor with slots in it, and every rope there is."""
    for g in range(4):
        r = 500 + 92 * g
        n = 40
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            o, t = frame(q)
            w.part = "grid"
            w.plate(o * r + Y * GRID, Y, t, (30, 12, math.tau * r / n * 0.96), W.BLUE if g % 2 else B)
    for i in range(20):
        q = math.tau * (i + 0.5) / 20
        o, t = frame(q)
        w.plate(o * 640 + Y * (GRID + 17), Y, o, (15, 13, 330), W.BLUE)
    for i in range(15):                                           # bars, with lamps on, or a bit of sky
        q = math.tau * (i + 0.5) / 15
        o, t = frame(q)
        r = 590 + 95 * (i % 3)
        y = (150, 330, 470)[(2 * i) % 3]
        for z in (-1, 1):
            m = max(1, round((GRID - y) / 78))
            for j in range(m):
                w.part = "rope"
                w.plate(o * r + t * z * 82 + Y * (y + (GRID - y) * (j + 0.5) / m), o, Y, (7, 7, (GRID - y) / m * 0.98), A)
        w.part = "bar"
        for z in (-1, 0, 1):
            w.plate(o * r + t * z * 69 + Y * y, Y, t, (11, 11, 67), W.BLUE)
        w.part = "hung"
        if i % 3 == 0:                                            # lamps
            for z in range(4):
                c = o * r + t * (z - 1.5) * 47 + Y * (y - 25)
                d = W.unit(o * 0.7 - Y)
                w.plate(c, W.unit(np.cross(d, t)), d, (24, 24, 32), W.BLUE)
                w.plate(c + d * 21, d, t, (30, 6, 30), C)
        elif i % 3 == 1:                                          # a cloud
            for x, yy, s in ((-52, -34, 46), (-6, -26, 62), (44, -38, 50)):
                w.plate(o * r + t * x + Y * (y + yy), o, t, (s, 7, s * 0.98), A)
        else:                                                     # a star, or two
            for x, d_, s in ((-50, 62, 30), (6, 100, 38), (58, 48, 28)):
                w.plate(o * r + t * x + Y * (y - d_ / 2), o, Y, (5, 5, d_ - 8), W.BLUE)
                w.plate(o * r + t * x + Y * (y - d_ - s * 0.6), o, W.unit(Y + t), (s, 6, s), C)


def wings(w):
    """The thunder, the wind, the rail with all the ropes tied off on it, and everybody waiting."""
    o, t = frame(2.55)
    c = o * 640 + Y * STAGE
    w.part = "tin"
    for h in range(6):
        for j in range(3):
            y = 62 + 45 * h
            w.plate(c + t * (j - 1) * 58 + Y * y + o * 17 * math.sin(0.9 * h + 0.7 * j), W.unit(o - Y * 0.34 * math.cos(0.9 * h + 0.7 * j)), t, (43, 6, 56), B)
    w.part = "bar"
    for z in (-1, 1):
        for h in range(6):
            w.plate(c + t * z * 104 + Y * (29 + 58 * h), o, Y, (13, 13, 56), W.BLUE)
    w.plate(c + Y * 345, Y, t, (14, 14, 222), W.BLUE)
    o, t = frame(5.65)                                            # the wind is a drum with a sheet over it
    c = o * 650 + Y * (STAGE + 78)
    w.part = "wind"
    for j in range(12):
        a = math.tau * j / 12
        e = o * math.cos(a) + Y * math.sin(a)
        w.plate(c + e * 52, e, t, (15, 12, 118), A)
        if 1 <= j <= 6:
            w.plate(c + e * 65, e, t, (31, 5, 92), C)
    for z in (-1, 1):
        w.plate(c + t * z * 70 - Y * 34, t, Y, (24, 11, 86), W.BLUE)
    for k in range(9):                                            # the rail
        o, t = frame(3.35 + 0.115 * k)
        c = o * 655 + Y * STAGE
        w.part = "bar"
        w.plate(c + Y * 58, Y, t, (24, 13, 73), W.BLUE)
        w.plate(c + Y * 26, o, Y, (12, 12, 46), W.BLUE)
        w.part = "rope"
        for j in range(8):
            w.plate(c + Y * (72 + 131 * (j + 0.5)), o, Y, (8, 8, 128), (A, C, W.BLUE)[k % 3])
        for j in range(3):
            w.plate(c - o * 14 + Y * (46 - 10 * j), W.unit(-o + Y * 0.4), t, (9, 6, 30), (A, C, W.BLUE)[k % 3])
    w.part = "people"
    for k, (q, r, z, arms) in enumerate(((2.44, 585, 1, (2.0, 0.3)), (5.52, 600, 1, (1.4, 1.4)), (1.2, 930, 1, (1.5, 1.5)), (0.35, 640, -1, (0.3, 0.3)), (0.46, 655, 1, (2.6, 0.3)), (3.6, 590, 1, (2.6, 2.4)), (4.75, 610, -1, (0.4, 0.4)))):
        o, t = frame(q)
        person(w, o * r + Y * (STAGE - 2), Y, o * z, (C, A, B)[k % 3], (A, B, C)[k % 3], arms, 0.85)
    o, t = frame(4.4)                                             # and one coming up through the floor
    person(w, o * 690 + Y * (STAGE - 52), Y, -o, A, C, (2.8, 2.8), 0.85)
    w.part = "bar"
    w.plate(o * 690 + Y * (STAGE - 60), Y, t, (84, 9, 84), C)
    dragon(w)


def dragon(w):
    """Four pairs of legs, one of them thinking about the oven."""
    P = []
    for i in range(15):
        q = 1.62 + 0.052 * i
        o, t = frame(q)
        P.append(o * (690 + 30 * math.sin(0.9 * i)) + Y * (STAGE + 88 + 13 * math.sin(1.3 * i)))
    for i in range(14):
        a, b = P[i], P[i + 1]
        f = W.unit(b - a)
        s = W.unit(np.cross(Y, f))
        c = (a + b) / 2
        w.part = "dragon"
        for j in range(5):
            x = math.pi * (j + 0.5) / 5
            e = s * math.cos(x) + Y * math.sin(x)
            w.plate(c + e * 34, e, f, (23, 7, np.linalg.norm(b - a) * 0.95), C if i % 2 else B)
        w.plate(c + Y * 53, s, W.unit(Y - f * 0.4), (15, 6, 28), A)
        if i in (2, 5, 9, 12):
            for z in (-1, 1):
                w.plate(c + s * z * 12 - Y * 52, s, Y, (13, 13, 66), W.BLUE)
                w.plate(c + s * z * 12 - Y * 85 + f * 6, Y, f, (15, 9, 28), A)
    f = W.unit(P[0] - P[1])
    s = W.unit(np.cross(Y, f))
    c = P[0] + f * 44 + Y * 12
    w.plate(c + Y * 22, Y, f, (56, 22, 86), C)
    w.plate(c - Y * 14 + f * 6, W.unit(Y + f * 0.3), f, (48, 11, 80), C)
    for z in (-1, 1):
        w.plate(c + s * z * 22 + Y * 44 + f * 2, f, Y, (24, 20, 25), W.BLUE)
        w.plate(c + s * z * 22 + Y * 45 + f * 14, f, Y, (11, 6, 12), B)
        w.plate(c + s * z * 25 + Y * 52 - f * 34, s, W.unit(Y - f), (10, 9, 52), A)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q + 2) * math.cos(5 * lat) < 0.62 else (A, 0))


def build(w):
    wings(w)
    scenery(w)
    above(w)
    boards(w)
    curtain(w)
    core(w)
    land.first(w, "people", "dragon", "tin", "wind", "hung", "scene", "bag", "rope", "bar", "brace", "grid", "board", "curtain", "core")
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
    "whole": look(eye(2.0, 760, 610), eye(4.9, 620, -260), 112, Y),
    "behind": look(eye(0.0, 640, -330), eye(0.75, 800, -230), 106, Y),
    "dragon": look(eye(1.35, 610, -290), eye(1.9, 700, -350), 98, Y),
    "up": look(eye(3.1, 640, -380), eye(3.3, 660, 400), 108, frame(3.2)[0]),
    "thunder": look(eye(2.95, 560, -230), eye(2.5, 640, -270), 98, Y),
    "curtain": look(eye(4.6, 620, -100), eye(5.5, 950, -60), 106, Y),
}
PARTS = {"nucleus": "Vault", "membrane": "Festmasks", "cytoplasm": ("Carpentry", "even"), "sky": "Notfinished"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tomopteris", "Time", 4), ("Fregata", "Space", 4), ("Zeus", "Mass", 4), ("StarMole", "Charge", 4), ("Zalophus", "Charge", 2))]
HIVES = []
