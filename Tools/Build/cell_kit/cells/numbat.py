"""A numbat on its way out of a hollow log, bent round the core, with its tongue in somebody else's corridor.

It is the only one of them that gets up in the morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "numbat"
SEED = 1258
NAME = "Twenty Thousand, and Then Bed"
DESCRIPTION = "It wants twenty thousand termites a day and it takes them one or two at a time. It isn't strong enough to break down the front door, so it waits until the sun has warmed the ground and everybody inside has come up near the top, and then it scratches a hole and puts in a tongue half as long as it is. It keeps the same hours they do. It has a pouch with no pocket, teeth it has never used, and a tail like something for cleaning bottles."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Antcity", "cytoplasm": ("Antsforsupper", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "a living numbat in a wandoo wood",
    "today": "a creature that eats very small things",
    "needs": "a creature that keeps the same hours as its dinner",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LOG, NEST, BEAST = W.TEAMS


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
    P = curve([at(-700, 120, 60), at(-660, -190, 180), at(-420, -500, 290), at(0, -650, 340), at(400, -530, 360), at(640, -270, 380), at(700, -120, 400)], 560, 1050, 30); n = len(P)
    band = lambda i: W.BLUE if i < n * 0.70 and i % 3 == 2 else BEAST
    skin(w, B.Body(B.path(P), [(0, 104), (0.2, 176), (0.5, 170), (0.8, 140), (1, 96)], [(0, 100), (0.2, 166), (0.5, 164), (0.8, 140), (1, 92)]), n, 40, 18, lambda s, f, i, q: ("hide", band(i)))
    c = at(740, -40, 470); f = W.unit(at(0.50, 0.42, 0.52)); u = W.unit(at(-0.55, 0.80, 0.1)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    H = [c - f * 90 + f * 30 * i for i in range(12)]
    skin(w, B.Body(B.path(np.array([hold(p, 480, 1110) for p in H])), [(0, 84), (0.25, 112), (0.55, 74), (1, 26)], [(0, 80), (0.25, 108), (0.55, 66), (1, 24)], back=u), 13, 32, 18, lambda s_, f_, i, q: ("head", W.BLUE if i == 12 else BEAST))
    for m in (-1, 1):
        w.part = "mask"                                                    # a dark line straight through the eye, edged with white
        for v_, dm in ((0, NEST), (24, W.BLUE), (-24, W.BLUE)):
            w.rod([hold(c + f * (-50 + 32 * j) + s * m * (124 - 9 * j - abs(j - 2) * 3) + u * (18 + v_ - 3 * j), 470, 1130) for j in range(8)], 21, 18, 31, dm, normal=s)
        n_ = W.unit(s * m * 0.92 + f * 0.20 + u * 0.22); w.part = "eye"
        w.plate(hold(c + f * 26 + s * m * 140 + u * 20, 470, 1130), n_, u, (44, 28, 44), W.BLUE)
        for j in range(5):
            w.part = "ear"
            w.plate(hold(c - f * 74 + s * m * 72 + u * (104 + 34 * j), 470, 1130), W.unit(f + s * m * 0.4), u, ((56, 72, 66, 46, 24)[j], 24, 33), W.BLUE if j == 4 else BEAST)
    tip = c + f * 262
    T = curve([tip, tip + at(60, 70, 30), at(880, 380, 560), at(700, 640, 470), at(430, 800, 330), at(130, 860, 260)], 560, 1110, 24); w.part = "tongue"
    w.rod(list(T), 24, 18, 23, lambda i, *_: W.BLUE if i % 4 == 3 else BEAST)
    for (Q) in ([at(430, -500, 470), at(420, -700, 560), at(520, -860, 520)], [at(520, -440, 210), at(660, -640, 160), at(760, -790, 180)], [at(-430, -480, 460), at(-520, -690, 540), at(-380, -860, 500)], [at(-520, -440, 120), at(-650, -650, 60), at(-540, -830, 40)]):
        L = curve(Q, 540, 1080, 28); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 92), (0.5, 54), (1, 40)], [(0, 92), (0.5, 54), (1, 40)], back=X), k, 30, 17, lambda s_, f_, i, q: ("leg", W.BLUE if i % 5 == 4 else BEAST))
        for d in (-1, 0, 1):
            w.part = "claw"
            w.rod([hold(L[-1] + W.unit(X + Z * 0.5 * d) * (20 + 25 * j) - Y * (14 + 5 * j), 470, 1135) for j in range(4)], 21, 22, 24, lambda j, *_: W.BLUE if j > 1 else BEAST)
    T = curve([at(-700, 160, 60), at(-820, 420, 60), at(-740, 700, 80), at(-480, 880, 120), at(-190, 930, 170)], 560, 1010, 26); k = len(T)
    for i in range(k):                                                     # the bottle brush
        g = W.unit(T[min(k - 1, i + 1)] - T[max(0, i - 1)]); a_ = W.unit(np.cross(g, Z)); b_ = np.cross(g, a_)
        for q in range(9):
            a = (q + 0.5 * (i % 2)) / 9 * math.tau; e = W.unit(a_ * math.cos(a) + b_ * math.sin(a) + g * 0.45); w.part = "brush"
            w.rod([hold(T[i] + e * (22 + 34 * j), 470, 1135) for j in range(2 + (3 < i) + (8 < i < k - 3))], 24, 13, 33, lambda j, *_: W.BLUE if j == 2 else BEAST, normal=g)


def log(w):
    ax = W.unit(at(0.30, 0.94, -0.10)); c = at(-720, -120, 60); a_ = W.unit(np.cross(ax, Z)); b_ = np.cross(a_, ax)
    for r, k, dm in ((330, 34, LOG), (262, 27, NEST)):
        for q in range(k):
            t = q / k * math.tau; o = a_ * math.cos(t) + b_ * math.sin(t); hi = 60 + 60 * math.sin(3 * t) + 34 * math.sin(7 * t); L = 22; w.part = "bark" if r > 300 else "hollow"
            pts = [c + ax * (hi - 36 * j) + o * (r + 7 * math.sin(0.9 * j + 3 * t)) for j in range(L)]
            run = []
            for p in pts + [None]:
                if p is not None and 500 < np.linalg.norm(p) < 1128:
                    run.append(p)
                else:
                    if len(run) > 2:
                        w.rod(run, 52, 24, 35, lambda i, *_, q=q, dm=dm: W.BLUE if i == 0 or (i + 3 * q) % 11 == 0 else dm, normal=o)
                    run = []


def nest(w):
    """The corridor: a pipe of chewed earth over the top of the core, with one side scratched off it."""
    C = curve([at(560, 820, 330), at(130, 870, 250), at(-60, 830, -260), at(-380, 560, -640), at(-300, 60, -880), at(220, -160, -900), at(640, 160, -720), at(860, 520, -360), at(800, 740, 0)], 740, 900, 34); n = len(C)
    for i in range(n):
        g = W.unit(C[min(n - 1, i + 1)] - C[max(0, i - 1)]); u = W.unit(C[i] - g * (C[i] @ g)); s = np.cross(g, u); open_ = i < n * 0.34
        for q in range(16):
            t = (q + 0.5 * (i % 2)) / 16 * math.tau; o = u * math.cos(t) + s * math.sin(t)
            if open_ and (o @ Z > 0.10 or o @ u > 0.72):
                continue
            w.part = "corridor"
            w.plate(hold(C[i] + o * 120, 500, 1130), o, g, (43, 14, 31), W.BLUE if (i * 3 + q) % 10 == 0 else NEST)
    for q in range(46):                                                    # everybody, going the other way
        i = int((q * 0.618 % 1) * n * 0.42); g = W.unit(C[min(n - 1, i + 1)] - C[max(0, i - 1)]); u = W.unit(C[i] - g * (C[i] @ g)); s = np.cross(g, u); t = q * W.GOLDEN; o = u * math.cos(t) + s * math.sin(t); p = C[i] + o * 74; w.part = "termite"
        for j, z in enumerate((26, 15, 24)):
            w.plate(hold(p + g * (24 - 22 * j), 480, 1130), -o, g, (z, 18, 20), W.BLUE if j == 0 else LOG)
    for q in range(70):                                                    # leaves and sticks
        a = q * W.GOLDEN; h = -0.68 - 0.28 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); v = W.unit(np.cross(d, at(math.sin(q), 0.1, math.cos(q)))); w.part = "leaf"
        w.rod([hold(d * (1075 - 5 * (j - 3) ** 2) + v * 29 * (j - 3), 700, 1130) for j in range(7)], 40, 13, 29, lambda j, *_: W.BLUE if j == 3 else LOG, normal=d, taper=lambda t: 0.35 + 1.3 * math.sin(math.pi * t))
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.70 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (54, 12, 56), W.BLUE if q % 8 == 0 else NEST)


def build(w):
    beast(w)
    log(w)
    nest(w)
    B.first(w, "eye", "mask", "ear", "tongue", "head", "claw", "leg", "hide", "brush", "termite", "corridor", "bark", "hollow", "leaf", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 60, 1090).tolist(), "target": at(760, 40, 480).tolist(), "fov": 90},
    "log": {"pos": at(-880, 420, 760).tolist(), "target": at(-560, -120, 120).tolist(), "fov": 108},
    "behind": {"pos": at(420, 520, -930).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banksia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Dungbeetle", "Charge"), ("Myrmecobius", "Time"), ("Dart", "Space"))]
HIVES = []
