"""A Hercules beetle that has picked up the core between its two horns.

The horns are for picking up other beetles. There was nobody about.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "herculesbeetle"
SEED = 1161
NAME = "He Is Only Moving It"
DESCRIPTION = "One horn comes over the top and the other comes up from below, and what they are for is picking somebody up and putting him down off the branch. It is all quite polite. This time there was nobody else on the branch, and there was the core, so he has picked that up. He has not thought about where to put it. Come in between the horns, over his shoulders, and down along his back."
PARTS = {"nucleus": "Holdstillsir", "membrane": "Airyinhere", "cytoplasm": ("Antsforsupper", "layers"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "a living Hercules beetle on a rotten bough",
    "today": "horns are for fighting with",
    "needs": "a creature that settles things by picking the other one up and moving him",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOUGH, CASE, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


X, Z = X * 0.765 + Z * 0.644, Z * 0.765 - X * 0.644                        # turned, so that its side is toward the way in


def horns(w):
    top = curve([at(700, 215, -70), at(560, 430, -20), at(330, 625, 30), at(20, 715, 60), at(-300, 650, 80), at(-520, 455, 80), at(-560, 320, 80)], 500, 1080, 40)
    low = curve([at(640, -190, 40), at(470, -430, 70), at(200, -575, 90), at(-120, -590, 100), at(-370, -470, 100), at(-480, -330, 100)], 500, 1080, 40)
    for P, a, b, tag, up in ((top, 125, 34, "top horn", 1), (low, 88, 30, "low horn", -1)):
        k = [(0, a), (0.45, a * 0.62), (0.85, b * 1.15), (1, b * 0.8)]
        skin(w, B.Body(B.path(P), k, k), len(P), 40, 20, lambda s, f, i, q, tag=tag: (tag, W.BLUE if i % 6 == 5 else HORN))
    n = len(top)
    for j, m in ((int(n * 0.56), 1), (int(n * 0.74), 1)):                    # two teeth on the inside of the long one
        d = -W.unit(top[j])
        w.part = "tooth"
        for k in range(3):
            w.plate(hold(top[j] + d * (56 + 26 * k), 478, 1100), Z, d, (56 - 15 * k, 44 - 8 * k, 25), HORN if k < 2 else W.BLUE)
    for m in (-1, 1):
        j = int(len(low) * 0.62)
        d = W.unit(at(0, 0.75, m * 0.7))
        w.part = "tooth"
        for k in range(3):
            w.plate(hold(low[j] + d * (48 + 26 * k), 478, 1100), Z, d, (48 - 13 * k, 38 - 8 * k, 25), HORN if k < 2 else W.BLUE)
    for i in range(3, int(n * 0.66)):                                      # a brush of hair all along under it
        d = -W.unit(top[i])
        g = W.unit(top[i + 1] - top[i - 1])
        for m in (-1, 1):
            q = top[i] + d * (np.interp(i / n, [0, 0.45, 0.85], [125, 78, 40]) + 34) + np.cross(d, g) * 20 * m
            if np.linalg.norm(q) > 478:
                w.part = "brush"
                w.plate(q, np.cross(d, g), d, (13, 13, 40), W.BLUE if i % 2 else BOUGH)


def beetle(w):
    P = [at(690, -10, 10), at(715, -10, -170), at(700, -30, -330)]
    b = B.Body(B.path(P), [(0, 70), (0.12, 150), (0.3, 218), (0.7, 262), (1, 240)], [(0, 70), (0.12, 150), (0.3, 212), (0.7, 235), (1, 215)], back=Y)
    skin(w, b, 7, 62, 26, lambda s, f, i, q: ("shoulder", W.BLUE if i == 6 or (i == 3 and q % 2) else HORN))
    E = B.path([at(690, -35, -385), at(590, -60, -600), at(440, -90, -930)])
    k = [(0, 235), (0.12, 278), (0.5, 288), (0.8, 225), (0.94, 130), (1, 60)]
    b = B.Body(E, k, [(0, 200), (0.12, 235), (0.5, 240), (0.8, 185), (0.94, 105), (1, 50)], back=Y)

    def case(s, f, i, q):
        if abs(f) < 0.13:
            return ("case", W.BLUE)                                        # where the two halves meet
        if abs(f) > 2.0:
            return ("belly", W.BLUE if i % 2 else HORN)
        return ("case", W.BLUE if (i * 5 + q * 3) % 13 == 0 else CASE)     # spots, no two beetles alike
    skin(w, b, 14, 54, 24, case)
    h = at(600, -70, 95)
    w.part = "head"
    ball(w, h, (Z, Y, -X), (118, 106, 108), 74, (42, 24, 42), HORN)
    for m in (-1, 1):
        o = W.unit(at(-0.25, 0.25, m))
        w.part = "eye"
        w.plate(hold(h + o * 126, 480, 1100), o, Y, (62, 28, 62), CASE)
        w.plate(hold(h + o * 150, 480, 1100), o, Y, (26, 20, 26), W.BLUE)
        T = curve([h + o * 110 - Y * 50, h + at(40, -80, m * 220), h + at(-40, -40, m * 330)], 480, 1100, 34)
        w.part = "feeler"
        w.rod(T, 24, 20, 32, HORN, normal=Y)
        for k in (-1, 0, 1):
            w.plate(T[-1] + at(-20, 30 * k, m * 34), W.unit(at(0, 1, 0.3 * k)), Z, (24, 14, 58), W.BLUE)


def legs(w):
    J = (  # shoulder, elbow, wrist, toe
        (at(700, -150, 110), at(640, -330, 330), at(480, -640, 300), at(330, -770, 270)),
        (at(640, -200, -80), at(560, -330, -320), at(420, -640, -330), at(240, -760, -300)),
        (at(850, -130, -300), at(1010, -90, -180), at(880, -560, 60), at(720, -790, 60)),
        (at(560, -230, -420), at(330, -420, -560), at(230, -700, -560), at(60, -790, -480)),
        (at(760, -200, -520), at(850, -330, -560), at(650, -720, -520), at(500, -800, -420)))
    for a, b, c, d in J:
        for p, q, t in ((a, b, 78), (b, c, 58), (c, d, 34)):
            L = np.linalg.norm(q - p); n = max(3, int(L / 40))
            w.part = "leg"
            w.rod([hold(p + (q - p) * j / n, 480, 1130) for j in range(n + 1)], t, t * 0.8, L / n * 0.92, lambda j, *_, n=n: W.BLUE if j == n - 1 else HORN, normal=Z)
        w.part = "leg"
        for m in (-1, 1):                                                  # hooks to hold on with
            g = W.unit(d - c)
            w.plate(hold(d + g * 24 + np.cross(Y, g) * m * 26, 480, 1130), Y, W.unit(g + np.cross(Y, g) * m * 0.6), (18, 18, 58), W.BLUE)


def bough(w):
    P = curve([at(1010, -560, -40), at(640, -880, -160), at(180, -905, -120), at(-330, -880, -40), at(-800, -640, 60), at(-1000, -330, 0)], 700, 1000, 52)
    k = [(0, 105), (0.3, 142), (0.7, 118), (1, 62)]
    skin(w, B.Body(B.path(P), k, k, back=Y), len(P), 50, 24, lambda s, f, i, q: ("bough", W.BLUE if (q * 3 + i // 3) % 8 == 0 else BOUGH))
    for i in (9, 19, 26, 33):                                              # brackets of fungus along the side
        if i >= len(P):
            continue
        o = W.unit(at(0, 0.35, 1))
        for r in range(3):
            for q in range(5 + 2 * r):
                a = (q + 0.5) / (5 + 2 * r) * math.pi
                d = W.unit(P[min(i + 1, len(P) - 1)] - P[i - 1]) * math.cos(a) + Z * math.sin(a)
                w.part = "bracket"
                w.plate(hold(P[i] + o * 90 + Y * 40 + d * (46 + 44 * r), 480, 1130), Y, d, (40, 18, 40), CASE if r < 2 else W.BLUE)


def build(w):
    beetle(w)
    horns(w)
    legs(w)
    bough(w)
    B.first(w, "eye", "tooth", "top horn", "low horn", "head", "feeler", "shoulder", "leg", "case", "belly", "brush", "bracket", "bough")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(752, 40, 893).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "grip": {"pos": at(-760, 120, 820).tolist(), "target": at(260, 40, 0).tolist(), "fov": 108},
    "back": {"pos": at(260, 820, -760).tolist(), "target": at(560, 0, -300).tolist(), "fov": 112},
    "under": {"pos": at(-420, -260, 1010).tolist(), "target": at(300, 120, -60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StagBeetle", "Mass"), ("Firefly", "Charge"), ("Centipede", "Time"), ("Moth", "Space"))]
HIVES = []
