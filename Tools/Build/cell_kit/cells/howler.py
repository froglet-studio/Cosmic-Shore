"""A howler monkey at sunrise with his mouth wide open, and the core for his throat.

The bone in there is the size of a lemon, and hollow. That is all it is for.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "howler"
SEED = 1200
NAME = "He Is Only Saying Good Morning"
DESCRIPTION = "He does this at sunrise, and he does it before he has got up. Everybody within three miles knows that he is there, and then somebody in the next valley says that they are there too. By breakfast it has all been settled and nobody has had to hit anybody. The noise is made in his throat, in a hollow bone, and his beard stands out all round it. Come up through the beard to the core, in under his chin, past the teeth, over his head and down his tail to the bough it is holding."
PARTS = {"nucleus": "Gorillatower", "membrane": "Monkeyvines", "cytoplasm": ("Swingby", "even"), "sky": "Gullet"}
ORIGIN = {
    "maker": "a living howler monkey in the top of a tree",
    "today": "a loud creature is an angry one",
    "needs": "a creature that shouts in the morning so that nobody has to fight",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, FUR, BEARD = W.TEAMS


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


H = at(0, 690, 300)
F = W.unit(at(0, 0.16, 0.98)); U = W.unit(at(0, 0.98, -0.16))


def face(w):
    w.part = "head"
    ball(w, H - F * 40, (X, U, F), (240, 205, 210), 270, (46, 22, 46), lambda q, d: W.BLUE if q % 9 == 0 else FUR, keep=lambda d: d[2] < 0.42 or d[1] > 0.30)
    c = H + F * 150 - U * 70                                               # the mouth, as wide as it goes
    for ring, (rx, ry, dz) in enumerate(((112, 100, 34), (142, 132, 16), (172, 164, -12))):
        m = (14, 18, 22)[ring]
        for q in range(m):
            a = q / m * math.tau; o = X * math.cos(a) + U * math.sin(a)
            w.part = "lips"
            w.plate(hold(c + X * math.cos(a) * rx + U * math.sin(a) * ry + F * dz, 480, 1134), W.unit(F + o * 0.4), o, (math.tau * rx / m * 0.88, 28, 27), W.BLUE if ring == 2 else BEARD if ring == 0 else FUR)
    for m in (-1, 1):
        for y, s in ((88, -1), (-82, 1)):                                  # four good teeth
            w.part = "tooth"
            w.rod([hold(c + X * m * 48 + U * (y + s * 24 * j) + F * 48, 480, 1134) for j in range(3)], 28, 26, 23, W.BLUE, taper=lambda t: 1.2 - 0.7 * t)
        e = H + X * m * 92 + U * 122 + F * 150
        w.part = "eye"
        for q in range(9):
            a = q / 9 * math.tau; o = X * math.cos(a) + U * math.sin(a)
            w.plate(hold(e + o * 42, 480, 1134), F, o, (27, 28, 24), BEARD)
        w.plate(hold(e + F * 6, 480, 1134), F, X, (42, 26, 42), W.BLUE)
        w.part = "ear"
        for r in range(3):
            for q in range(5):
                a = (q / 4 - 0.5) * 2.0; o = X * m * math.cos(a) + U * math.sin(a)
                w.plate(hold(H - F * 20 + X * m * 236 + U * 40 + o * (20 + 27 * r), 480, 1130), W.unit(F + X * m * 0.3), o, (26 + 9 * r, 21, 26), W.BLUE if r == 2 else FUR)


def beard(w):
    """It stands out all the way round his throat."""
    for ring, (r0, L, back) in enumerate(((505, 9, 300), (520, 12, 170), (535, 13, 20))):
        m = 44
        for q in range(m):
            t = (q + 0.5 * (ring % 2)) / m
            a = math.pi * (0.5 + 0.16 + 1.68 * t)
            o = X * math.cos(a) + Y * math.sin(a)
            n_ = 1 + 0.18 * math.sin(q * 2.4 + ring)
            low = max(0.0, -math.sin(a))
            w.part = "beard"
            LL = int(L * n_ * (0.62 + 0.45 * low))
            w.rod([hold(o * (r0 * 0.93 + 33 * j) + Z * (back - 5 * j + 2.0 * j * j * (ring == 0)) - Y * 1.5 * j * j, 484, 1115) for j in range(LL)], 40, 22, 32, lambda j, *_, LL=LL, q=q: W.BLUE if j == LL - 1 or (j + q) % 8 == 0 else BEARD, normal=Z, taper=lambda s: 1.15 - 0.6 * s)


def body(w):
    P = curve([H - F * 170, at(0, 690, -160), at(20, 540, -480), at(50, 260, -740), at(40, -60, -830)], 610, 930, 40)
    r = [(0, 160), (0.3, 225), (0.75, 190), (1, 110)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 56, 18, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else FUR))
    T = curve([P[-1], at(260, -330, -840), at(620, -520, -620), at(860, -500, -200), at(900, -300, 180), at(890, -60, 250), at(890, 90, 120), at(870, 40, -40), at(860, -90, 40)], 640, 1040, 34)
    r = [(0, 80), (0.6, 58), (1, 34)]
    skin(w, B.Body(B.path(T), r, r, back=Y), len(T), 40, 20, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 3 else FUR))
    for m in (-1, 1):
        for T in ([at(m * 190, 640, 40), at(m * 460, 560, 160), at(m * 700, 640, 260), at(m * 800, 560, 300)], [at(m * 150, 120, -760), at(m * 460, 60, -700), at(m * 760, 200, -420), at(m * 830, 330, -300)]):
            Q = curve(T, 600, 1050, 34)
            r = [(0, 84), (1, 50)]
            skin(w, B.Body(B.path(Q), r, r, back=Z), len(Q), 42, 18, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else FUR))
            for e in range(-2, 3):
                w.part = "finger"
                w.rod([hold(Q[-1] + X * m * (24 + 24 * j) + Y * (e * 26 + 6 * j) + Z * (50 - 12 * j), 480, 1130) for j in range(4)], 22, 20, 24, lambda j, *_: W.BLUE if j == 3 else FUR)


def tree(w):
    for m in (-1, 1):
        for T, r0 in (([at(m * 560, -900, 0), at(m * 800, -640, 60), at(m * 930, -250, 100), at(m * 910, 130, 100), at(m * 880, 420, 60), at(m * 700, 760, -40)], 62), ([at(m * 930, -250, 100), at(m * 880, -120, 420), at(m * 760, 160, 700)], 38), ([at(m * 905, 200, 80), at(m * 900, 330, -380), at(m * 600, 560, -720)], 40)):
            P = curve(T, 700, 1085, 36); n = len(P)
            r = [(0, r0), (1, r0 * 0.5)]
            skin(w, B.Body(B.path(P), r, r, back=Z), n, 42, 24, lambda s, f, i, q: ("bough", W.BLUE if i % 6 == 5 else TREE))
            for i in range(4, n, 2):
                a = i * 2.4
                g = W.unit(P[i] * 0.0006 + at(math.cos(a), 0.5 * math.sin(i), math.sin(a))); s_ = W.unit(np.cross(g, Y)); u = np.cross(s_, g)
                for j in range(5):
                    wd = (34, 66, 78, 58, 26)[j]
                    w.part = "leaf"
                    w.plate(hold(P[i] + g * (r0 + 26 + 35 * j), 560, 1128), u, g, (wd, 21, 32), W.BLUE if j == 2 else TREE)


def build(w):
    face(w)
    beard(w)
    body(w)
    tree(w)
    B.first(w, "tooth", "eye", "lips", "ear", "head", "beard", "finger", "arm", "body", "tail", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "mouth": {"pos": at(-160, 560, 1080).tolist(), "target": at(0, 640, 330).tolist(), "fov": 104},
    "chin": {"pos": at(-300, -700, 860).tolist(), "target": at(0, 200, 120).tolist(), "fov": 112},
    "side": {"pos": at(560, 900, 420).tolist(), "target": at(0, 300, 100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sloth", "Mass"), ("Hummingbird", "Charge"), ("TreeFrog", "Time"), ("Toucan", "Space"))]
HIVES = []
