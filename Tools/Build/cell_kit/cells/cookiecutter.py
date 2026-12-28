"""A cookiecutter shark leaving a whale with one round bite, and the bite is the core.

The whale has noticed something. It will have stopped by the time it looks.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cookiecutter"
SEED = 1249
NAME = "One Round Bite"
DESCRIPTION = "It is as long as your arm and it has a go at everything. Whales, tunny, great white sharks and once a submarine. It hangs in the dark with its belly lit up green, all but one collar, and that dark collar looks like some small fish. When something large comes up to eat the small fish, it puts its lips on the large thing's side, shuts its teeth and spins. It comes away with one perfect round plug like a scoop of ice cream, and here it goes with it. Come up along the whale between the old scars, out through the new hole, and all the way round the shark while it chews."
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Fathoms", "cytoplasm": ("Krill", "even"), "sky": "Atouchoffthetop"}
ORIGIN = {
    "maker": "a living cookiecutter shark, and a living whale going by",
    "today": "a creature eats another creature whole",
    "needs": "a creature that only wants a bit",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIGHT, WHALE, SHARK = W.TEAMS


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


def shark(w):
    P = curve([at(330, 480, 240), at(620, 420, 330), at(850, 120, 330), at(800, -260, 330), at(520, -590, 330), at(120, -760, 300), at(-300, -770, 200), at(-610, -640, 60)], 560, 1050, 31); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 150), (0.10, 176), (0.4, 176), (0.75, 96), (1, 36)], [(0, 150), (0.10, 176), (0.4, 176), (0.75, 96), (1, 40)], back=Z), n, 38, 17,
         lambda s, f, i, q: ("body", SHARK if 0.17 < i / n < 0.25 else LIGHT if (q % 3 != 2 and i % 2 == 0 and i > 6) else W.BLUE if i % 6 == 5 else SHARK))
    c = P[0]; g = W.unit(-c); u = W.unit(Z - g * (Z @ g)); s = np.cross(u, g)
    for r, (R, d_, dm, part) in enumerate(((150, 0, SHARK, "lip"), (176, 26, SHARK, "lip"), (120, 34, W.BLUE, "tooth"))):   # lips like a cup, teeth like a saw
        k = int(math.tau * R / 40)
        for q in range(k):
            a = q / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = part
            w.plate(hold(c + g * d_ + o * R, 424, 1130), W.unit(o - g * 0.4), g if part == "tooth" else W.unit(np.cross(o, g)), (28, 24, 46) if part == "tooth" else (34, 34, 38), dm)
    for m in (-1, 1):
        n_ = W.unit(Z * 0.86 + W.unit(np.cross(W.unit(P[6] - P[4]), Z)) * m * 0.62); e = P[5] + n_ * 178; a_ = W.unit(np.cross(n_, Y)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(e + n_ * 6, 474, 1120), (a_, b_, n_), (62, 62, 48), 26, (30, 24, 30), lambda q, d: W.BLUE if math.hypot(d[0], d[1]) < 0.5 else LIGHT, keep=lambda d: d[2] > 0.1)
    def fin(i, d, L, wd, sweep):
        g_ = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); d = W.unit(d - g_ * (d @ g_)); nn = np.cross(d, g_); r = np.interp(i / n, (0, 0.10, 0.4, 0.75, 1), (150, 176, 176, 96, 36)); K = max(2, int(L / 38))
        for j in range(K):
            t = (j + 0.5) / K; k = max(1, round(wd * (1 - 0.6 * t) / 38))
            for q in range(k):
                w.part = "fin"
                w.plate(hold(P[i] + d * (r + L * t) + g_ * (sweep * L * t + (q - (k - 1) / 2) * 38), 470, 1130), nn, d, (35, 18, 36), W.BLUE if j == K - 1 else SHARK)
    fin(int(n * 0.70), Z, 130, 130, 0.5)
    fin(int(n * 0.80), Z, 110, 120, 0.5)
    fin(int(n * 0.24), X + 0.4 * Z, 130, 120, 0.5)
    fin(int(n * 0.76), -Y, 110, 110, 0.5)
    fin(n - 2, Z + 0.3 * Y, 250, 170, 0.5)
    fin(n - 2, -Z - 0.2 * Y, 190, 150, 0.5)


HOLES = [(at(-0.42, 0.86, 0.30), 230, 1), (at(-0.94, 0.20, 0.28), 120, 0), (at(-0.80, 0.52, -0.32), 110, 0), (at(-0.30, 0.90, -0.34), 105, 0), (at(-0.93, -0.18, -0.30), 118, 0), (at(-0.66, 0.44, 0.62), 104, 0), (at(0.18, 0.95, -0.12), 96, 0)]


def whale(w):
    """One flank of it, which is all that there is room for."""
    ax = W.unit(at(-0.80, 0.58, 0.05))
    for q, d in enumerate(W.fibonacci(4300)):
        c_ = d @ ax; along = d @ W.unit(np.cross(ax, Z)); 
        if c_ < 0.36 + 0.10 * abs(d @ Z):
            continue
        p = d * (1085 + 36 * c_); hit = None
        for h, R, new in HOLES:
            r = np.linalg.norm(p - W.unit(h) * np.linalg.norm(p))
            if r < R:
                hit = (r / R, new)
        if hit and hit[1] or hit and hit[0] > 0.82:
            continue
        w.part = "scar" if hit else "whale"
        groove = math.sin(26 * (d @ Z)) > 0.72
        w.plate(p * (1.0 if not hit else 1.022), -d, W.unit(np.cross(d, Z)), (50, 26, 50), W.BLUE if (hit and hit[0] > 0.5) or (not hit and groove) else WHALE)
    for h, R, new in HOLES:
        h = W.unit(h); a_ = W.unit(np.cross(h, X + 0.2 * Y)); b_ = np.cross(h, a_)
        for ring in range(3 if new else 1):
            k = int(math.tau * R / 38)
            for q in range(k):
                t = q / k * math.tau; o = a_ * math.cos(t) + b_ * math.sin(t); w.part = "rim"
                w.plate(hold(h * (1068 - 4 * R / 100 + 30 * ring) + o * R * (1 - 0.10 * ring), 470, 1146), W.unit(-h * 0.6 - o), W.unit(np.cross(h, o)), (30, 28, 36), (LIGHT, W.BLUE, LIGHT)[ring] if new else LIGHT)
    for q in range(40):                                                    # crumbs
        t = ((q * 0.7549) % 1); a = q * W.GOLDEN; p = W.unit(HOLES[0][0]) * (1010 - 430 * t) + (X * math.cos(a) + Z * math.sin(a)) * (60 + 130 * ((q * 0.5698) % 1)); w.part = "crumb"
        if np.linalg.norm(p) > 480:
            w.plate(p, W.unit(at(math.sin(q), 1, math.cos(q))), W.unit(np.cross(at(math.sin(q), 1, math.cos(q)), X)), (24, 22, 28), WHALE if q % 3 else W.BLUE)


def deep(w):
    """Small lights below, each somebody's belly, each hoping to be looked at."""
    for q in range(26):
        a = q * W.GOLDEN; h = -0.35 - 0.6 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); c = d * (960 + 110 * ((q * 0.5698) % 1)); g = W.unit(np.cross(d, at(0.2, 1, 0.1))) * (1 if q % 2 else -1); s = np.cross(d, g)
        for j in range(7):
            wd = 40 * math.sin(math.pi * (j + 0.8) / 7.6); w.part = "lantern"
            for m in (-1, 1):
                w.plate(hold(c + g * (30 * j - 90) + s * m * wd * 0.55, 640, 1128), W.unit(-d + s * m * 0.5), g, (wd + 6, 22, 28), W.BLUE if j == 0 else LIGHT if j % 2 else SHARK)
        for m in (-1, 1):
            w.part = "lantern tail"
            w.rod([hold(c + g * (118 + 24 * i) + s * m * 14 * i, 640, 1128) for i in range(3)], 20, 14, 24, LIGHT)


def build(w):
    shark(w)
    whale(w)
    deep(w)
    B.first(w, "eye", "tooth", "lip", "body", "fin", "rim", "crumb", "scar", "whale", "lantern", "lantern tail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bite": {"pos": at(60, 760, 1040).tolist(), "target": at(250, 360, 160).tolist(), "fov": 92},
    "hole": {"pos": at(160, 200, 900).tolist(), "target": at(-460, 900, 260).tolist(), "fov": 100},
    "under": {"pos": at(420, -760, 860).tolist(), "target": at(200, -200, 100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Chauliodus", "Mass"), ("Squid", "Charge"), ("Lantern", "Time"), ("Krill", "Space"))]
HIVES = []
