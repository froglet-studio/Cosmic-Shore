"""A slow loris with both arms in the air, and the core for its stomach.

Everybody thinks it is enjoying this. It is reaching for the poison.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "loris"
SEED = 1073
NAME = "It Is Not Enjoying That"
DESCRIPTION = "If you tickle a slow loris it puts both arms up, and everybody says how sweet, it wants some more. It keeps poison in its elbows. It has put its arms up so as to get at it, and next it is going to bite somebody. The core is its stomach. Fly in there if you must, up under one arm and out past the hand, and do not tickle it."
PARTS = {"nucleus": "Hareandtortoise", "membrane": "Geckos", "cytoplasm": ("Swingby", "even"), "sky": "Slowcoaches"}
ORIGIN = {
    "maker": "a living loris and the fig that it lives in",
    "today": "what a creature is about to do cannot be read from how it stands",
    "needs": "a creature with a warning that looks like a welcome, so that a pilot has to learn which of the two it is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUR, MASK, BOUGH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def head(w):
    h = at(0, 745, 90)
    F = W.unit(at(0.05, -0.20, 1))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)

    def look(q, d):
        eye = math.hypot(abs(d[0]) - 0.46, d[1] - 0.06)
        if d[2] > 0 and abs(d[0]) < 0.12 and d[1] > -0.5:
            return W.BLUE
        if d[2] > 0 and (eye < 0.40 or (d[1] > 0.1 and abs(abs(d[0]) - 0.40) < 0.16)):
            return MASK
        return FUR
    w.part = "head"
    ball(w, h, (S_, U, F), (270, 214, 214), 250, (46, 10, 46), look)
    for m in (-1, 1):
        n_ = W.unit(F * 0.90 + S_ * m * 0.40)
        e = h + S_ * m * 128 + U * 14 + F * 205
        w.part = "eye"
        w.ring(e, n_, 96, 26, 34, 34, MASK, face="axis")
        for r, dom, k in ((68, BOUGH, 26), (42, BOUGH, 34), (15, W.BLUE, 40)):
            w.ring(e + n_ * (k - 16), n_, r, 24 if r > 20 else 14, 26 if r > 20 else 16, 20, dom, face="axis")
        w.part = "ear"
        for k in range(5):
            a = 0.25 + 0.30 * k
            w.plate(h + S_ * m * (262 * math.cos(a) + 22) + U * (206 * math.sin(a) + 40), F, W.unit(S_ * m * math.cos(a) + U * math.sin(a)), (44, 24, 60), MASK)
    w.part = "nose"
    ball(w, h + F * 236 - U * 74, (S_, U, F), (46, 34, 34), 24, (22, 16, 22), MASK)


def coat(w):
    """A body with the front left open."""
    for q, d in enumerate(W.fibonacci(620)):
        dx, dy, dz = d @ X, d @ Y, d @ Z
        if dz > 0.34 + 0.07 * math.sin(5 * math.atan2(dy, dx)):
            continue
        r = 492 + 60 * max(0, -dy) + 34 * abs(dx)
        if dy > 0.93:
            continue
        hem = dz > 0.17
        g = -Y - d * (-Y @ d)
        w.part = "hem" if hem else "coat"
        w.plate(d * r, W.unit(d + Y * 0.14), W.unit(g), (52, 34 if hem else 6, 56), W.BLUE if hem and q % 3 == 0 else MASK if hem else FUR)


def arms(w):
    for m in (-1, 1):
        P = [at(m * 380, 470, -130), at(m * 760, 420, -60), at(m * 860, 640, 60), at(m * 640, 960, 190)]
        tube(w, P, [(0, 128), (0.45, 92), (0.6, 88), (1, 52)], [(0, 118), (0.45, 86), (0.6, 82), (1, 48)], 20, 42,
             lambda s, f, i, q: ("elbow", MASK) if 0.44 < s < 0.58 else ("arm", W.BLUE if (i * 2 + q) % 9 == 0 else FUR), back=X * m, lo=500, hi=1090, thick=9)
        e = at(m * 632, 950, 200)
        d0 = W.unit(at(-m * 0.30, 0.90, 0.30))
        s_ = W.unit(np.cross(d0, Z))
        w.part = "palm"
        ball(w, hold(e, 500, 1090), (s_, Z, d0), (62, 34, 54), 30, (30, 18, 30), MASK)
        for j in range(5):
            a = -1.15 + 0.52 * j
            d = W.unit(d0 * math.cos(a) + s_ * math.sin(a))
            w.part = "finger"
            w.rod([hold(e + d * L - Z * 0.0012 * L * L * 0.5, 500, 1138) for L in (74, 112, 150, 186)], 26, 24, 34, MASK, normal=Z, taper=lambda t: 1.15 - 0.35 * t)
        P = [at(m * 330, -470, -100), at(m * 640, -540, 120), at(m * 560, -760, 330), at(m * 330, -800, 330)]
        tube(w, P, [(0, 140), (0.5, 96), (1, 56)], [(0, 128), (0.5, 90), (1, 52)], 16, 42, lambda s, f, i, q: ("leg", W.BLUE if (i * 2 + q) % 9 == 0 else FUR), back=X * m, lo=500, hi=1090, thick=9)


BOUGH_LINE = [(-1010, -300, 120), (-760, -700, 230), (-330, -905, 330), (120, -930, 340), (560, -840, 260), (960, -470, 60)]


def bough(w):
    pts = [hold(at(*p), 700, 1075) for p in BOUGH_LINE]
    C = W.resample(np.array([hold(p, 700, 1075) for p in B.bezier(pts, 80)]), 46)
    b = B.Body(B.path(C), 74, 74, back=Y)
    skin(w, b, 44, 40, 20, lambda s, f, i, q: ("bough", W.BLUE if (i + 2 * q) % 11 == 0 else BOUGH))
    for m in (-1, 1):                                                      # feet that do not let go
        s = 0.5 + m * -0.17
        s = min((abs((b.path(t) @ X) - m * 330), t) for t in np.linspace(0, 1, 200))[1]
        for j in range(4):
            c, z, o, s_ = b.frame(min(0.98, s + 0.028 * (j - 1.5)))
            w.part = "toe"
            w.rod([c + (o * math.cos(f) + s_ * math.sin(f)) * 104 for f in np.linspace(-1.5, 1.5, 8)], 30, 24, 36, MASK, normal=None)
    for i in range(16):                                                    # leaves
        c, z, o, s_ = b.frame(0.03 + 0.94 * i / 15)
        f = 2.0 + 2.2 * ((i * 7) % 5) / 5
        d = W.unit(o * math.cos(f) + s_ * math.sin(f) + z * 0.5 * (-1) ** i)
        w.part = "leaf"
        for k in range(4):
            wide = (34, 58, 50, 22)[k]
            w.plate(hold(c + d * (104 + 42 * k), 480, 1140), np.cross(d, W.unit(np.cross(d, z))), d, (wide, 16, 39), BOUGH)


def build(w):
    head(w)
    arms(w)
    bough(w)
    coat(w)
    B.first(w, "eye", "nose", "ear", "finger", "palm", "toe", "elbow", "head", "arm", "leg", "bough", "leaf", "hem", "coat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 700, 940).tolist(), "target": at(0, 640, 0).tolist(), "fov": 100},
    "arm": {"pos": at(-1050, 240, 480).tolist(), "target": at(-420, 600, 0).tolist(), "fov": 110},
    "below": {"pos": at(420, -560, 980).tolist(), "target": at(40, -500, 100).tolist(), "fov": 110},
}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tarsier", "Time"), ("Moth", "Charge"), ("TreeFrog", "Mass"), ("Gecko", "Space"))]
HIVES = []
