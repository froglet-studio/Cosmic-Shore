"""A potter wasp finishing the lip of a very good jug, with the core inside it.

Each pot takes a morning and three hundred mouthfuls of mud. She will not use it twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "potterwasp"
SEED = 1118
NAME = "She Never Had a Lesson"
DESCRIPTION = "She goes and gets a mouthful of water, and finds some dust, and makes a ball, and brings it back, and puts it on. When it is as round as it ought to be she gives it a neck, and turns the edge out, which is not for anything that anybody can see. It is just how she does it. The core is what the jug is for. Fly in by the hole she has not filled in yet, and come out at the top past the wasp."
PARTS = {"nucleus": "Potterswheel", "membrane": "Dresser", "cytoplasm": ("Foragers", "clumps"), "sky": "Skeps"}
ORIGIN = {
    "maker": "a living potter wasp on a twig in the sun",
    "today": "a creature's nest is a heap",
    "needs": "a creature that throws a pot, stocks it, stops it up and goes on to the next one along the branch",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WASP, TWIG, CLAY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


A = W.unit(at(0.24, 0.93, 0.28))
S1 = W.unit(X - A * (X @ A))
S2 = np.cross(S1, A) if np.cross(S1, A) @ Z > 0 else -np.cross(S1, A)


def round_(a):
    return S1 * math.cos(a) + S2 * math.sin(a)


def jug(w):
    """Coils of pellets, every one of them a mouthful."""
    P = [(560 * math.cos(e), 560 * math.sin(e) * 1.02) for e in np.linspace(-1.36, 1.10, 27)]
    P += [(236, 545), (204, 590), (198, 634), (214, 678), (262, 716), (326, 742)]
    k = 0
    for i, (r, h) in enumerate(P):
        n = max(7, int(math.tau * r / 62))
        r0, h0 = P[max(0, i - 1)]; r1, h1 = P[min(len(P) - 1, i + 1)]
        L = math.hypot(r1 - r0, h1 - h0) / (2 if 0 < i < len(P) - 1 else 1)
        for q in range(n):
            a = (q + 0.5 * (i % 2) + 0.12 * math.sin(i * 1.7)) / n * math.tau
            d = round_(a)
            p = d * r + A * h
            f = W.unit(p)
            x, y, z = f @ X, f @ Y, f @ Z
            if h < 480 and z > 0.42 and (x / 0.62) ** 2 + ((y + 0.06) / (0.50 + 0.05 * math.sin(5 * x))) ** 2 < 1:
                continue
            up = W.unit(d * (r1 - r0) + A * (h1 - h0))
            out = W.unit(np.cross(np.cross(A, d), up)); out = out if out @ (d + A * 0.01) > 0 or i > 27 else -out
            k += 1
            w.part = "lip" if i > 30 else "neck" if i > 26 else "jug"
            w.plate(hold(p + out * 7 * math.sin(k * 2.3), 476, 1130), out, W.unit(np.cross(A, d)), (L * 0.88, 6, math.tau * r / n * 0.90), W.BLUE if (k * 7) % 19 == 0 or i == len(P) - 1 else CLAY)


def small_pots(w):
    for c, s, ax in ((at(780, -470, 330), 0.27, at(0.1, 0.9, 0.42)), (at(960, -190, 60), 0.23, at(0.0, 0.92, 0.38))):
        ax = W.unit(ax); u = W.unit(np.cross(ax, Z)); v = np.cross(ax, u)
        for i in range(9):
            e = -1.2 + 2.3 * i / 8
            r, h = 560 * s * math.cos(e), 560 * s * math.sin(e)
            n = max(5, int(math.tau * r / 46))
            for q in range(n):
                a = (q + 0.5 * (i % 2)) / n * math.tau
                d = u * math.cos(a) + v * math.sin(a)
                w.part = "small pot"
                w.plate(hold(c + d * r + ax * h, 476, 1138), W.unit(d * math.cos(e) + ax * math.sin(e)), W.unit(np.cross(ax, d)), (34, 9, math.tau * r / n * 0.88), W.BLUE if (q + i) % 7 == 0 else CLAY)
        for r, h in ((52, 176), (74, 200)):
            w.part = "small pot"
            w.ring(hold(c + ax * h * s / 0.25, 480, 1110), ax, r, 26, 18, 8, CLAY)


def wasp(w):
    c = at(-500, 560, 380)
    F = W.unit(at(0.72, 0.44, 0.02)); U = W.unit(at(-0.35, 0.50, 0.62) - F * (at(-0.35, 0.50, 0.62) @ F)); S_ = np.cross(U, F)
    band = lambda q, d: W.BLUE if math.sin(d[2] * 11) > 0.55 else WASP
    w.part = "chest"
    ball(w, c, (S_, U, F), (112, 108, 142), 150, (36, 46, 36), lambda q, d: W.BLUE if q % 9 == 0 else WASP)
    h = c + F * 204 + U * 6
    w.part = "head"
    ball(w, h, (S_, U, F), (98, 86, 60), 84, (32, 30, 32), WASP)
    P = [c - F * 130, c - F * 230 + U * 70, c - F * 330 + U * 50, c - F * 380 - U * 30]       # a waist you could lose
    R = W.resample(np.array([hold(p, 500, 1110) for p in B.bezier(P, 30)]), 30)
    w.part = "waist"
    w.rod(R, 34, 32, 28, W.BLUE, normal=U)
    G = W.unit(at(-0.28, -0.90, 0.20)); u2 = W.unit(U - G * (U @ G)); s2 = np.cross(u2, G)
    w.part = "tail"
    ball(w, R[-1] + G * 170, (s2, u2, G), (122, 116, 188), 200, (38, 46, 38), band)
    w.part = "sting"
    w.rod([hold(R[-1] + G * s, 480, 1130) for s in (372, 398, 424)], 16, 16, 24, CLAY, normal=X, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "mud"                                                         # the next mouthful
    ball(w, h + F * 104 - U * 34, (S_, U, F), (54, 50, 50), 36, (28, 20, 28), CLAY)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S_ * m * 82 + U * 14 + F * 16, (S_, U, F), (34, 52, 42), 30, (25, 17, 25), TWIG)
        P = [h + F * 60 + S_ * m * 30 + U * 40, h + F * 150 + S_ * m * 80 + U * 130, h + F * 220 + S_ * m * 110 + U * 60]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 20)]), 32), 17, 16, 29, WASP, normal=U)
        for j, (f, L) in enumerate(((90, 0.9), (10, 1.0), (-80, 1.25))):
            r = c + F * f + S_ * m * 90 - U * 60
            P = [r, r + S_ * m * 150 * L + U * 50, r + S_ * m * 190 * L - U * 90 - F * 30 * j, r + S_ * m * 160 * L - U * 190 + F * (30 - 70 * j)]
            R = W.resample(np.array([hold(p, 485, 1125) for p in B.bezier(P, 30)]), 34)
            w.part = "leg"
            w.rod(R, 44, 40, 32, (lambda i, n: W.BLUE if i % 4 == 3 else WASP), normal=F, taper=lambda t: 1.25 - 0.7 * t)
        for f, L, wd, lean in ((40, 480, 120, 0.55), (-40, 330, 92, 0.15)):  # wings, folded like a fan
            d = W.unit(-F * 0.75 + U * 0.75 + S_ * m * lean); s = W.unit(S_ - d * (S_ @ d)); n = np.cross(d, s)
            r = c + F * f + U * 104 + S_ * m * 40
            rows = int(L / 46)
            for j in range(rows):
                t = (j + 0.5) / rows
                half = wd * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7 / 2
                for q in range(3):
                    v = (q + 0.5) / 3 * 2 - 1
                    w.part = "wing"
                    w.plate(hold(r + d * L * t + s * v * half, 480, 1138), n, d, (2 * half / 3 * 0.86, 12, 41), W.BLUE if q != 1 else TWIG)


def branch(w):
    P = [at(-900, -560, 160), at(-420, -800, 60), at(160, -720, 40), at(660, -700, 260), at(1030, -330, 80)]
    R = W.resample(np.array([hold(p, 690, 1085) for p in B.bezier(P, 80)]), 40)
    b = B.Body(B.path(R), [(0, 92), (0.5, 80), (1, 40)], None)
    skin(w, b, len(R), 40, 28, lambda s, f, i, q: ("branch", W.BLUE if (i * 3 + q * 7) % 13 == 0 else TWIG))
    for k in range(13):
        s = 0.05 + 0.90 * k / 12
        c = b.path(s); o = W.unit(c); g = W.unit(b.path(min(1, s + 0.02)) - b.path(max(0, s - 0.02)))
        m = 1 if k % 2 else -1
        d = W.unit(o * 0.5 + np.cross(g, o) * m + g * 0.4); sd = W.unit(np.cross(d, o)); n = np.cross(sd, d)
        for j in range(7):
            u = (j + 0.5) / 7
            half = 70 * math.sin(math.pi * (0.08 + 0.88 * u))
            for q in range(3):
                v = (q + 0.5) / 3 * 2 - 1
                w.part = "leaf"
                w.plate(hold(c + d * (90 + 250 * u) + sd * v * half - o * 60 * u * u, 480, 1138), W.unit(n + sd * v * 0.25), d, (2 * half / 3 * 0.88, 20, 32), W.BLUE if q == 1 and j % 2 else TWIG)


def build(w):
    wasp(w)
    jug(w)
    small_pots(w)
    branch(w)
    B.first(w, "eye", "mud", "sting", "feeler", "head", "waist", "chest", "tail", "wing", "leg", "lip", "neck", "jug", "small pot", "branch", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "wasp": {"pos": at(-420, 620, 1000).tolist(), "target": at(-400, 420, 300).tolist(), "fov": 98},
    "top": {"pos": at(560, 960, 480).tolist(), "target": at(60, 260, 40).tolist(), "fov": 108},
    "low": {"pos": at(820, -360, 800).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wasp", "Mass"), ("Bee", "Charge"), ("Lacewing", "Time"), ("Dragonfly", "Space"))]
HIVES = []
