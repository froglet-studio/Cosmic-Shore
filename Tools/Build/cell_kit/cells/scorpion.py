"""A scorpion with her young on her back, and her tail up over the core in case anybody should wake them.

They are born alive, and climb up her claws, and ride until their first change of skin. She glows at night, and nobody is sure why.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "scorpion"
SEED = 821
NAME = "Mind the Children"
DESCRIPTION = "A scorpion has put her tail up over the core and opened her claws round it. She has nineteen reasons, and they are all asleep on her back. Fly in between the claws, up under the arch of the tail to the sting, and then very quietly along her back past the children. One of them has fallen off."
PARTS = {"nucleus": "Cannotreach", "membrane": "Beetles", "cytoplasm": ("Cobweb", "even"), "sky": "Apointtomake"}
ORIGIN = {
    "maker": "a living scorpion and the first warm night of the year",
    "today": "a creature defends itself, and is on its own from the moment that it is born",
    "needs": "a mother: a creature whose young ride on it, and which gets more dangerous the more of them there are",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YOUNG, GLOW, SHELL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def body(w):
    P = (at(-560, -560, 0), at(-300, -690, 0), at(120, -760, 0), at(420, -700, 0))
    b = B.Body(B.path([hold(p, 560, 1000) for p in P], 40), [(0, 150), (0.12, 206), (0.45, 236), (0.8, 196), (1, 96)], [(0, 92), (0.3, 116), (0.8, 104), (1, 76)], back=Y)
    skin(w, b, 24, 48, 22, lambda s, f, i, q: ("belly", GLOW) if abs(f) > 1.9 else ("plate line", W.BLUE) if i > 7 and i % 3 == 0 else ("shield" if i <= 7 else "back", SHELL))
    for m in (-1, 1):
        w.part = "eye"
        for j, (s, f) in enumerate(((0.10, 0.16), (0.03, 0.95), (0.06, 1.12))):
            p, o = b.at(s, m * f, 22), b.out(s, m * f)
            w.plate(p, o, X, (44 - 12 * min(j, 1),) * 1 + (24, 44 - 12 * min(j, 1)), GLOW)
        for j in range(4):                                                 # legs
            s = 0.16 + 0.10 * j
            r = b.at(s, m * 1.6, -10)
            fx = -160 + 130 * j
            k = hold(r + Z * m * 230 + Y * 210 + X * fx * 0.5, 500, 1090)
            f = hold(r + Z * m * 400 - Y * 230 + X * fx * 1.3, 500, 1100)
            tube(w, (r, r + (k - r) * 0.7 + Y * 30, k, k + (f - k) * 0.6 + Z * m * 40, f), [(0, 40), (0.5, 28), (1, 11)], [(0, 40), (0.5, 28), (1, 11)], 15, 28, lambda u, h, i, q: ("leg", W.BLUE if i in (5, 10) else SHELL), lo=490, hi=1118, thick=14)
    return b


def tail(w, b):
    """Five beads and a sting."""
    K = [b.path(1.0), at(700, -560, 0), at(930, -200, 0), at(930, 230, 0), at(700, 620, 0), at(300, 830, 0), at(-90, 850, 20)]
    for i in range(1, 6):
        a, c = hold(K[i], 560, 1000), hold(K[i + 1], 560, 1000)
        if i == 1:
            a = hold(b.path(1.0) + (a - b.path(1.0)) * 0.35, 560, 1000)
        g = W.unit(c - a)
        r = 112 - 7 * i
        o = W.unit(a + c)
        q = B.Body(B.path([a + g * 14, a + (c - a) * 0.33 + o * 22, a + (c - a) * 0.67 + o * 22, c - g * 14], 20), [(0, r * 0.70), (0.5, r), (0.9, r * 0.92), (1, r * 0.66)], [(0, r * 0.70), (0.5, r), (0.9, r * 0.92), (1, r * 0.66)], back=Z)
        skin(w, q, 8, 40, 20, lambda s, f, k, j: ("bead", W.BLUE if k in (0, 7) else GLOW if j % 4 == 0 else SHELL))
    e = hold(K[6], 560, 1000)
    w.part = "sting"
    c = hold(e + at(-110, -30, 10), 560, 1000)
    ball(w, c, (Z, Y, X), (104, 100, 124), 118, (36, 18, 36), GLOW)
    S = [c + at(-90, 10, 0), c + at(-220, -10, 0), c + at(-300, -110, 0), c + at(-290, -230, 0)]
    R = W.resample(np.array([hold(p, 482, 1110) for p in B.bezier(S, 24)]), 38)
    w.rod(R, 72, 64, 37, GLOW, normal=Z, taper=lambda t: 1.1 - 0.95 * t)


def claws(w, b):
    for m in (-1, 1):
        r = b.at(0.05, m * 1.4, 0)
        elbow = hold(at(-700, -470, m * 520), 540, 1040)
        wrist = hold(at(-860, -60, m * 480), 540, 1040)
        tube(w, (r, r + (elbow - r) * 0.6 - Y * 60, elbow), [(0, 52), (0.6, 74), (1, 56)], [(0, 52), (0.6, 74), (1, 56)], 10, 38, lambda s, f, i, q: ("arm", W.BLUE if i == 9 else SHELL))
        tube(w, (elbow, (elbow + wrist) / 2 - X * 60, wrist), [(0, 56), (0.5, 88), (1, 62)], [(0, 56), (0.5, 88), (1, 62)], 10, 38, lambda s, f, i, q: ("arm", W.BLUE if i == 9 else SHELL))
        g = W.unit(at(0.42, 0.82, -m * 0.10))                               # the hand, and two fingers, open
        c = hold(wrist + g * 150, 540, 1010)
        s_ = W.unit(Z * m - g * (Z * m @ g))
        n = np.cross(g, s_)
        w.part = "hand"
        ball(w, c, (n, s_, g), (128, 108, 176), 170, (40, 20, 42), lambda q, d: GLOW if abs(d[0]) < 0.14 else SHELL)
        for t, L in ((-1, 390), (1, 330)):
            u = n * t if n @ X * t > 0 else n * t
            F = [c + g * 140 + u * 66, c + g * (140 + L * 0.4) + u * 150, c + g * (140 + L * 0.8) + u * 120, c + g * (140 + L) + u * 30]
            f = tube(w, F, [(0, 58), (0.5, 42), (1, 14)], [(0, 58), (0.5, 42), (1, 14)], 11, 32, lambda s, h, i, q: ("finger", SHELL), back=s_, lo=486, hi=1118, thick=16)
            w.part = "tooth"
            for j in range(6):
                s = 0.18 + 0.13 * j
                p, z_, a_, b_ = f.frame(s)
                w.plate(hold(p - u * (f.wide(s) + 18), 480, 1125), s_, u, (18, 18, 26), GLOW)


def young(w, b):
    """Nineteen, asleep, and one on the ground."""
    def one(p, o, g, k):
        a = np.cross(o, g)
        w.part = "child"
        for j, (x, wd, L) in enumerate(((36, 40, 34), (0, 54, 34), (-36, 46, 34))):
            w.plate(p + g * x * k, o, g, (wd * k, 26 * k, L * k), YOUNG)
        for j in range(4):                                                 # each has a tail, and has put it up
            t = 0.55 * j
            w.plate(p + g * (-62 - 24 * math.sin(t)) * k + o * (10 + 27 * j) * k, W.unit(g * math.cos(t) + o * 0.2), W.unit(o + g * 0.35 * j), (18 * k, 16 * k, 23 * k), YOUNG if j < 3 else W.BLUE)
        for m in (-1, 1):
            w.plate(p + g * 66 * k + a * m * 32 * k + o * 6 * k, o, W.unit(g + a * m * 0.4), (18 * k, 18 * k, 34 * k), YOUNG)
    n = 0
    for i in range(6):
        for j in range(4):
            s, f = 0.28 + 0.125 * i, (j - 1.5) * 0.56 + 0.16 * (i % 2)
            if n == 18 or abs(f) > 1.1:
                continue
            o = b.out(s, f)
            g = W.unit(-X * math.cos(1.3 * math.sin(n * 2.4)) + Z * math.sin(1.3 * math.sin(n * 2.4)))
            one(b.at(s, f, 30), o, W.unit(g - o * (g @ o)), 1.0)
            n += 1
    one(at(-260, -900, 470), Y, W.unit(X * 0.6 - Z * 0.8), 1.35)


def ground(w):
    for q, d in enumerate(W.fibonacci(330)):
        if d @ Y > -0.60:
            continue
        r = 1070 + 26 * math.sin(5 * (d @ X) + 2 * (d @ Z))
        w.part = "stone"
        g = W.unit(np.cross(d, Z + X * 0.3 * math.sin(q * 1.3)))
        w.plate(d * r, d, g, (128 + 16 * math.sin(q), 40, 128 + 16 * math.cos(q)), W.BLUE if q % 4 else YOUNG)


def build(w):
    b = body(w)
    young(w, b)
    tail(w, b)
    claws(w, b)
    ground(w)
    B.first(w, "eye", "child", "sting", "tooth", "finger", "hand", "bead", "arm", "leg", "plate line", "shield", "back", "belly", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(330, 200, 1100).tolist(), "target": at(-20, 10, 0).tolist(), "fov": 114},
    "claws": {"pos": at(-1130, 60, 0).tolist(), "target": at(-200, 0, 0).tolist(), "fov": 112},
    "children": {"pos": at(-160, -250, 920).tolist(), "target": at(-20, -660, 0).tolist(), "fov": 82},
    "sting": {"pos": at(520, 760, 800).tolist(), "target": at(120, 640, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Ocotillo", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PricklyPear", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Deathstalker", "Charge"), ("WhipSpider", "Space"), ("Hopper", "Time"), ("Beetle", "Mass"))]
HIVES = []
