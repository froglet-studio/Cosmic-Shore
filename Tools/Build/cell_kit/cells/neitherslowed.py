"""Two winds, one going each way, and what the join between them does about it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neitherslowed"
SEED = 3210
NAME = "Neither of Them Would Slow Down"
DESCRIPTION = "The warm wind was going one way and the cold wind was going the other, and they met along a perfectly flat line, and neither of them would slow down. So the line got a ripple in it. Each wind pushed at the ripple. Start where it is still nearly flat and follow it round, and it stands up, and leans over, and curls, and then it rolls itself up like a carpet, with a layer of warm and a layer of cold all the way in to the middle. It is the same thing seven times, only later each time. The geese are going with the top one. The balloon is going with the bottom one, and has just noticed the geese. Fly into the end of a roll and round and round until there is nowhere left to go."
ORIGIN = {
    "maker": "a warm wind over a cold one, going opposite ways",
    "today": "the only seven clouds in the sky that show it",
    "needs": "a sheet that rolls up and never tears",
}
G0 = 456.0
MID = 792.0                       # the height where the two winds meet
H = W.frame([0.20, 0.95, 0.24], [0.93, -0.12, -0.35])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

ROLLS = 7
STEP = math.tau / ROLLS
WIDE = 0.62                       # half the width of the sheet, as an angle


def at(q, r, t):
    """q round, r out, t to the side."""
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(t) + Y * math.sin(t)) * r


def roll(k):
    """How big the k-th roll is, and how many times it has gone round."""
    f = k / (ROLLS - 1)
    return 58 + 148 * f ** 0.75, 0.12 + 1.75 * f


def sheet_line():
    """The join between the winds as (along, up) points, once round, one unbroken line."""
    out = []
    for k in range(ROLLS):
        big, turns = roll(k)
        c = (k + 0.5) * STEP * MID
        end = math.radians(-62)
        one = []
        for s in np.linspace(1, 0.0, 90):
            a = end - math.tau * turns * (1 - s)                  # winding in
            rho = big * (0.10 + 0.90 * s) if turns > 0.5 else big * s
            one.append((rho * math.cos(a) * 1.12, rho * math.sin(a) * (0.92 if k > 1 else 0.55)))
        one = np.array(one)
        out.append((np.concatenate([-one, one[::-1]]) + (c, 0), k))
    pts, who = [], []
    for i, (p, k) in enumerate(out):
        p2 = out[(i + 1) % ROLLS][0].copy()
        if i == ROLLS - 1:
            p2[:, 0] += math.tau * MID
        a, b = p[-1], p2[0]
        va = (p[-1] - p[-4]) / np.linalg.norm(p[-1] - p[-4]) * 170
        vb = (p2[3] - p2[0]) / np.linalg.norm(p2[3] - p2[0]) * 170
        g = np.linspace(0, 1, 26)[1:-1, None]
        join = a * (2 * g ** 3 - 3 * g ** 2 + 1) + va * (g ** 3 - 2 * g ** 2 + g) + b * (3 * g ** 2 - 2 * g ** 3) + vb * (g ** 3 - g ** 2)
        pts += [p, join]
        who += [k] * len(p) + [-1] * len(join)
    return np.concatenate(pts), who


def sheet(w):
    """Warm on the top side, cold on the under side, and the sheet itself between them."""
    p, _who = sheet_line()
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = round(d[-1] / 47)
    e = np.linspace(0, d[-1], n + 1)
    P = np.stack([np.interp(e, d, p[:, 0]), np.interp(e, d, p[:, 1])], 1)
    m = 9
    out = 1 if np.cross(Z, Y) @ X > 0 else -1                     # which side of the sheet is the warm one
    for i in range(n):
        a, b = P[i], P[i + 1]
        for j in range(m):
            t = WIDE * (2 * (j + 0.5) / m - 1)
            lean = 0.05 * math.sin(4 * t)
            p1, p2 = at(a[0] / MID + lean, MID + a[1], t), at(b[0] / MID + lean, MID + b[1], t)
            c = (p1 + p2) / 2
            v = p2 - p1
            y = W.unit(Y - W.unit(c) * (Y @ W.unit(c)))
            u = W.unit(np.cross(v, y))
            r = np.linalg.norm(c)
            wide = 2 * WIDE * r / m * 0.96
            edge = j in (0, m - 1)
            w.part = "warm"
            up = u * out
            w.plate(c + up * 7.5, u, v, (wide, 8, np.linalg.norm(v) * 0.98), C if edge or j in (3, 5) else W.BLUE if j == 4 else B)
            w.part = "cold"
            w.plate(c - up * 7.5, u, v, (wide, 8, np.linalg.norm(v) * 0.98), A if edge or j % 3 else W.BLUE)


def winds(w):
    """Long streaks, one way above and the other way below, each a little arrow."""
    for side, r, hue, go in ((1, 1068, C, 1), (-1, 520, A, -1)):
        for k in range(16 if side > 0 else 12):
            t = (-0.6 + 1.2 * ((k * 0.618) % 1))
            q0 = math.tau * k / (16 if side > 0 else 12)
            w.part = "wind"
            for g in range(6):
                q = q0 + go * g * 58 / r
                a, b = at(q, r, t), at(q + go * 0.01, r, t)
                w.plate(a, a, b - a, (7 + 2.6 * g, 6, 54), hue)
            q = q0 + go * 6.1 * 58 / r
            for z in (-1, 1):
                a = at(q - go * 0.012, r, t + z * 15 / r)
                b = at(q + go * 0.02, r, t)
                w.plate(a, a, b - a, (13, 6, 44), hue)


def birds(w):
    """Nine geese in a V, going with the warm wind."""
    w.part = "goose"
    for k in range(9):
        side = (-1) ** k * ((k + 1) // 2)
        q, t = 1.05 - abs(side) * 0.052, side * 0.055
        r = 1010
        c = at(q, r, t)
        u = W.unit(c)
        f = W.unit(at(q + 0.01, r, t) - c)
        s = np.cross(u, f)
        w.plate(c, u, f, (15, 14, 44), W.BLUE)
        w.plate(c + f * 34 + u * 3, u, f, (6, 6, 27), A)
        w.plate(c + f * 51 + u * 4, u, f, (9, 9, 11), B)
        flap = 0.45 * math.sin(k * 1.4)
        for z in (-1, 1):
            v = W.unit(s * z + u * flap - f * 0.18)
            w.plate(c + v * 25, np.cross(v, f), v, (21, 5, 34), W.BLUE)
            w.plate(c + v * 54 - f * 4, np.cross(v, f), v, (15, 5, 24), B)


def balloon(w):
    """Going with the other one."""
    c = at(3.55, 700, -0.10)
    u = W.unit(c)
    x, y = W.tangent_pair(u)
    R = 66
    w.part = "balloon"
    for j in range(8):
        lat = math.pi / 2 - 2.45 * (j + 0.5) / 8
        n = 12
        rr = R * math.cos(lat)
        for i in range(n):
            q = math.tau * i / n
            o = (x * math.cos(q) + y * math.sin(q)) * math.cos(lat) + u * math.sin(lat)
            tang = y * math.cos(q) - x * math.sin(q)
            w.plate(c + o * R, o, tang, (R * 2.45 / 8 * 0.95, 6, max(7, math.tau * rr / n * 0.95)), (B, W.BLUE, C)[(i // 2) % 3])
    w.part = "basket"
    b = c - u * 104
    for i in range(4):
        o = x * math.cos(math.tau * i / 4) + y * math.sin(math.tau * i / 4)
        w.plate(b + o * 15, o, u, (28, 5, 24), C)
        w.plate(b + o * 17 + u * 30, o, u, (4, 4, 36), W.BLUE)
    w.part = "people"
    person(w, b - u * 8, u, x, A, B, (2.8, 2.3), 0.42)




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
    ball(w, 30, 10, lambda lat, q: (W.BLUE, 0) if (round(lat * 9) + round(q * 3)) % 7 else (A, 3))


def ground(w):
    """Those who came outside to look."""
    w.part = "people"
    for k in range(9):
        q = 5.6 + 0.17 * (k % 5) + 0.05 * (k > 4)
        t = -0.12 + 0.2 * (k > 4)
        u = at(q, 1, t)
        person(w, u * (G0 + 3), u, at(q + 0.3, 1, t) if k % 2 else at(q - 0.3, 1, t), (A, B, C)[k % 3], (B, C, A)[k % 3], ((2.6, 0.2), (0.3, 0.3), (2.3, 2.3))[k % 3], 1.15)
    for k in range(14):                                           # a row of poplars, all bent the same way
        q = 2.2 + 0.075 * k
        u = at(q, 1, 0.22)
        lean = W.unit(at(q - 0.1, 1, 0.22) - u)
        p = u * G0
        w.part = "poplar"
        for g in range(5):
            v = W.unit(u + lean * 0.13 * g)
            for j in range(5):
                a = math.tau * j / 5
                e, f = W.tangent_pair(v)
                o = e * math.cos(a) + f * math.sin(a)
                w.plate(p + v * 15 + o * (13 - 2.2 * abs(g - 1.6)), o, v, (15 - 2 * abs(g - 1.6), 6, 27), A if (g + j) % 3 else C)
            p = p + v * 28


def build(w):
    birds(w)
    balloon(w)
    ground(w)
    winds(w)
    sheet(w)
    core(w)
    land.first(w, "people", "goose", "basket", "balloon", "poplar", "warm", "cold", "wind", "core")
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




_l = (ROLLS - 0.5) * STEP
_m = (ROLLS - 2.5) * STEP
SHOTS = {
    "whole": look(at(_l - 1.0, 1080, 1.25), at(_l - 0.6, 500, 0.0), 106, Y),
    "end": look(at(_l, MID + 10, 1.02) * 1.05, at(_l, MID, 0.0), 92, at(_l, 1, 0)),
    "inside": look(at(_l - 0.05, MID + 118, 0.40), at(_l + 0.10, MID - 40, -0.2), 112, at(_l, 1, 0)),
    "row": look(at(_m + 1.9, 930, 0.98), at(_m + 0.3, 780, 0.1), 98, at(_m + 1.2, 1, 0.5)),
    "geese": look(at(1.35, 1060, 0.30), at(0.80, 990, -0.05), 92, at(1.1, 1, 0)),
    "below": look(at(5.45, 540, -0.05), at(6.0, 700, 0.10), 104, at(5.6, 1, 0)),
}
PARTS = {"nucleus": "Signposts", "membrane": "Cilia", "cytoplasm": ("Northbyabit", "streams"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapejara", "Time", 2), ("Merops", "Mass", 4), ("Owlfly", "Space", 4), ("Archaeopteryx", "Charge", 4), ("Nyctosaurus", "Space", 4))]
HIVES = []
