"""A mantis shrimp that has just hit the core, or is just about to. It is over too quickly to say.

Its club goes off like a small gun and boils the water in front of it. It has been known to come through the side of a tank.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mantisshrimp"
SEED = 757
NAME = "Do Not Tap on the Glass"
DESCRIPTION = "A mantis shrimp has unfolded one club and let the core have it. The rings between them are the water boiling. Fly through the rings, over the club and up to the eyes, which are on stalks and each looking at a different part of you; then down the back to the fan of the tail. It has another club."
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Mangrove", "cytoplasm": ("Lobsterpot", "even"), "sky": "Notontheboilnow"}
ORIGIN = {
    "maker": "a living mantis shrimp and a snail that had thought it was safe in there",
    "today": "a shield is broken by going through it often enough",
    "needs": "a hammer: a creature that hits one prism once, so hard that the ones behind it go too, and then has to fold up and wait before it can do it again",
}
Y = W.unit(np.array([0.0, 0.98, 0.18]))
Z = W.unit(np.array([0.18, 0.0, -0.98]) - Y * (np.array([0.18, 0.0, -0.98]) @ Y))
X = np.cross(Y, Z)
SHELL, FRILL, CLUB = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def shrimp(w):
    b = tube(w, (at(-800, -230, -60), at(-700, -640, -40), at(-120, -930, 0), at(420, -780, 0), at(800, -400, -30), at(860, -150, -40)), [(0, 120), (0.15, 158), (0.32, 160), (0.8, 150), (1, 110)], [(0, 112), (0.15, 140), (0.32, 124), (0.8, 110), (1, 74)], 42, 46,
             lambda s, f, i, q: ("carapace", W.BLUE if i in (4, 9) or (i + q) % 7 == 0 and abs(f) < 1 else SHELL) if s < 0.27 else ("belly", FRILL) if abs(f) > 2.1 else ("band", CLUB) if i % 5 == 4 else ("back", SHELL), back=Y, lo=560, thick=20)
    for i in range(11):                                                    # paddles, in a row, all going
        s = 0.36 + 0.052 * i
        p, z, u, v = b.frame(s)
        down = W.unit(-np.cross(Z, z)) if -np.cross(Z, z) @ p > 0 else W.unit(np.cross(Z, z))
        sw = 0.55 * math.sin(i * 1.15)
        for m in (-1, 1):
            g = W.unit(down + z * sw + Z * m * 0.35)
            for j, wd in enumerate((52, 66, 46)):
                w.part = "paddle"
                q = p + g * (138 + 44 * j) + Z * m * 78
                if np.linalg.norm(q) < 1130:
                    w.plate(q, W.unit(z - g * (z @ g)), g, (wd, 14, 40), FRILL if j != 2 else W.BLUE)
    e, z = b.path(1.0), W.unit(b.path(1.0) - b.path(0.96))                 # the fan
    n = W.unit(X * 0.9 + Y * 0.1 - z * ((X * 0.9 + Y * 0.1) @ z))
    for j in range(9):
        a = (j - 4) * 0.33
        g = W.unit(z * math.cos(a) + np.cross(n, z) * math.sin(a))
        s_ = np.cross(n, g)
        for i in range(5):
            wd = (48, 70, 84, 80, 52)[i]
            p = hold(e + g * (70 + 48 * i), 480, 1125)
            w.part = "spot" if i == 3 else "fan"
            for t in (-1, 1):
                w.plate(p + s_ * t * wd / 4, n + s_ * t * 0.25, g, (wd / 2 * 0.88, 18, 43), CLUB if i == 3 else W.BLUE if i == 4 else SHELL if j % 2 else FRILL)
    h = b.path(0.0)
    g = W.unit(b.path(0.0) - b.path(0.05))
    face = W.unit(X * 0.75 + Y * 0.30 + Z * 0.55)                          # it looks at the core, and at you
    for m in (-1, 1):
        stalk = [h + g * 40 + Z * m * 70, h + g * 150 + Z * m * 150 + X * 10, h + g * 270 + Z * m * 190 + X * 40]
        w.part = "stalk"
        w.rod(W.resample(np.array([hold(p, 480, 1120) for p in stalk]), 36), 46, 44, 35, CLUB, normal=X)
        c = hold(stalk[-1] + g * 84 + face * 20, 480, 1040)
        ax = W.unit(g * 0.9 + Z * m * 0.5)
        o = W.unit(face - ax * (face @ ax))
        s_ = np.cross(ax, o)
        w.part = "eye"
        ball(w, c, (o, s_, ax), (108, 108, 142), 140, (36, 17, 36), FRILL)
        w.part = "midband"                                                 # the band that sees sixteen colours
        for t in (-1, 0, 1):
            w.ring(c + ax * (22 * t), ax, 126, 19, 18, 24, CLUB if t == 0 else W.BLUE)
        w.part = "scale"                                                   # paddles beside the face
        d = W.unit(Z * m * 0.9 + g * 0.35 - X * 0.3)
        k_ = W.unit(face - d * (face @ d))
        for i in range(6):
            wd = (40, 70, 88, 88, 68, 36)[i]
            for t in (-1, 1):
                w.plate(hold(h + Z * m * 110 + d * (40 + 44 * i) + np.cross(k_, d) * t * wd / 4 - g * 30, 480, 1125), k_, d, (wd / 2 * 0.88, 16, 40), FRILL if i not in (2, 5) else W.BLUE)
        w.part = "feeler"
        for j in range(2):
            P = B.bezier([h + g * 60 + Z * m * 30, h + g * 260 + Z * m * (160 + 90 * j) - X * 60, at(-520 + 260 * j, 960 - 60 * j, m * (300 + 120 * j)), at(-60 + 420 * j, 900 - 120 * j, m * (420 + 130 * j))], 40)
            w.rod(W.resample(np.array([hold(p, 700, 1100) for p in P]), 42), 17, 15, 41, CLUB, normal=lambda q: q, taper=lambda v: 1.3 - 0.8 * v)


def clubs(w):
    # one out, against the core
    a = [at(-760, -520, 130), at(-880, -560, 420), at(-760, -270, 540), at(-560, 0, 330)]
    tube(w, a[:3], [(0, 74), (0.5, 66), (1, 52)], [(0, 74), (0.5, 66), (1, 52)], 10, 38, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else SHELL), back=Z)
    c = at(-500, -90, 440)
    tube(w, (a[2], at(-700, -150, 540), c - (c - a[2]) * 0.2), [(0, 58), (1, 72)], [(0, 58), (1, 72)], 6, 38, lambda s, f, i, q: ("arm", W.BLUE if i == 3 else SHELL), back=Y)
    w.part = "club"
    ball(w, c, (W.unit(c), Y, np.cross(W.unit(c), Y)), (104, 112, 104), 118, (36, 24, 36), CLUB)
    for j in range(5):                                                     # the water, boiling
        o = W.unit(c)
        r = 120 + 74 * j
        q = o * (560 + 22 * j) + (Y * 0.12) * j * 20
        a_, b_ = W.tangent_pair(o)
        n = int(math.tau * r / 40)
        w.part = "shock"
        for k in range(n):
            f = math.tau * k / n
            d = a_ * math.cos(f) + b_ * math.sin(f)
            if (k + 2 * j) % (5 - j // 2) == 0:
                continue
            p = q + d * (r + 12 * math.sin(5 * f + j))
            if 480 < np.linalg.norm(p) < 1125 and (p - c) @ d > 80:
                w.plate(p, o * 0.7 + d * 0.7, np.cross(o, d), (22, 12, 34), W.BLUE if (k + j) % 2 else CLUB)
    # the other one, folded
    P = (at(-770, -470, -140), at(-560, -300, -420), at(-600, -40, -520))
    tube(w, P, [(0, 70), (1, 52)], [(0, 70), (1, 52)], 10, 38, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else SHELL), back=X)
    w.part = "club"
    ball(w, at(-700, -160, -430), (X, Y, Z), (96, 104, 96), 104, (35, 24, 35), CLUB)
    for m in (-1, 1):                                                      # and small legs, standing
        for j in range(3):
            x = -560 + 150 * j
            r = at(x, -800 - 20 * j, m * 100)
            w.part = "leg"
            w.rod(W.resample(np.array([hold(p, 480, 1110) for p in B.bezier([r, r + Z * m * 230 + Y * 60, r + Z * m * 330 - Y * 170], 16)]), 40), 28, 26, 39, CLUB, normal=X, taper=lambda v: 1.2 - 0.6 * v)


def build(w):
    shrimp(w)
    clubs(w)
    B.first(w, "midband", "eye", "club", "stalk", "spot", "fan", "shock", "scale", "arm", "feeler", "leg", "band", "carapace", "back", "belly", "paddle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-240, 260, 1110).tolist(), "target": at(-60, -20, 0).tolist(), "fov": 112},
    "strike": {"pos": at(-940, 330, 830).tolist(), "target": at(-480, 0, 150).tolist(), "fov": 92},
    "eyes": {"pos": at(-420, 520, 900).tolist(), "target": at(-740, 160, 40).tolist(), "fov": 84},
    "tail": {"pos": at(1000, 160, 560).tolist(), "target": at(500, -340, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MantisShrimp", "Mass"), ("Crab", "Charge"), ("Scallop", "Space"), ("Angelfish", "Time"))]
HIVES = []
