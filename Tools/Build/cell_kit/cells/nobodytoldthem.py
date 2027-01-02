"""Balls falling through rows of pins, and the hill that they always make.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodytoldthem"
SEED = 3610
NAME = "Nobody Told Them Where to Go"
DESCRIPTION = "You let go of a ball at the top. It hits a pin, and it goes left or it goes right, and there is no telling which. Then it hits another one. It does that ten times, and falls in a slot, and nobody in the world could have said which slot. Then you do it with all the rest of the balls. And they make a hill. It is the same hill every time, high in the middle and low at the sides, and very smooth. You can go out of the room and come back and it will be there. Not one of them knew about it. One ball always goes all the way out to the end by itself, and everybody likes that one. Go down through the pins and see where you come out."
ORIGIN = {
    "maker": "a ball, and ten chances to go left or right",
    "today": "rows and rows of pins, and slots underneath",
    "needs": "one more ball",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.16, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


ROWS = 10
BOARDS = 3
R = 800.0
STEP = math.tau / BOARDS / 13.2   # from one slot to the next, round the world
TOP, FOOT = 520.0, -40.0
FLOOR = -560.0


def ball_(w, c, r, hue, part="ball"):
    w.part = part
    for h in range(4):
        lat = math.pi * ((h + 0.5) / 4 - 0.5)
        n = 7 if h in (1, 2) else 4
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = X * math.cos(a) * math.cos(lat) + Z * math.sin(a) * math.cos(lat) + Y * math.sin(lat)
            w.plate(c + d * r, d, Z * math.cos(a) - X * math.sin(a), (math.pi * r / 4 * 0.92, 7, math.tau * r * math.cos(lat) / n * 0.92), hue)


def slot(b, x):
    """Out and along for a place on a board. x counts slots from the middle."""
    return frame(math.tau * b / BOARDS + 0.4 + x * STEP)


def pins(w):
    w.part = "pin"
    for b in range(BOARDS):
        for row in range(ROWS):
            y = TOP - (TOP - FOOT) * row / (ROWS - 1)
            for i in range(row + 1):
                o, t = slot(b, i - row / 2)
                for j in range(6):
                    a = math.tau * j / 6
                    e = t * math.cos(a) + Y * math.sin(a)
                    w.plate(o * R + Y * y + e * 11, e, o, (11, 6, 112), (A, B, C)[b])
                w.plate(o * (R - 60) + Y * y, o, Y, (30, 9, 30), W.BLUE)


def slots(w):
    for b in range(BOARDS):
        for i in range(ROWS + 2):
            o, t = slot(b, i - (ROWS + 1) / 2)
            w.part = "wall"
            for h in range(5):
                w.plate(o * R + Y * (FLOOR + 40 + 80 * h), t, Y, (118, 9, 77), W.BLUE if h % 2 else (A, B, C)[b])
            if i <= ROWS:
                o, t = slot(b, i - ROWS / 2)
                w.part = "floor"
                w.plate(o * R + Y * FLOOR, Y, t, (124, 11, R * STEP * 0.94), W.BLUE)
                w.plate(o * (R + 62) + Y * (FLOOR + 21), o, t, (32, 9, R * STEP * 0.94), (B, C, A)[b])
                if i in (0, 5, 10):
                    w.sow(o * (R + 96) + Y * (FLOOR + 10), Y, (W.BED, W.CLIMB, W.LEDGE)[i // 5])


def hills(w):
    """The real numbers: how many ways there are of coming to each slot."""
    size = R * STEP * 0.42
    for b in range(BOARDS):
        for i in range(ROWS + 1):
            m = max(1 if i in (0, 10, 1, 9) and (i + b) % 3 != 1 else 0, round(8.6 * math.comb(ROWS, i) / math.comb(ROWS, 5)))
            o, _ = slot(b, i - ROWS / 2)
            for h in range(m):
                ball_(w, o * (R + 5 * math.sin(3 * h + i)) + Y * (FLOOR + 10 + size * (1 + 1.94 * h)), size, (B, C, A)[b])


def falling(w):
    """A few that are on their way, and the road each of them took."""
    for b in range(BOARDS):
        for k in range(4):
            x = 0.0
            P = [slot(b, 0)[0] * R + Y * (TOP + 100)]
            last = 3 + 2 * k
            for row in range(min(ROWS, last + 1)):
                y = TOP - (TOP - FOOT) * row / (ROWS - 1)
                x += 0.5 if math.sin(7.3 * row + 4.1 * k + 2.2 * b) > 0 else -0.5
                o, _ = slot(b, x)
                P.append(o * R + Y * (y - 4))
            w.part = "road"
            for p, q in zip(P[1:], P[2:]):
                m = (p + q) / 2 + Y * 13
                for u, v in ((p, m), (m, q)):
                    w.plate((u + v) / 2 + W.unit(p) * (18 * k - 27), W.unit(p - Y * (p @ Y)), v - u, (13, 7, np.linalg.norm(v - u) * 0.96), W.BLUE if k % 2 else (B, C, A)[b])
            ball_(w, P[-1] + Y * 20, 25, (B, C, A)[b], "one")


def top(w):
    """What they are poured in from."""
    for b in range(BOARDS):
        o, t = slot(b, 0)
        c = o * R + Y * (TOP + 118)
        w.part = "funnel"
        for h in range(3):
            r = 34 + 42 * h
            n = 8 + 3 * h
            for j in range(n):
                a = math.tau * j / n
                e = o * math.cos(a) + t * math.sin(a)
                w.plate(c + e * r + Y * 37 * h, W.unit(e - Y * 1.0), t * math.cos(a) - o * math.sin(a), (54, 9, math.tau * r / n * 0.95), (C, A, B)[b] if h % 2 == 0 else W.BLUE)
        for j in range(6):
            a = math.tau * j / 6
            ball_(w, c + (o * math.cos(a) + t * math.sin(a)) * 56 + Y * 92, 25, (B, C, A)[b], "one")
        w.part = "people"
        person(w, o * (R - 210) + Y * (TOP + 72), Y, o, (A, B, C)[b], (B, C, A)[b], (1.6, 1.6), 1.0)
        w.part = "floor"
        for j in range(3):
            w.plate(o * (R - 210) + t * (j - 1) * 50 + Y * (TOP + 66), Y, o, (47, 9, 120), W.BLUE)
        o, t = slot(b, -5.0 if b % 2 else 5.0)                    # and somebody who likes the one at the end
        w.part = "people"
        person(w, o * (R + 118) + Y * (FLOOR + 10), Y, -o, (B, C, A)[b], (C, A, B)[b], (2.8, 2.8), 0.9)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int(q * 32 / math.tau + 0.5) % 3 else ((A, B, C)[int(q * 32 / math.tau + 0.5) // 3 % 3], 0))


def build(w):
    top(w)
    falling(w)
    hills(w)
    pins(w)
    slots(w)
    core(w)
    land.first(w, "people", "one", "ball", "pin", "funnel", "wall", "floor", "road", "core")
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
    "whole": look(eye(1.35, 1080, 380), Y * -40, 108, Y),
    "board": look(eye(0.4 + 0.95, 760, 260), slot(0, 0)[0] * R + Y * 160, 106, Y),
    "through": look(slot(1, 0)[0] * R + Y * 600, slot(1, 0.4)[0] * R + Y * -300, 108, slot(1, 0)[0] * -1),
    "hill": look(slot(1, 1)[0] * 480 + Y * -250, slot(1, 0)[0] * R + Y * -330, 110, Y),
    "slots": look(slot(2, -5.6)[0] * 900 + Y * -140, slot(2, 1)[0] * 790 + Y * -400, 106, Y),
    "under": look(eye(5.6, 1010, -740), Y * 40, 106, Y),
}
PARTS = {"nucleus": "Signposts", "membrane": "Beads", "cytoplasm": ("Spore", "even"), "sky": "Leadlight"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stegosaur", "Space", 2), ("Protoceratops", "Mass", 2), ("Dimetrodon", "Time", 2), ("Kudu", "Charge", 2), ("Tyrannosaurus", "Time", 2))]
HIVES = []
