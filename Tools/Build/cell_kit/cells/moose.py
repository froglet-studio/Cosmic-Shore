"""A moose up to its neck in a lake, with the core between its antlers and most of a pond on its head.

It had its head under a moment ago. It has not noticed.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moose"
SEED = 1077
NAME = "You Have Something on Your Antlers"
DESCRIPTION = "A moose will put its whole head under a lake to get at the roots, and come up wearing the lake. This one has come up with weed all over it, a frog, and the core sitting between its antlers. It is chewing. Nobody has liked to say anything. Fly up between the antlers, under the weed, and round past that nose."
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Oneleg", "cytoplasm": ("Lilypond", "streams"), "sky": "Hehasgotone"}
ORIGIN = {
    "maker": "a living moose and the bottom of the lake",
    "today": "a crystal stays where the cell put it",
    "needs": "a creature that carries things off by accident: whatever is loose where it feeds ends up on its head, and is set down somewhere else",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, WEED, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def face(w):
    """From in front: a very long face with a very large nose, coming up out of the water at us."""
    top, end = at(0, -480, 330), at(0, -880, 560)
    F = W.unit(end - top)
    b = B.Body(B.path(np.array(B.bezier([top - F * 40, at(0, -560, 420), at(0, -700, 520), end], 40))), [(0, 150), (0.18, 186), (0.45, 134), (0.68, 140), (0.9, 172), (1, 150)], [(0, 120), (0.2, 146), (0.5, 122), (0.75, 140), (0.92, 146), (1, 118)], back=Z)
    skin(w, b, 12, 44, 13, lambda s, f, i, q: ("face", W.BLUE if s > 0.80 and (i + q) % 3 == 0 else HIDE))
    c, z, o, s_ = b.frame(1.0)
    w.part = "nose"
    ball(w, c - z * 10, (s_, o, z), (146, 114, 66), 74, (40, 18, 40), HIDE, keep=lambda d: d[2] > 0.1)
    for m in (-1, 1):
        w.part = "nostril"
        w.ring(c + z * 62 + s_ * m * 72 + o * 18, W.unit(z + s_ * m * 0.5), 34, 18, 28, 26, HORN, face="axis")
        e, ez, eo, es = b.frame(0.24)
        w.part = "eye"
        n_ = W.unit(es * m * 0.75 + eo * 0.6 + ez * 0.35)
        w.ring(e + n_ * 176, n_, 46, 26, 30, 26, HORN, face="axis")
        w.ring(e + n_ * 182, n_, 16, 16, 16, 30, W.BLUE, face="axis")
        w.part = "ear"
        r = e - ez * 120 + es * m * 170 + eo * 60
        d = W.unit(es * m + eo * 0.25 - ez * 0.1)
        for j in range(5):
            wide = (44, 66, 70, 54, 28)[j]
            for u in (-1, 1):
                w.plate(hold(r + d * (20 + 42 * j) + np.cross(ez, d) * u * wide * 0.5, 440, 1130), ez, d, (wide * 0.9, 18, 39), HIDE)
    # what hangs under its chin, and weed out of the corner of its mouth
    c, z, o, s_ = b.frame(0.72)
    for m in (-1, 0, 1):
        w.part = "chewed"
        P = [hold(c + s_ * m * 120 - o * 130 + z * (30 * abs(m)) - Y * 46 * k + X * 22 * math.sin(k + m), 500, 1130) for k in range(6)]
        w.rod(P, 26, 16, 42, WEED, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
    return b


def antlers(w):
    """Two hands, held up and open on each side of the core."""
    for m in (-1, 1):
        beam = [at(m * 150, -520, 100), at(m * 360, -500, 60), at(m * 560, -330, 10), at(m * 660, -120, -40)]
        tube(w, beam, [(0, 62), (1, 78)], [(0, 58), (1, 46)], 13, 36, lambda s, f, i, q: ("beam", W.BLUE if (i + q) % 6 == 0 else HORN), back=Z, lo=470, hi=1100, thick=18)
        c = at(m * 775, 290, -40)                                           # the palm: a shallow dish turned to the core
        n = W.unit(at(-m * 0.34, -0.12, 0.93))
        up = W.unit(at(m * 0.42, 1, 0.0) - n * (at(m * 0.42, 1, 0.0) @ n))
        sd = np.cross(n, up)
        for row in range(-9, 10):
            for col in range(-7, 8):
                x, y = 54 * (col + 0.5 * (row % 2)), 50 * row
                e = 1 - ((y + 40) / 470) ** 2
                if e <= 0 or abs(x) > 300 * math.sqrt(e) * (0.72 + 0.28 * (y + 380) / 760):
                    continue
                p = c + sd * x + up * y + n * 0.00090 * (x * x + 0.5 * y * y)
                nn = W.unit(n - sd * 0.0018 * x - up * 0.0009 * y)
                w.part = "palm"
                w.plate(hold(p, 470, 1130), nn, up, (47, 10, 44), W.BLUE if (row * 3 + col * 5) % 13 == 0 else HORN)
        for j in range(9):                                                 # the points
            a = -0.95 + 0.315 * j
            d = W.unit(up * math.cos(a) + sd * m * math.sin(a) * 1.0 + n * 0.34)
            root = c + up * (math.cos(a) * 385 - 30) + sd * m * math.sin(a) * 310 + n * 60
            w.part = "point"
            w.rod([hold(root + d * L + n * 0.0007 * L * L, 470, 1138) for L in range(26, 270 if j % 2 else 210, 38)], 54, 26, 36, HORN, normal=n, taper=lambda t: 1.15 - 0.75 * t)


def weed(w):
    """The lake. It goes from one antler to the other and hangs down in front."""
    for j in range(11):
        z = -330 + 66 * j
        a, b_ = at(-640 + 24 * (j % 3), 560 - 26 * (j % 4), 60 + 0.25 * z), at(640, 540 + 30 * (j % 3), 70 + 0.25 * z)
        sag = 660 + 34 * math.sin(j * 1.7)
        if j in (4, 6, 9):                                                     # over the top, in swags
            P = [hold(p, 474 + 14 * (j % 4), 1125) for p in B.bezier([a, at(-330, sag + 60, z * 0.9), at(330, sag + 40, z * 0.9), b_], 50)]
            w.part = "weed"
            w.rod(W.resample(np.array(P), 44), 30, 24, 38, W.BLUE if j % 6 == 0 else WEED)
            R = W.resample(np.array(P), 88)
            for i, p in enumerate(R[1:-1]):
                g = W.unit(R[i + 2] - R[i])
                for u in (-1, 1):
                    w.part = "leaf"
                    w.plate(hold(p + np.cross(W.unit(p), g) * u * 44, 450, 1135), W.unit(p), W.unit(np.cross(W.unit(p), g) * u + g * 0.7), (24, 22, 56), WEED)
        for m, r in ((-1, a), (1, b_)):                                    # and down the outside of each antler
            n = 5 + (j * 5) % 7
            P = [hold(at(m * (520 + 44 * j + 10 * math.sin(k + j)), 90 + 14 * j - 46 * k, 90 + 0.05 * z + 14 * math.sin(1.3 * k + j)), 500, 1120) for k in range(n)]
            w.part = "drip"
            w.rod(P, 24, 15, 41, WEED if (j + (m > 0)) % 4 else W.BLUE, taper=lambda t: 1.2 - 0.6 * t)


def frog(w, c, U, F):
    S_ = np.cross(U, F)
    w.part = "frog"
    ball(w, c, (S_, U, F), (62, 46, 74), 44, (28, 18, 28), lambda q, d: W.BLUE if d[1] < -0.3 else HIDE)
    for m in (-1, 1):
        w.part = "frog eye"
        ball(w, c + S_ * m * 34 + U * 44 + F * 34, (S_, U, F), (19, 19, 19), 9, (17, 16, 17), HORN)
        w.part = "frog leg"
        w.rod([hold(c + S_ * m * x + F * z - U * 26, 450, 1138) for x, z in ((66, -50), (100, -20), (112, 18))], 24, 20, 35, HIDE, normal=U)


def lake(w):
    """It is standing in it."""
    for r in range(6):
        R = 420 + 78 * r
        n = int(math.tau * R / 120)
        for i in range(n):
            a = (i + 0.5 * (r % 2)) / n * math.tau
            p = at(R * math.cos(a), -900 + 12 * math.sin(3 * a + r) + 0.0 * r, 250 + R * math.sin(a) * 0.8)
            if np.linalg.norm(p) > 1130 or np.linalg.norm(p) < 480 or (abs(p @ X) < 300 and p @ Z > 200):
                continue
            w.part = "ripple"
            w.plate(p, Y, W.unit(at(-math.sin(a), 0, math.cos(a) * 0.8)), (26, 10, 92), W.BLUE if r % 2 else WEED)


def build(w):
    face(w)
    antlers(w)
    frog(w, at(330, 760, 90), W.unit(at(0.36, 0.9, 0.1)), W.unit(at(-0.2, 0.0, 1)))
    weed(w)
    lake(w)
    B.first(w, "eye", "frog eye", "frog", "frog leg", "nostril", "nose", "face", "ear", "point", "beam", "palm", "chewed", "weed", "leaf", "drip", "ripple")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, -300, 1110).tolist(), "target": at(0, -520, 200).tolist(), "fov": 108},
    "antler": {"pos": at(-160, 520, 900).tolist(), "target": at(560, 120, 0).tolist(), "fov": 106},
    "above": {"pos": at(-200, 1100, 220).tolist(), "target": at(0, 0, 60).tolist(), "fov": 110},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moose", "Mass"), ("Mayfly", "Time"), ("Goose", "Space"), ("Backswimmer", "Charge"))]
HIVES = []
