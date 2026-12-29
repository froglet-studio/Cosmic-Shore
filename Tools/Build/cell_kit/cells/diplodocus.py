"""A diplodocus standing over the core, with its head at one end of the cell and its tail at the other.

Somebody has trodden on the tail. It has not heard yet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "diplodocus"
SEED = 1155
NAME = "It Will Hear About It Shortly"
DESCRIPTION = "It is the longest thing that ever walked about. If something treads on the end of its tail, the news has to go all the way up the back, and all the way up the neck, and by the time it gets there whoever it was has said sorry and gone. It is having its lunch. It is standing over the core, which it took for a rock. Fly up the tail with the news and see if you can get there first, along the back, down the neck, and tell it yourself. Then come home underneath, between the legs."
PARTS = {"nucleus": "Dinohall", "membrane": "Herds", "cytoplasm": ("Pappus", "even"), "sky": "Apointtomake"}
ORIGIN = {
    "maker": "a living diplodocus on a flood plain",
    "today": "a creature knows at once what is happening to it",
    "needs": "a creature so long that it takes a while to hear from its own tail",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLAIN, BEAST, SPINE = W.TEAMS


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


def beast(w):
    P = curve([at(-470, -790, 640), at(-800, -700, 330), at(-960, -420, 40), at(-880, 0, -90), at(-640, 400, -60), at(-330, 610, 0), at(0, 665, 0), at(320, 610, 0), at(640, 430, 60), at(860, 80, 130), at(920, -300, 260), at(820, -590, 420), at(640, -700, 560), at(500, -700, 660)], 600, 1080)
    prof = [(0, 9), (0.14, 26), (0.28, 84), (0.38, 190), (0.47, 245), (0.56, 215), (0.65, 120), (0.8, 66), (1, 54)]
    b = B.Body(B.path(P), [(s, 0.92 * v) for s, v in prof], prof, back=Y)
    n = len(P)

    def look(s, f, i, q):
        if i % 6 == 5:
            return ("beast", W.BLUE)
        return ("belly", W.BLUE) if (abs(f) > 2.6 and i % 2) else ("beast", BEAST)
    skin(w, b, n, 52, 8, look)
    for i in range(2, n - 2):                                              # a row of spines, end to end
        s = (i + 0.5) / n
        g = W.unit(P[i + 1] - P[i]); u = W.unit(P[i] - g * (P[i] @ g))
        h = 0.32 * b.tall(s) + 26
        w.part = "spine"
        for j in range(2):
            w.plate(hold(b.path(s) + u * (b.tall(s) + 12 + h * (0.35 + 0.55 * j)), 480, 1134), W.unit(np.cross(u, g)), u, (62 - 16 * j, 46, h * 0.55), W.BLUE if i % 4 == 0 else SPINE)
    return b, P


def head(w, P):
    F = W.unit(P[-1] - P[-4]); F = W.unit(F + at(0, -0.35, 0.3)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    h = P[-1] + F * 60 + V * 16
    w.part = "head"
    for i in range(8):
        t = i / 7; a = 84 - 22 * t; c = 78 - 40 * t
        for q in range(12):
            f = q / 12 * math.tau; o = S_ * math.cos(f) + V * math.sin(f)
            w.plate(hold(h + F * (-50 + 34 * i) + S_ * math.cos(f) * a + V * math.sin(f) * c, 480, 1136), o, F, (math.tau * a / 12 * 0.86, 20, 30), W.BLUE if i in (2, 7) else BEAST)
    for q in range(5):                                                     # teeth like pencils, only in front
        w.part = "tooth"
        w.rod([hold(h + F * (206 + 4 * j) + S_ * (q - 2) * 24 - V * (6 + 22 * j), 480, 1136) for j in range(3)], 15, 15, 24, W.BLUE, normal=F)
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.4)
        w.part = "eye"
        w.plate(hold(h + S_ * m * 88 + V * 34 + F * 26, 480, 1138), o, V, (56, 24, 56), SPINE)
        w.plate(hold(h + S_ * m * 110 + V * 42 + F * 26, 480, 1138), o, V, (24, 18, 24), W.BLUE)
    for i in range(16):                                                    # lunch
        a = i * W.GOLDEN; r = 40 + 26 * math.sqrt(i)
        c = h + F * 250 + at(r * math.cos(a), -70, 0.5 * r * math.sin(a))
        w.part = "lunch"
        w.rod([hold(c + at(10 * math.sin(i) * j, 30 * j, 6 * j), 480, 1134) for j in range(4)], 26, 14, 29, lambda j, *_: W.BLUE if j == 1 else PLAIN, normal=Z, taper=lambda t: 1.2 - 0.9 * t)


def legs(w):
    for m, x in ((-1, -400), (1, 400)):
        for z in (-1, 1):
            R = curve([at(x * 0.86, 470, 130 * z), at(x * 1.18, 180, 250 * z), at(x * 1.22, -150, 330 * z), at(x * 1.16, -480, 330 * z), at(x * 1.16, -790, 330 * z)], 500, 1000)
            k = [(0, 170), (0.3, 130), (0.6, 92), (0.92, 92), (1, 112)]
            skin(w, B.Body(B.path(R), k, k, back=Z), len(R), 50, 8, lambda s, f, i, q: ("leg", W.BLUE if i % 6 == 5 else BEAST))
            for q in range(-1, 2):
                w.part = "nail"
                w.plate(hold(R[-1] + at(q * 52, 6, 116 - 14 * abs(q)), 480, 1130), W.unit(at(q * 0.5, 0.2, 1)), Y, (46, 44, 70), SPINE)


def plain(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 790 * math.sqrt((i + 0.5) / 420)
        x, z = r * math.cos(a), r * math.sin(a)
        y = -850 + 20 * math.sin(x * 0.01) + 16 * math.cos(z * 0.013)
        p = at(x, y, z)
        if np.linalg.norm(p) > 1118:
            continue
        w.part = "plain"
        w.plate(p, W.unit(Y + 0.12 * at(math.sin(i), 0, math.cos(i))), Z, (72, 13, 72), W.BLUE if i % 7 == 0 else PLAIN)
    for k in range(5):                                                     # where somebody has been, and gone off again
        for m in (-1, 1):
            w.part = "print"
            for t in range(3):
                w.plate(hold(at(-330 + 95 * k + 14 * m, -816, 640 - 90 * k + 34 * m) + at((t - 1) * 20, 0, 14 - 10 * abs(t - 1)), 480, 1110), Y, at((t - 1) * 0.5, 0, 1), (18, 40, 46), SPINE)
    for k in range(11):
        a = k * W.GOLDEN + 0.4; r = 700
        c = at(r * math.cos(a), -800, r * math.sin(a) * 0.8 - 80)
        for f in range(7):
            d = W.unit(at(math.cos(f / 7 * math.tau), 1.1, math.sin(f / 7 * math.tau)))
            w.part = "tuft"
            w.rod([hold(c + d * 32 * j - Y * 3.0 * j * j, 480, 1130) for j in range(5)], 34, 13, 31, lambda j, *_: W.BLUE if j == 1 else PLAIN, normal=Y, taper=lambda t: 1.2 - 0.9 * t)


def build(w):
    b, P = beast(w)
    head(w, P)
    legs(w)
    plain(w)
    B.first(w, "eye", "tooth", "head", "nail", "spine", "leg", "beast", "belly", "print", "lunch", "tuft", "plain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, -20, 0).tolist(), "fov": 120},
    "head": {"pos": at(860, -260, 1010).tolist(), "target": at(620, -640, 560).tolist(), "fov": 88},
    "along": {"pos": at(-1080, 260, 360).tolist(), "target": at(0, 340, 0).tolist(), "fov": 108},
    "under": {"pos": at(-240, -560, 980).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stegosaur", "Mass"), ("Dragonfly", "Charge"), ("Archaeopteryx", "Time"), ("Pterosaur", "Space"))]
HIVES = []
