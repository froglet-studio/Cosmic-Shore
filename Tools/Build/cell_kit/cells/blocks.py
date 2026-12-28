"""You know the one. It has been a while.
"""
import math

import numpy as np

import land
import world as W

KEY = "blocks"
SEED = 2207
NAME = "Waiting for the Long One"
DESCRIPTION = "Six wells stand on the core with bricks piled in the bottom of them, and more bricks coming down, turning as they come. Everything has been packed in tight, but for one slot down the side, exactly one wide and four deep. It has been kept clear on purpose for a very long time. Fly down it, along under the overhang, and look up. There is a long one in the air over one of the wells. It is not the well you are in."
ORIGIN = {
    "maker": "seven shapes, and somebody who cannot stop at one",
    "today": "whatever lands here stays wherever it happened to land",
    "needs": "shapes that would fit perfectly, in some other order",
}
G0 = 456.0
H = W.frame([0.28, 0.88, 0.38], [0.93, -0.32, 0.06])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((0, 1, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, -1, 0))]
S = 46.0                                                         # one square
COLS, DEEP = 8, 3                                                # across and front to back
A, B, C = W.TEAMS
SHAPES = {
    "I": (((0, 0), (0, 1), (0, 2), (0, 3)), C), "O": (((0, 0), (1, 0), (0, 1), (1, 1)), C), "T": (((0, 0), (1, 0), (2, 0), (1, 1)), B),
    "L": (((0, 0), (0, 1), (0, 2), (1, 0)), A), "J": (((1, 0), (1, 1), (1, 2), (0, 0)), B), "S": (((0, 0), (1, 0), (1, 1), (2, 1)), A), "Z": (((1, 0), (2, 0), (0, 1), (1, 1)), C),
}
#  what is already down, from the top row to the bottom. A dot is air, and the letters are pieces.
WELLS = (
    ("......b.", ".aa..bbb", ".acccabb", ".bbcaabc", ".abbbacc"),
    ("bb......", "ccba....", "ccbaaa..", "abbbcca.", "aaabbcc."),
    (".....cc.", "aa...cc.", "abbbaaa.", "aabccba.", "ccbccbb."),
    ("........", ".cca....", ".bccab..", ".baaabb.", ".bbccccb"),
    ("...a....", ".aaabb..", ".ccbbccb", ".accbbcb", ".aaaccbb"),
    ("cc....a.", "ccb.aaa.", "bbbaacc.", "abccabb.", "aaaccbb."),
)
HUES = {"a": A, "b": B, "c": C}


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.9 * k + 0.3
    return d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)


def cube(w, c, x, y, u, hue, near):
    """Four sides, a lid and a stud. near holds the directions in which another square of the same brick stands."""
    h = S / 2 - 4
    for o, t in ((x, u), (-x, u), (u, x), (-u, x)):
        if any(o @ n > 0.9 for n in near):
            continue
        w.plate(c + o * h, o, t, (DEEP * S * 0.94, 7, S * 0.90), hue)
    for z in (-1, 1):
        w.plate(c + y * z * (DEEP * S / 2 - 6), y, u, (S * 0.93, 7, S * 0.93), hue)
        w.plate(c + y * z * (DEEP * S / 2 + 3), y, u, (S * 0.42, 6, S * 0.42), W.BLUE)


def brick(w, name, c, x, y, u, turn):
    cells, hue = SHAPES[name]
    mx, my = np.mean([p[0] for p in cells]), np.mean([p[1] for p in cells])
    ax = x * math.cos(turn) + u * math.sin(turn)
    up = u * math.cos(turn) - x * math.sin(turn)
    for i, j in cells:
        near = [ax * a + up * b for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) in cells]
        cube(w, c + ax * (i - mx) * S + up * (j - my) * S, ax, y, up, hue, near)


