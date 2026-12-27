"""A crossbill hanging off a fir cone with its beak in the door, and the core behind the scales where the seed is.

The beak doesn't shut. It was never supposed to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crossbill"
SEED = 1280
NAME = "It Does Not Shut, It Is Not Meant To"
DESCRIPTION = "The top half goes one way and the bottom half goes the other. The first time you see it you think that somebody ought to be told. Then it hangs upside down off a cone that's locked tight, puts its beak in between two scales, and bites, and because the ends cross it opens the door instead of shutting it. Out comes the seed. Everybody else has to wait until spring. It has its babies in the snow, since there's always something in."
PARTS = {"nucleus": "Birdcage", "membrane": "Squirrels", "cytoplasm": ("Firwood", "streams"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "a living crossbill on a spruce in January",
    "today": "a creature with a tool for one door",
    "needs": "a cone that stays shut until somebody has the key",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NEEDLE, CONE, BIRD = W.TEAMS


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


def cone(w):
    """A spruce cone hung up by its stalk, with the core in it, and three scales open."""
    for r in range(13):
        v = -1.10 + 2.12 * r / 12; k = max(5, int(13 * math.cos(v * 0.86))); y0 = 640 * v / 1.1
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; e = at(math.sin(a), 0, math.cos(a)); front = e @ W.unit(at(0.15, 0, 1)); R = 470 * math.cos(v * 0.80)
            if front > 0.12 and abs(v) < 0.80:                             # opened, and emptied, all down the front
                continue
            o = e * max(R, 60) + Y * y0; g = W.unit(-Y * 0.86 + e * 0.52); n_ = W.unit(e * 0.86 + Y * 0.52)
            if np.linalg.norm(o) < 500:
                o = W.unit(o) * 500
            for i in range(4):
                for j in range(-1, 2):
                    if i == 3 and j:
                        continue
                    h = 1 - 0.10 * i; side = np.cross(g, n_); w.part = "scale"
                    w.plate(hold(o + g * (38 * i - 30) + side * 44 * j * h + n_ * (26 - 9 * abs(j)), 430, 1135), W.unit(n_ + side * j * 0.35), g, (42 * h, 17, 37), W.BLUE if i == 3 or (i == 2 and j) else CONE)
    w.part = "stalk"
    w.rod([hold(at(18 * math.sin(i), 720 + 28 * i, 0), 560, 1140) for i in range(14)], 60, 60, 28, lambda i, *_: W.BLUE if i % 5 == 4 else CONE)


def bird(w):
    P = curve([at(700, 640, 60), at(690, 420, 130), at(660, 160, 200), at(610, -70, 260), at(560, -170, 300)], 640, 1040, 28); n = len(P)      # upside down, on the outside
    b = B.Body(B.path(P), [(0, 80), (0.35, 178), (0.75, 176), (1, 128)], [(0, 76), (0.35, 166), (0.75, 168), (1, 126)], back=X)
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 8 == 0 else BIRD))
    c = at(470, -330, 520); f = W.unit(at(-0.96, 0.12, 0.10)); u = W.unit(at(0.1, -1, 0.35)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (180, 172, 184), 340, (38, 24, 38), lambda q, d: W.BLUE if q % 11 == 0 else BIRD)
    for k, sg in (("top", 1), ("low", -1)):                                # and the two halves of it, going past one another
        U = [c + f * 160 + u * 62 * sg + s * 8 * sg, c + f * 260 + u * 86 * sg + s * 30 * sg, c + f * 370 + u * 34 * sg + s * 52 * sg, c + f * 450 - u * 62 * sg + s * 62 * sg, c + f * 480 - u * 130 * sg + s * 62 * sg]; w.part = "bill"
        w.rod([hold(p, 474, 1145) for p in W.resample(np.array(U), 25)], 104, 56, 25, lambda i, *_: W.BLUE if i % 4 == 3 else NEEDLE, normal=u, taper=lambda t: 1.15 - 0.85 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.86 + f * 0.42 + u * 0.22); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 174, 474, 1140), (a_, b_, n_), (44, 44, 28), 22, (27, 20, 27), NEEDLE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 174 + (a_ * math.cos(t) + b_ * math.sin(t)) * 66, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), W.BLUE)
        for row in range(4):
            for j in range(11 - row):
                s_ = 0.86 - 0.077 * j - 0.02 * row; f_ = m * (0.40 + 0.40 * row); p = b.at(max(0.02, s_), f_, 28 + 6 * (4 - row)); o = b.out(max(0.02, s_), f_); g = W.unit(b.path(max(0, s_ - 0.04)) - b.path(max(0.04, s_))); w.part = "wing"
                w.plate(hold(p, 560, 1130), o, g, (56, 17, 60), W.BLUE if row == 1 else BIRD)
        L = curve([at(570, 180 - 90 * m, 200 + 60 * m), at(500, 200 - 110 * m, 260 + 60 * m), at(440, 230 - 120 * m, 250 + 60 * m)], 474, 1040, 26); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 60), (1, 30)], [(0, 60), (1, 30)], back=Y), k, 24, 19, lambda s_, f_, i, q: ("leg", BIRD))
        for d in (-0.6, 0, 0.6):
            w.part = "toe"
            w.rod([hold(L[-1] + W.unit(at(-0.85, 0.75 * d, 0.35)) * (16 + 24 * j) - Z * 5 * j * j, 440, 1130) for j in range(4)], 24, 26, 24, lambda j, *_: W.BLUE if j == 3 else CONE)
    for m in (-1, 1):
        for d in range(4):                                                 # a forked tail
            w.part = "tail"
            w.rod([hold(P[0] + W.unit(at(0.10, 1, m * (0.12 + 0.30 * d))) * (18 + 31 * i), 560, 1140) for i in range(6 + d)], 34, 17, 31, lambda i, *_, d=d: W.BLUE if i >= 4 + d else BIRD, normal=X)


def spruce(w):
    """The branch that it hangs from, and more of them in the snow all the way round."""
    def bough(A, r, step, tag):
        A = curve(A, 640, 1110, 30); w.part = tag; n = len(A)
        w.rod([hold(p, 600, 1130) for p in A], r * 2, r * 2, 30, lambda i, *_: W.BLUE if i % 6 == 5 else CONE, taper=lambda t: 1.15 - 0.7 * t)
        for i in range(1, n, step):
            g = W.unit(A[min(i + 1, n - 1)] - A[i - 1]); a_ = W.unit(np.cross(g, Z + X * 0.2)); b_ = np.cross(g, a_)
            for q in range(5):
                t = (q + 0.5 * (i % 2)) / 5 * math.tau; d = W.unit(a_ * math.cos(t) + b_ * math.sin(t) + g * 0.75); w.part = "needle"
                w.rod([hold(A[i] + d * (r + 18 + 31 * j), 560, 1140) for j in range(3 if tag == "bough" else 2)], 15, 15, 31, lambda j, *_, q=q: W.BLUE if q == 0 and j else NEEDLE)
    bough([at(-960, 560, -160), at(-460, 800, -120), at(0, 900, -20), at(460, 900, -140), at(860, 620, -260)], 34, 1, "bough")
    for q in range(11):
        a = 0.9 + q * 0.42; y = -640 + 118 * (q * 5 % 11); e = at(math.cos(a + 1.6), 0, math.sin(a + 1.6)); R = math.sqrt(max(1, 1040 ** 2 - y * y))
        if e @ Z > -0.1:
            e = at(e[0] * 0.7, 0, -abs(e[2]) - 0.3); e = W.unit(e)
        t_ = np.cross(Y, e); bough([e * R * 0.98 + Y * y - t_ * 330, e * R * 0.93 + Y * (y + 50), e * R * 0.98 + Y * (y - 20) + t_ * 330], 20, 1, "twig")
        for i in range(-4, 5):                                             # with snow along it
            w.part = "snow"
            w.plate(hold(e * R * 0.95 + Y * (y + 158 - 3 * i * i) + t_ * 62 * i, 640, 1140), Y, t_, (58, 26, 58), W.BLUE)


def seeds(w):
    for q in range(16):                                                    # what it has dropped, going round and round
        a = q * 1.31; R = 520 + 26 * (q % 5); p = at(-240 + 300 * math.sin(a * 1.7), -430 - 42 * q * 0.9 + 60 * math.cos(a), 330 * math.cos(a) + 200); d = W.unit(at(math.cos(a), 0.35, math.sin(a))); w.part = "seed"
        p = hold(p, 520, 1120)
        w.rod([hold(p + d * 27 * j, 480, 1140) for j in range(4)], 34, 15, 27, lambda j, *_: CONE if j == 0 else W.BLUE, normal=Y, taper=lambda t: 0.8 + 0.8 * math.sin(math.pi * (0.2 + 0.7 * t)))


def build(w):
    bird(w)
    cone(w)
    seeds(w)
    spruce(w)
    B.first(w, "bill", "eye", "ring", "head", "toe", "leg", "wing", "tail", "body", "scale", "stalk", "seed", "bough", "twig", "needle", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, -460, 1080).tolist(), "target": at(400, -260, 360).tolist(), "fov": 92},
    "bird": {"pos": at(900, 160, 740).tolist(), "target": at(520, 100, 200).tolist(), "fov": 104},
    "behind": {"pos": at(-560, 300, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "ReindeerLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mistletoe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FrostFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
