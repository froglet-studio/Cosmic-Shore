"""A young planthopper with two gear wheels on its hips, about to jump over the core.

They are real. They have teeth and they mesh. It invented them first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "planthopper"
SEED = 1218
NAME = "It Came with Gears"
DESCRIPTION = "It is three millimetres long and it jumps so fast that its brain cannot tell both legs to go at the same moment, so instead there is a gear on each one, and the teeth fit, and when one leg goes the other has to. Nobody knew that anything alive had gears until 2013. It throws them away when it grows up, and nobody knows why it does that either. Come in under the chin, go round the core, down between the two wheels where the teeth meet, and out past the sparks on its tail."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Factory", "cytoplasm": ("Bounce", "even"), "sky": "Glasshouse"}
ORIGIN = {
    "maker": "a living planthopper on an ivy leaf",
    "today": "a creature has muscles",
    "needs": "a creature that grew a machine part and used it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, TEETH, SHELL = W.TEAMS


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


def gears(w):
    """Two wheels in mesh below the core. The teeth lean, as the real ones do."""
    n = 18; R = 268
    for m in (-1, 1):
        c = at(m * 302, -640, 330); ph = 0 if m < 0 else math.pi / n
        for r, k, dom in ((R - 34, 34, SHELL), (R - 96, 26, W.BLUE), (92, 12, SHELL)):
            for z in (-1, 1):
                for q in range(k):
                    a = q / k * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "wheel"
                    w.plate(hold(c + o * r + Z * z * 34, 480, 1130), Z * z, o, (math.tau * r / k * 0.88, 24, 52), dom)
        for q in range(6):                                                 # spokes
            a = q / 6 * math.tau + 0.2; o = at(math.cos(a), math.sin(a), 0); w.part = "spoke"
            w.plate(hold(c + o * 138, 480, 1130), Z, o, (36, 46, 40), TEETH)
        for q in range(n):
            a = q / n * math.tau + (0 if m < 0 else math.pi) + ph; o = at(math.cos(a), math.sin(a), 0); t = at(-math.sin(a), math.cos(a), 0)
            for j in range(2):
                w.part = "tooth"
                w.plate(hold(c + o * (R + 14 + 27 * j) + t * m * 9 * j, 480, 1130), t, o, (72, 38 - 14 * j, 25), TEETH)
        L = curve([c + at(m * 60, 250, -40), at(m * 640, -320, 260), at(m * 850, -40, 220), at(m * 930, 190, 180)], 520, 1060, 34)         # the thigh, up to the knee
        skin(w, B.Body(B.path(L), [(0, 84), (0.4, 100), (1, 58)], [(0, 84), (0.4, 100), (1, 58)], back=Z), len(L), 36, 14, lambda s, f, i, q: ("thigh", W.BLUE if i % 4 == 3 else SHELL))
        S = curve([L[-1], at(m * 1000, -60, 250), at(m * 960, -340, 300), at(m * 820, -640, 320)], 520, 1112, 34)
        w.part = "shin"
        w.rod(S, 48, 44, 30, lambda j, *_: W.BLUE if j % 5 == 4 else TEETH)
        for j in range(3, len(S) - 1, 4):
            w.part = "spike"
            w.rod([hold(S[j] + W.unit(at(m, 0.2, 0.7)) * (40 + 24 * k), 486, 1134) for k in range(2)], 16, 16, 22, TEETH)


def body(w):
    P = curve([at(0, 540, 260), at(0, 640, 60), at(0, 640, -200), at(0, 460, -480), at(0, 180, -660)], 560, 900, 38)
    r = [(0, 200), (0.3, 290), (0.7, 260), (1, 120)]; t = [(0, 150), (0.3, 190), (0.7, 170), (1, 100)]
    skin(w, B.Body(B.path(P), r, t, back=Y), len(P), 46, 13, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else TEETH if abs(abs(f) - 0.9) < 0.18 else SHELL))
    for m in (-1, 1):                                                      # four small legs, holding on
        for k in (0, 1):
            Q = curve([at(m * 200, 560, 180 - 260 * k), at(m * 480, 480, 250 - 380 * k), at(m * 620, 240, 300 - 460 * k), at(m * 640, 20, 330 - 520 * k)], 530, 1000, 32)
            w.part = "leg"
            w.rod(Q, 40, 38, 29, lambda j, *_: W.BLUE if j % 5 == 4 else TEETH)


def head(w):
    c = at(0, 600, 400); F = W.unit(at(0.10, -0.24, 1)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
    ok = lambda o, rad: lambda d: 486 < np.linalg.norm(o + S * d[0] * rad[0] + V * d[1] * rad[1] + F * d[2] * rad[2]) < 1130
    w.part = "head"
    ball(w, c, (S, V, F), (210, 172, 140), 260, (44, 14, 44), lambda q, d: W.BLUE if q % 9 == 0 else SHELL, keep=ok(c, (210, 172, 140)))
    for m in (-1, 1):
        e = c + S * m * 200 + V * 30 + F * 50; w.part = "eye"
        ball(w, e, (S, V, F), (84, 98, 84), 70, (34, 28, 34), lambda q, d: W.BLUE if d[2] > 0.80 else TEETH, keep=ok(e, (84, 98, 84)))
        w.part = "feeler"
        g = W.unit(S * m * 0.9 - V * 0.55 + F * 0.35)
        w.rod([hold(c + S * m * 170 - V * 90 + F * 90 + g * 30 * j, 486, 1130) for j in range(1, 6)], 20, 20, 26, lambda j, *_: SHELL if j == 0 else W.BLUE)
    w.part = "beak"
    for j in range(4):
        w.plate(hold(c - V * (150 + 24 * j) + F * (70 - 22 * j), 486, 1130), F, V, (58 - 11 * j, 34, 25), TEETH)


def sparks(w):
    """The tail: waxy threads that catch the light, standing out behind it like a firework."""
    o0 = at(0, 330, -640)
    for q in range(34):
        a = (q + 0.5) / 34 * math.tau; k = 0.72 + 0.28 * (q % 2); g = W.unit(at(math.cos(a) * k, math.sin(a) * k + 0.34, -0.30))
        L = 26 if q % 2 == 0 else 20
        for j in range(3, L):
            p = o0 + g * 36 * j + Y * -0.42 * j * j + Z * 0.9 * j * j
            if not 500 < np.linalg.norm(p) < 1128:
                continue
            w.part = "thread"
            w.plate(p, Z, W.unit(g * 36 - Y * 0.84 * j + Z * 1.8 * j), (19 if j < L - 2 else 40, 19, 33 if j < L - 2 else 40), W.BLUE if j % 5 == 0 else LEAF)


def leaf(w):
    for q, d in enumerate(W.fibonacci(2300)):                              # an ivy leaf with its ribs
        if d @ Y > -0.80 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        a = math.atan2(d @ X, d @ Z); rib = min(abs(math.remainder(a - x, math.tau)) for x in (0, 1.1, -1.1, 2.3, -2.3)) * math.hypot(d @ X, d @ Z)
        w.part = "leaf"
        w.plate(d * (1110 - (26 if rib < 0.03 else 0)), -d, W.unit(np.cross(d, X)), (62, 38, 62), W.BLUE if rib < 0.03 or q % 13 == 0 else LEAF)


def build(w):
    gears(w)
    head(w)
    body(w)
    sparks(w)
    leaf(w)
    B.first(w, "tooth", "eye", "beak", "feeler", "spoke", "wheel", "head", "spike", "shin", "leg", "thigh", "body", "thread", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-280, 560, 1040).tolist(), "target": at(0, 580, 340).tolist(), "fov": 96},
    "gears": {"pos": at(160, -420, 1080).tolist(), "target": at(0, -620, 330).tolist(), "fov": 96},
    "behind": {"pos": at(520, 420, -930).tolist(), "target": at(0, 160, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ladybird", "Charge"), ("Mouse", "Time"), ("Fulgora", "Space"))]
HIVES = []
