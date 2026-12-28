"""A ribbon eel that has come almost all the way out of its hole and gone once round the core to see who is on the other side.

It was black as a child, then blue. It will be yellow when it is his turn to be a mother.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ribboneel"
SEED = 1215
NAME = "He Is Going to Be a Mother"
DESCRIPTION = "He lives in a hole in the sand with nothing showing but his face, and his mouth is always open, because that is how he breathes, although it looks as if he has just been told something. On the end of his nose there are two leaves. When he is older he will turn yellow all over and lay eggs, and nobody will make any remark. Follow the yellow fin along from the hole, all the way round the core, through the last loop of it, and in between the leaves."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Upforthewedding", "cytoplasm": ("Bubbles", "knot"), "sky": "Toedancers"}
ORIGIN = {
    "maker": "a living ribbon eel in the coral sand",
    "today": "a creature is one thing for life",
    "needs": "a creature that takes turns at being each",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EEL, SAND, FIN = W.TEAMS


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


def way():
    P = [at(-560, -960, 60), at(-640, -800, 60)]
    for a in np.linspace(3.85, -0.40, 34):
        R = 690 + 44 * math.sin(4.2 * a)
        P.append(at(R * math.cos(a), R * math.sin(a), 210 * math.sin(3.1 * a + 0.6) - 30))
    P += [at(740, -170, 190), at(760, -50, 320), at(720, 80, 410)]
    return curve(P, 560, 1105, 34)


def eel(w):
    P = way(); b = B.path(P); n = len(P)
    wide = [(0, 50), (0.7, 60), (0.93, 62), (1, 52)]; tall = [(0, 78), (0.6, 104), (0.93, 92), (1, 62)]

    def out(s):
        p = b(s); g = W.unit(b(min(1, s + 0.01)) - b(max(0, s - 0.01))); o = p + Z * (0.4 * p[2] if s > 0.85 else 0)
        if s > 0.9:
            o = o * (1 - (s - 0.9) * 10) + Y * 700 * (s - 0.9) * 10
        o = o - g * (o @ g); return W.unit(o), g, p
    for i in range(n - 1):
        s = (i + 0.5) / (n - 1); o, g, p = out(s); sd = np.cross(g, o)
        L = np.linalg.norm(b(min(1, s + 0.5 / n)) - b(max(0, s - 0.5 / n)))
        wd = np.interp(s, *zip(*wide)); hi = np.interp(s, *zip(*tall)); m = 12
        for q in range(m):
            f = (q + 0.5) / m * math.tau; v = o * math.cos(f) * hi + sd * math.sin(f) * wd
            nn = W.unit(o * math.cos(f) / hi + sd * math.sin(f) / wd); e = np.cross(g, nn)
            step = np.linalg.norm(o * -math.sin(f) * hi + sd * math.cos(f) * wd) * math.tau / m
            w.part = "eel"
            w.plate(hold(p + v, 474, 1134), nn, g, (step * 0.88, 14, L * 0.88), W.BLUE if i % 7 == 6 else EEL)
        ht = 128 * min(1, s * 6) * min(1, (1.0 - s) * 14 + 0.15)           # the yellow fin, rippling
        for j in range(max(1, int(ht / 40))):
            w.part = "fin"
            w.plate(hold(p + o * (hi + 34 + 40 * j) + sd * (16 + 13 * j) * math.sin(0.75 * i), 474, 1138), W.unit(sd + g * 0.35 * math.cos(0.75 * i)), o, (L * 0.84, 34, 36), W.BLUE if j == int(ht / 40) - 1 and i % 2 else FIN)
    return P


def face(w, P):
    F = W.unit(at(-0.74, 0.14, 0.62)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S); c = P[-1] + F * 60
    w.part = "head"
    ball(w, c, (S, V, F), (118, 122, 150), 170, (36, 24, 36), lambda q, d: W.BLUE if q % 11 == 0 else EEL, keep=lambda d: np.linalg.norm(c + S * d[0] * 118 + V * d[1] * 122 + F * d[2] * 150) > 480)
    up, dn = W.unit(F + V * 0.30), W.unit(F - V * 0.62)
    for name, d, o, k, dom in (("snout", up, V * 40, 1.0, EEL), ("jaw", dn, V * -56, 0.86, FIN)):     # always open
        Q = [hold(c + o + d * x * k, 486, 1125) for x in (70, 130, 200, 270, 330)]
        skin(w, B.Body(B.path(Q), [(0, 92 * k), (0.6, 74 * k), (1, 40 * k)], [(0, 54 * k), (0.6, 42 * k), (1, 26 * k)], back=V), 8, 34, 24, lambda s, f, i, q, dom=dom, name=name: (name, W.BLUE if i == 6 else dom))
    t = c + V * 40 + up * 350
    for m in (-1, 1):                                                      # the two leaves
        g = W.unit(F * 0.30 + V * 0.66 + S * m * 0.70); u = W.unit(np.cross(g, F))
        for j in range(5):
            w.part = "leaf"
            w.plate(hold(t + S * m * 24 + g * (16 + 30 * j), 486, 1138), W.unit(np.cross(g, u)), g, ((22, 42, 60, 62, 34)[j], 22, 28), W.BLUE if j == 0 else FIN)
        n_ = W.unit(S * m * 0.86 + V * 0.42 + F * 0.28); e = c + S * m * 96 + V * 62 + F * 62
        w.part = "eye"
        for q in range(10):
            a = q / 10 * math.tau; uu = W.unit(np.cross(n_, V)); vv = np.cross(n_, uu); o = uu * math.cos(a) + vv * math.sin(a)
            w.plate(hold(e + n_ * 34 + o * 46, 486, 1136), n_, o, (28, 28, 27), FIN)
        w.plate(hold(e + n_ * 46, 486, 1136), n_, V, (46, 28, 46), SAND)
    for q in range(3):                                                     # whiskers under the chin
        w.part = "whisker"
        o = c - V * 100 + dn * 270 + S * (q - 1) * 26
        w.rod([hold(o - V * (30 + 29 * j) + F * 6 * j, 486, 1136) for j in range(4)], 16, 16, 27, FIN)


def sand(w):
    h = W.unit(at(-560, -960, 60))
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.66 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)) or math.acos(min(1, d @ h)) < 0.13:
            continue
        k = math.sin(13 * (d @ X) + 2.5 * math.sin(3 * (d @ Z)))
        w.part = "sand"
        w.plate(d * (1094 + 18 * k), -d, W.unit(np.cross(d, at(0.2, 0, 1))), (58, 22, 58), W.BLUE if k > 0.88 else SAND)
    s_ = W.unit(np.cross(h, Z)); v = np.cross(h, s_)
    for k in range(3):                                                     # the rim of his hole
        for q in range(14):
            a = (q + 0.5 * (k % 2)) / 14 * math.tau; o = s_ * math.cos(a) + v * math.sin(a)
            w.part = "rim"
            w.plate(h * (1072 - 30 * k) + o * (142 - 8 * k), W.unit(o - h * 0.4), h, (54, 32, 34), W.BLUE if (q + k) % 5 == 0 else SAND)
    for q in range(16):                                                    # bits of coral
        a = 0.7 + q * 0.36; r = 0.46 + 0.2 * ((q * 0.7549) % 1); d = W.unit(at(math.sin(a) * r, -math.sqrt(1 - r * r), math.cos(a) * r))
        if d @ h > 0.93:
            continue
        for e in range(5):
            g = W.unit(-d + at(math.cos(e * 1.26 + q), 0.3, math.sin(e * 1.26 + q)) * 0.7); w.part = "coral"
            w.rod([hold(d * 1060 + g * (26 + 34 * j), 600, 1130) for j in range(3 + (e + q) % 3)], 28, 28, 32, lambda j, *_: W.BLUE if j == 0 else SAND)


def build(w):
    P = eel(w)
    face(w, P)
    sand(w)
    B.first(w, "eye", "leaf", "whisker", "snout", "jaw", "head", "eel", "fin", "rim", "coral", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 230, 1070).tolist(), "target": at(570, 90, 460).tolist(), "fov": 96},
    "hole": {"pos": at(-900, -420, 560).tolist(), "target": at(-420, -560, 40).tolist(), "fov": 108},
    "behind": {"pos": at(520, 420, -900).tolist(), "target": at(0, 0, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Eel", "Mass"), ("Krill", "Charge"), ("Seahorse", "Time"), ("Octopus", "Space"))]
HIVES = []
