"""A screw in a trough, lifting water, with the core on its shaft.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyevergoesdown"
SEED = 3320
NAME = "It Thinks It Is Going Down"
DESCRIPTION = "It is a very long screw, lying in half a pipe, with its foot in the river and its head in somebody's field. A child is turning it. There is a bit of water in every turn, and the water lies flat, the way that water does, whichever way up the screw is. Then the screw goes round, and the lowest place in that turn is a little further along than it was, so the water runs down into it. That is all that happens. It has gone downhill the whole way, every drop of it, and now it is at the top. Nobody has ever told it. Go along the inside of the thread, round and round over the pools, until you come out by the cabbages."
ORIGIN = {
    "maker": "a child, a handle, and a slope that keeps moving",
    "today": "five pools going up and all of them level",
    "needs": "a field at the top",
}
G0 = 456.0
H = W.frame([0.42, 0.72, 0.55], [0.80, -0.62, 0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


PITCH = 318.0
R = 876.0
TOP = 640.0
LEAN = math.radians(36)
UP = X * math.cos(LEAN) + Y * math.sin(LEAN)      # up, to the water
ALONG = Y * math.cos(LEAN) - X * math.sin(LEAN)   # and level, the way that the screw leans


def inner(y):
    """Where the thread begins: at the core, or past the ends of it at the shaft."""
    return max(78.0, math.sqrt(max(0.0, 492.0 ** 2 - y * y)))


def thread(w):
    """One sheet, from the bottom of the screw to the top."""
    w.part = "thread"
    lanes = np.linspace(80, R, 17)
    turns = 2 * TOP / PITCH
    for j in range(16):
        r = (lanes[j] + lanes[j + 1]) / 2
        n = max(8, round(math.tau * r / 50))
        for i in range(int(n * turns)):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            y = -TOP + PITCH * q / math.tau
            if y > TOP or lanes[j] < inner(y) - 14:
                continue
            o, t = frame(q)
            v = t * r + Y * PITCH / math.tau
            c = o * r + Y * y
            w.plate(c, np.cross(o, v), v, (lanes[1] - lanes[0] - 3, 11, math.tau * np.linalg.norm(v) / n * 0.95), C if j == 15 else (W.BLUE if j % 3 else B) if j < 14 else B)
            if j == 11 and i % 7 == 0:
                w.sow(c + Y * 9, Y, (W.BED, W.CLIMB, W.LEDGE)[(i // 7) % 3])


def pools(w):
    """The water in each turn, as level as water is."""
    w.part = "water"
    step = 47.0
    s = PITCH * math.sin(LEAN)
    for k in range(5):
        mid = -TOP + PITCH * (0.5 + 0.5) + PITCH * (k - 0.0)     # the middle of the turn, at the lowest side
        level = -(R - 235) * math.cos(LEAN) + (mid - 0.0) * math.sin(LEAN)
        for a in range(-16, 17):
            for b in range(-16, 17):
                p = UP * level + ALONG * ((a + 0.5) * step + mid * math.cos(LEAN) + (R - 235) * math.sin(LEAN)) + Z * b * step
                x, y, z = p @ X, p @ Y, p @ Z
                r = math.hypot(x, z)
                if r > R - 30 or r < inner(y) + 30 or x > -330 or abs(y) > TOP + 60:
                    continue
                q = math.atan2(z, x) % math.tau
                turn = (y + TOP) / PITCH - q / math.tau
                if not (k + 0.09 < turn < k + 0.91):
                    continue
                w.plate(p, UP, ALONG, (step - 3, 18, step - 3), A if (a + 2 * b) % 5 else W.BLUE)


def trough(w):
    """Half a pipe, made of staves, on the low side only."""
    w.part = "trough"
    n = 26
    for i in range(n):
        q = math.pi + math.pi * 0.86 * ((i + 0.5) / n - 0.5)
        o, t = frame(q)
        for g in range(20):
            y = -TOP - 20 + (2 * TOP + 40) * (g + 0.5) / 20
            if g % 5 == 2:
                w.plate(o * 924 + Y * y, o, Y, (math.pi * 0.86 * 924 / n * 0.95, 26, 58), C)
            elif i % 5 == 2:
                w.plate(o * 914 + Y * y, o, Y, (math.pi * 0.86 * 914 / n * 0.8, 12, 62), W.BLUE)


def shaft(w):
    """The wood that it is wound on, past the core at both ends, and the handle."""
    w.part = "shaft"
    for side in (-1, 1):
        for g in range(6):
            for i in range(9):
                o, t = frame(math.tau * (i + 0.5 * (g % 2)) / 9)
                w.plate(o * 62 + Y * side * (478 + 44 * g), o, Y, (math.tau * 62 / 9 * 0.94, 12, 41), W.BLUE if g % 3 else C)
    w.part = "handle"
    o, t = frame(1.0)
    for g in range(6):
        w.plate(Y * 756 + o * (20 + 40 * g), Y, o, (40, 26, 38), C)
    for g in range(4):
        w.plate(Y * (786 + 36 * g) + o * 226, o, Y, (26, 26, 34), B)


def people(w):
    w.part = "people"
    o, t = frame(1.0)
    c = Y * 700 + o * 340
    person(w, c, UP, -o, B, C, (1.5, 1.5), 1.9)                   # the one who turns it
    for k in range(4):
        d = W.unit(Y * (0.15 - 0.1 * k) + frame(0.4 + 0.9 * k)[0])
        person(w, d * (G0 + 2), d, frame(0.4 + 0.9 * k)[1], (A, C, B, C)[k], (C, B, C, A)[k], ((0.4, 2.4), (0.3, 0.3), (1.4, 1.4), (2.6, 2.6))[k], 1.3)


def cabbages(w):
    """The field, on the high side of the core."""
    w.part = "cabbage"
    a, b = W.tangent_pair(X)
    for i in range(-4, 5):
        for j in range(-3, 4):
            d = W.unit(X * 456 + a * i * 74 + b * j * 86)
            if d @ X < 0.72:
                continue
            e, f = W.tangent_pair(d)
            for g in range(5):
                q = math.tau * g / 5 + i + j
                o = e * math.cos(q) + f * math.sin(q)
                w.plate(d * (G0 + 11) + o * 17, W.unit(o + d * 0.7), W.unit(d - o * 0.7), (21, 6, 25), A if (i + j) % 2 else C)
            w.plate(d * (G0 + 13), d, e, (15, 15, 15), W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int(math.degrees(lat) + 180) // 10 % 4 else (B, 0))


def build(w):
    people(w)
    shaft(w)
    cabbages(w)
    pools(w)
    thread(w)
    trough(w)
    core(w)
    land.first(w, "people", "handle", "shaft", "water", "thread", "trough", "cabbage", "core")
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
    "whole": look(X * 640 + Y * 60 + Z * 950, Y * 0, 106, UP),
    "side": look(-X * 420 + Z * 1060, -X * 350, 104, UP),
    "pools": look(-X * 560 - Y * 420 + Z * 700, -X * 720 + Y * 60, 106, UP),
    "inside": look(eye(2.2, 690, -230), eye(3.2, 720, -90), 112, UP),
    "top": look(X * 380 + Y * 1040 + Z * 260, Y * 500 - X * 200, 104, UP),
    "field": look(X * 900 + Y * 120 - Z * 220, X * 450, 98, UP),
}
PARTS = {"nucleus": "Auger", "membrane": "Ripples", "cytoplasm": ("Fixings", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Macrochelys", "Time", 4), ("Pipa", "Charge", 4), ("Shoebill", "Mass", 4), ("Mudskipper", "Time", 4))]
HIVES = []
