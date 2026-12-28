"""A pine marten going round the core after a grey squirrel, and a red one sitting out at the thin end of a branch.

This has been going on for about ten years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pinemarten"
SEED = 1377
NAME = "He Can't Be Bothered with the Red Ones"
DESCRIPTION = "There used to be only red ones. Then somebody let some grey ones out in a park, because they were smart, and in a hundred years there were hardly any of the other sort left. Nobody could do anything about it. They tried traps. They tried asking people to eat them. And then the martens came back, on their own, by night, over the hills. The grey ones had never met one. They're fat, and they spend all day on the ground, and they don't look up. The red ones have known about martens for ten thousand years, and they weigh nothing, and they go out along the thin bits where he can't. So now there are red ones again. She's sitting at the very end of it having a nut. She has seen all this before."
SUBJECT = "A pine marten chasing a grey squirrel while a red squirrel looks on."
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Squirrels", "cytoplasm": ("Oakfall", "even"), "sky": "Hasallday"}
ORIGIN = {
    "maker": "living martens and two sorts of squirrel",
    "today": "a hunter that puts something right without meaning to",
    "needs": "a wood where it matters how thin the branch is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIB, GREY, MARTEN = W.TEAMS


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


def ring(a, r, z):
    return at(r * math.cos(a), r * math.sin(a), z)


def runner(w, a0, span, W_, r0, C, D, part, tail_, k0, ph):
    """Running round, clockwise: a0 is the nose, and the rest comes after."""
    P = [ring(a0 + span * t, r0 + 46 * math.sin(math.pi * t * 1.6 + ph), 120 + 20 * math.sin(3 * t)) for t in np.linspace(0, 1, 40)]; P = W.resample(np.array(P), 26); n = len(P)
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 33, 14, lambda t, f, i, q: (part, W.BLUE if i % 6 == 5 else D if 0.08 < t < 0.34 and abs(f) > 0.9 else C))
    f = W.unit(P[0] - P[3]); s = W.unit(np.cross(Z, f)); r1 = W_[0][1]; w.part = part + " nose"
    w.rod([hold(P[0] + f * (14 + 23 * i), 474, 1130) for i in range(4)], r1 * 1.3, r1 * 1.1, 22, lambda i, *_: W.BLUE if i == 3 else D, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):
        c = b.at(0.05, 0.75 * m, 14); w.part = "eye"; o = W.unit(c - P[1]); w.plate(hold(c, 474, 1140), o, f, (34 * k0, 24, 34 * k0), D); w.plate(hold(c + o * 22, 474, 1140), o, f, (17, 18, 17), W.BLUE)
        q0 = b.at(0.14, 0.85 * m, 6); w.part = "ear"; o = W.unit(q0 - P[int(0.14 * n)] - f * 40)
        for r in (0, 28):
            j = max(1, int(math.tau * r / 29))
            for q in range(j):
                t = q / j * math.tau; g = W.unit(np.cross(o, f)); w.plate(hold(q0 + o * (26 + r * math.cos(t)) + g * r * math.sin(t), 474, 1140), W.unit(np.cross(o, g)), o, (27 * k0, 17, 27), W.BLUE if r == 0 else D)
        for t0, ln, sw_ in ((0.34, 7, 1), (0.88, 8, -1)):                    # legs, flat out
            i0 = int(t0 * (n - 1)); g = W.unit(P[max(0, i0 - 2)] - P[i0]); o = W.unit(P[i0]) * -1; q0 = P[i0] + o * np.interp(t0, [v[0] for v in W_], [v[1] for v in W_]) * 0.75 + Z * m * 46; d = W.unit(o * 0.55 + g * (0.9 * sw_ + 0.35 * m)); w.part = part + " leg"
            w.rod([hold(q0 + d * 25 * i * k0, 484, 1130) for i in range(ln)], 48 * k0, 44 * k0, 24 * k0, lambda i, *_, ln=ln: D if i > ln - 3 else W.BLUE if i == ln - 3 else C, taper=lambda t: 1.15 - 0.45 * t)
    T = [ring(a0 + span + tail_[0] * t, r0 + 46 * math.sin(math.pi * 1.6 + ph) + tail_[2] * math.sin(math.pi * t * 0.9), 120 - 60 * t) for t in np.linspace(0, 1, 30)]; T = W.resample(np.array(T), 25); V = [(0, tail_[1] * 0.55), (0.45, tail_[1]), (0.85, tail_[1] * 0.85), (1, tail_[1] * 0.35)]
    a = B.Body(B.path([hold(v, 560, 1060) for v in T]), V, V, back=Z); skin(w, a, len(T), 31, 14, lambda t, f, i, q: (part + " tail", W.BLUE if i % 4 == 3 else D if t > 0.82 else C))


def red(w):
    """Out at the thin end."""
    P = curve([at(-770, -640, 230), at(-800, -540, 250), at(-760, -430, 260), at(-690, -370, 270)], 700, 1080, 22); W_ = [(0, 66), (0.35, 84), (0.7, 60), (1, 54)]; b = B.Body(B.path(P), W_, W_, back=X); skin(w, b, len(P), 25, 24, lambda t, f, i, q: ("red", W.BLUE if i % 4 == 3 else BIB))
    T = curve([at(-800, -650, 210), at(-960, -520, 200), at(-930, -340, 200), at(-830, -290, 200)], 700, 1090, 22); V = [(0, 34), (0.5, 64), (1, 40)]; a = B.Body(B.path(T), V, V, back=Z); skin(w, a, len(T), 24, 22, lambda t, f, i, q: ("red", W.BLUE if i % 3 == 2 else BIB)); h = P[-1]
    w.part = "red"; w.rod([hold(h + at(20 + 21 * i, 6 - 6 * i, 6), 474, 1130) for i in range(4)], 46, 40, 20, lambda i, *_: W.BLUE if i == 3 else BIB, taper=lambda t: 1.1 - 0.6 * t); w.part = "eye"; w.plate(hold(h + at(14, 14, 62), 474, 1140), Z, X, (22, 22, 22), W.BLUE)
    for m in (-1, 1):                                                      # tufts on its ears
        w.rod([hold(h + at(-14, 52 + 22 * i, 22 * m), 474, 1130) for i in range(4)], 18, 15, 21, lambda i, *_: W.BLUE if i == 3 else BIB)
    w.part = "nut"; w.plate(hold(at(-650, -470, 330), 474, 1130), Z, X, (40, 34, 40), GREY)


def wood(w):
    for K, wd in (([at(-1060, -480, 60), at(-900, -640, 160), at(-700, -730, 210), at(-420, -800, 220)], 24), ([at(1080, 40, -60), at(1000, -330, -40), at(760, -640, 20), at(380, -830, 90)], 70), ([at(960, 420, -200), at(600, 760, -260), at(120, 860, -260), at(-380, 860, -220)], 60), ([at(-960, 420, -240), at(-640, 260, -420), at(-430, -60, -470)], 48)):
        Q = curve(K, 520, 1112, 27); w.part = "branch"; w.rod(Q, wd, wd, 26, lambda i, *_: W.BLUE if i % 6 == 5 else GREY, taper=lambda t: 1.2 - 0.6 * t)
        for q in range(1, len(Q) - 1, 2):                                  # needles, in brushes
            g = W.unit(Q[q + 1] - Q[q - 1])
            for m in (-1, 1):
                for h in (0, 1):
                    d = W.unit(np.cross(g, Z) * m + g * 0.7 + Z * (0.5 * h - 0.35)); w.part = "needle"; w.rod([hold(Q[q] + d * (wd * 0.6 + 18 + 24 * i), 484, 1125) for i in range(4)], 15, 12, 23, lambda i, *_: W.BLUE if i == 3 else GREY)


def build(w):
    runner(w, 2.05, 1.75, [(0, 62), (0.10, 92), (0.30, 98), (0.6, 112), (1, 100)], 700, MARTEN, BIB, "marten", (1.15, 104, 30), 1.0, 0.2)
    runner(w, 0.30, 0.72, [(0, 48), (0.18, 74), (0.6, 104), (1, 82)], 715, GREY, BIB, "grey", (0.52, 92, 120), 0.85, 0.9)
    red(w)
    wood(w)
    B.first(w, "eye", "marten nose", "grey nose", "ear", "nut", "red", "marten", "grey", "marten leg", "grey leg", "marten tail", "grey tail", "branch", "needle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "marten": {"pos": at(-760, 760, 900).tolist(), "target": at(-540, 480, 120).tolist(), "fov": 84},
    "red": {"pos": at(-900, -420, 960).tolist(), "target": at(-780, -500, 240).tolist(), "fov": 66},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