#         which one, how far along, how high, how far round it has got
FALLING = (
    (("I", 0.4, 510, 1.25), ("T", -1.6, 470, 0.5)),
    (("S", 1.0, 470, 0.35), ("O", -1.2, 400, 0.0)),
    (("L", -1.5, 450, 1.9), ("Z", 1.3, 550, 0.6)),
    (("J", 0.3, 470, 2.6), ("S", 1.8, 400, 0.0)),
    (("Z", -1.0, 510, 0.9), ("T", 1.2, 440, 3.14)),
    (("O", 1.3, 450, 0.4), ("L", -0.6, 560, 0.8)),
)


def well(w, k):
    d, x, y = axes(k)
    P = lambda i, j, h: d * (G0 + h) + x * i + y * j
    w.part = "stack"
    rows = WELLS[k]
    n = len(rows)
    at = lambda r, c: rows[r][c] if 0 <= r < n and 0 <= c < COLS else "."
    for r in range(n):
        for c in range(COLS):
            ch = rows[r][c]
            if ch == ".":
                continue
            near = [v for v, o in ((x, at(r, c + 1)), (-x, at(r, c - 1)), (d, at(r - 1, c)), (-d, at(r + 1, c))) if o == ch]
            cube(w, P((c - (COLS - 1) / 2) * S, 0, 14 + S * (n - 1 - r + 0.5)), x, y, d, HUES[ch], near)
    w.part = "falling"
    for name, along, high, turn in FALLING[k]:
        brick(w, name, P(along * S, 0, high), x, y, d, turn)
        for i in (-1, 0, 1):                                     # the air it has just come through
            for j in range(2 if high < 450 else 1):
                w.part = "whoosh"
                w.plate(P(along * S + i * 34, 0, high + 112 + 42 * j - 12 * abs(i)), y, d, (6, 6, 36), W.BLUE)
        w.part = "falling"
    w.part = "well"                                              # two sides and a floor, open front and back
    wide = COLS * S / 2 + 13
    for z in (-1, 1):
        for h in range(9):
            for j in (-1, 0, 1):
                w.plate(P(z * wide, j * 47, 26 + 47 * h), x, d, (43, 9, 44), W.BLUE if (h + j) % 2 else B if h == 8 else W.BLUE)
        for j in (-1, 1):
            w.plate(P(z * wide, j * 76, 214), y, d, (20, 9, 416), A)
    for i in range(COLS):
        for j in (-1, 0, 1):
            w.plate(P((i - (COLS - 1) / 2) * S, j * 47, 4), d, x, (43, 8, 43), W.BLUE)


def ground(w):
    """A board of squares, going on for ever, which is a nice thing to have found out about it."""
    w.part = "ground"
    Y = H[:, 1]
    m = 44
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 42))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (H[:, 0] * math.cos(q) + H[:, 2] * math.sin(q)) * math.cos(lat)
            g = H[:, 2] * math.cos(q) - H[:, 0] * math.sin(q)
            n = (3 * i + 7 * j) % 23
            w.plate(d * (G0 - 16), d, g, (math.pi * G0 / m * 0.88, 8, math.tau * r / c * 0.88), (A, B, C)[n] if n < 3 else W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(6):
        well(w, k)
    ground(w)
    land.first(w, "falling", "stack", "well", "whoosh", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def face(k, away=520, h=330, th=280, side=60, fov=88):
    d, x, y = axes(k)
    return look(d * (G0 + h) + y * away + x * side, d * (G0 + th), fov, d)


D0, X0, Y0 = axes(0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1000, "distance": 0.98, "centreOrigin": True, "fov": 66},
    "well": face(0),
    "stack": face(2, 400, 250, 160, -110),
    "slot": look(D0 * (G0 + 330) - X0 * 3.5 * S, D0 * (G0 + 20) - X0 * 3.45 * S, 92, Y0),
    "turning": face(3, 340, 560, 470, 150),
    "behind": face(4, -480, 420, 260, 90),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Clockwork", "cytoplasm": ("Splinter", "streams"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Beetle", "Mass", 4), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
