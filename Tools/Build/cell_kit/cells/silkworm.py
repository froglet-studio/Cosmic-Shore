"""A silkworm nearly finished, with the core inside with it.

It is all one thread. It has been shaking its head for three days.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "silkworm"
SEED = 1117
NAME = "It Is All One Piece"
DESCRIPTION = "There is half a mile of thread in this, and there is only one end. The caterpillar has made it out of its own spit, by standing in the middle and moving its head from side to side in an eight, about once a second, for three days. When it gets to the end of the thread it will be shut in, and that is the idea. The core is in there with it. Get in at the gap while there is one, and follow the caterpillar round."
PARTS = {"nucleus": "Spinningwheel", "membrane": "Comesundone", "cytoplasm": ("Nibbling", "layers"), "sky": "Seamstress"}
ORIGIN = {
    "maker": "a living silkworm in a mulberry tree",
    "today": "a creature finds a place to hide in",
    "needs": "a creature that makes a room round itself from the inside, out of one line, and comes out of it as something else",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WORM, LEAF, SILK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


AX = W.unit(at(0.22, 0.95, 0.20))
S1 = W.unit(X - AX * (X @ AX))
S2 = np.cross(S1, AX) if np.cross(S1, AX) @ Z > 0 else -np.cross(S1, AX)


def shell(a, e, k=1.0):
    return (AX * math.sin(e) * 850 + (S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(e) * 745) * k


def gap(p):
    """Where it has not got to yet."""
    d = W.unit(p)
    x, y, z = d @ X, d @ Y, d @ Z
    return z > 0.30 and (x / 0.66) ** 2 + ((y + 0.02) / 0.62) ** 2 < 1


def cocoon(w):
    for layer, (n, k, wd) in enumerate(((21, 1.0, 21), (17, 1.07, 24))):
        P = []
        for t in np.linspace(0, 1, 9000):                                  # an eight, and another eight next to it
            a = math.tau * t * (5 + layer) + 0.55 * math.sin(math.tau * t * n * 4) + layer
            e = 1.33 * math.sin(math.tau * t * n + 0.4 * layer) 
            P.append(shell(a, e, k + 0.012 * math.sin(math.tau * t * 37)))
        P = np.array(P)
        R = W.resample(P, 47)
        for i in range(len(R) - 1):
            p = (R[i] + R[i + 1]) / 2
            if gap(p) or not 480 < np.linalg.norm(p) < 1120:
                continue
            w.part = "silk"
            w.plate(p, W.unit(p), W.unit(R[i + 1] - R[i]), (wd, 9, 43), W.BLUE if (i // 6) % 5 == 0 else SILK)
    for i in range(44):                                                    # a loose edge
        a = i / 44 * math.tau
        d = at(0.64 * math.cos(a), 0.60 * math.sin(a) - 0.02, 0)
        d = d + Z * math.sqrt(max(0.05, 1 - d @ d))
        g = W.unit(at(math.cos(a), math.sin(a), 0) * -1 + Z * (0.3 + 0.3 * math.sin(i * 2.1)))
        w.part = "end"
        w.rod([hold(d * 790 + g * s, 480, 1120) for s in range(0, 70 + 40 * (i % 3), 34)], 18, 16, 32, SILK, normal=Z)


LINE = polar([(118, 580, -120), (150, 585, -60), (186, 590, 0), (222, 590, 60), (258, 590, 120), (296, 590, 180), (334, 590, 260), (360, 570, 420), (388, 470, 570)])


def worm(w):
    b = B.Body(LINE, [(0, 40), (0.08, 74), (0.8, 84), (0.93, 92), (1, 70)], [(0, 40), (0.08, 72), (0.8, 82), (0.93, 90), (1, 68)])
    skin(w, b, 58, 36, 26, lambda s, f, i, q: ("worm", W.BLUE if i % 5 == 0 else WORM))
    for i in range(2, 13):                                                 # portholes to breathe by, and a pair of feet
        s = i / 14
        c, z, o, s_ = b.frame(s)
        for m in (-1, 1):
            w.part = "porthole"
            w.plate(hold(b.at(s, m * math.pi / 2, 14), 474, 1138), b.out(s, m * math.pi / 2), Y, (28, 22, 28), LEAF)
            if i in (1, 4, 5, 6, 7) or i > 10:
                p = b.at(s, m * 2.4, 14)
                w.part = "foot"
                w.plate(hold(p, 474, 1138), b.out(s, m * 2.4), Y, (34, 40, 34), WORM)
    e = LINE(1.0); g = W.unit(LINE(1.0) - LINE(0.96))
    U = W.unit(Y - g * (Y @ g)); S_ = np.cross(U, g)
    w.part = "head"
    ball(w, e + g * 60, (S_, U, g), (104, 100, 92), 100, (36, 26, 36), lambda q, d: W.BLUE if abs(d[0]) < 0.12 else WORM)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, e + g * 116 + S_ * m * 64 + U * 34, (S_, U, g), (34, 34, 34), 22, (23, 18, 23), LEAF)
    c = LINE(0.03)
    w.part = "tail horn"
    w.rod([hold(c + W.unit(c) * (56 + 30 * j) - W.unit(LINE(0.06) - c) * 12 * j, 480, 1100) for j in range(3)], 24, 22, 28, LEAF, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    P = [e + g * 160, e + g * 200 + X * 60, at(560, 160, 520)]             # the end of the thread
    w.part = "spit"
    w.rod(W.resample(np.array([hold(p, 480, 1120) for p in B.bezier(P, 30)]), 34), 15, 15, 30, SILK, normal=Z)


def mulberry(w):
    P = [at(-1040, -160, -300), at(-900, 620, -380), at(-300, 1000, -260), at(520, 960, -160), at(980, 420, -240)]
    R = W.resample(np.array([hold(p, 985, 1090) for p in B.bezier(P, 80)]), 46)
    w.part = "twig"
    w.rod(R, 60, 56, 45, LEAF, normal=Z, taper=lambda t: 1.4 - 0.8 * t)
    for i in range(2, len(R), 4):                                          # and what is left of its dinner
        m = 1 if (i // 4) % 2 else -1
        g = W.unit(R[min(len(R) - 1, i + 1)] - R[i - 1]); o = W.unit(R[i])
        d = W.unit(g * 0.4 + Z * 0.9 * m - o * 0.35); s = W.unit(np.cross(d, o)); n = np.cross(s, d)
        for j in range(6):
            u = (j + 0.5) / 6
            half = 92 * math.sin(math.pi * (0.12 + 0.80 * u) ** 0.75)
            for q in range(4):
                v = (q + 0.5) / 4 * 2 - 1
                if (i + j * 3 + q * 5) % 9 == 0:
                    continue
                w.part = "leaf"
                w.plate(hold(R[i] + d * (40 + 240 * u) + s * v * half - o * 40 * u * u, 480, 1138), W.unit(n + s * v * 0.3), d, (half / 2 * 0.88, 34, 36), W.BLUE if q in (1, 2) and j % 2 and i % 8 == 2 else LEAF)
    for k in range(7):                                                     # threads it hung the whole thing up by
        a = -0.9 + 0.3 * k
        p = shell(math.pi / 2 + a * 2, 1.15, 1.08)
        t = R[min(len(R) - 1, 6 + 3 * k)]
        w.part = "guy"
        w.rod(W.resample(np.array([p, t * 0.985]), 44), 13, 13, 40, SILK, normal=Z)


def build(w):
    worm(w)
    cocoon(w)
    mulberry(w)
    B.first(w, "eye", "head", "porthole", "tail horn", "spit", "foot", "worm", "end", "silk", "twig", "leaf", "guy")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-60, 100, 1040).tolist(), "target": at(420, 180, 380).tolist(), "fov": 95},
    "side": {"pos": at(960, -260, 620).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-420, 260, -1040).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "LeafSpray", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Mass"), ("Ichneumon", "Charge"), ("Midge", "Time"), ("Siskin", "Space"))]
HIVES = []
