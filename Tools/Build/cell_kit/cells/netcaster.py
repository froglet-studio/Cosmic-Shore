"""A net-casting spider hanging head down, with the net open in her front feet and the core over the middle of it.

She takes it down at dawn, eats it, and makes another tomorrow.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "netcaster"
SEED = 1122
NAME = "She Throws It"
DESCRIPTION = "Everybody else puts a web up and waits. She makes one the size of a stamp, takes it off its hooks, and holds it out by the corners, wide open, over a place where somebody is going to walk. She has the biggest eyes of any spider and does it in the pitch dark. The core is somebody. Go round inside the net while it is still open, come out between two of her feet, and do not touch the sides."
PARTS = {"nucleus": "Beekeeper", "membrane": "Moonfisher", "cytoplasm": ("Cobweb", "even"), "sky": "Dandelions"}
ORIGIN = {
    "maker": "a living net-casting spider over a path at night",
    "today": "a creature that spins sits in what it has spun",
    "needs": "a creature that carries its web in its hands and throws it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPIDER, TWIG, SILK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


D = W.unit(at(0.10, -0.66, -0.74))                                        # the way the net bags
E1 = W.unit(X - D * (X @ D))
E2 = np.cross(D, E1) if np.cross(D, E1) @ Y > 0 else -np.cross(D, E1)


def bag(a, c):
    """On the net. c is 0 at the bottom of the bag and 1 at its edge."""
    sq = 1 + 0.10 * c * math.cos(4 * a - math.pi)                          # it has four corners
    th = math.radians(104 * c)
    r = (640 + 50 * c) * sq
    return (D * math.cos(th) + (E1 * math.cos(a) + E2 * math.sin(a)) * math.sin(th)) * r


CORNERS = [bag(math.pi / 4 + k * math.pi / 2, 1.0) for k in range(4)]


def net(w):
    for j in range(1, 11):                                                 # crinkled across
        c = j / 10
        n = max(10, int(math.tau * 660 * math.sin(math.radians(104 * c)) / 40))
        for q in range(n):
            a = (q + 0.5) / n * math.tau
            p = bag(a, c) * (1 + 0.012 * (-1) ** q)
            g = W.unit(bag(a + 0.01, c) - bag(a - 0.01, c))
            w.part = "rim" if j == 10 else "net"
            k = 1.7 if j == 10 else 1.0
            w.plate(hold(p, 480, 1130), W.unit(p), W.unit(g + np.cross(W.unit(p), g) * 0.4 * (-1) ** q), (19 * k, 15 * k, 42), W.BLUE if q % 11 == 5 and j < 10 else SILK)
    for q in range(28):
        a = q / 28 * math.tau
        P = np.array([bag(a, c) for c in np.linspace(0.30 if q % 2 else 0.12, 0.97, 40)])
        w.part = "net"
        w.rod(W.resample(P * 0.975, 40), 15, 13, 38, SILK if q % 7 else W.BLUE, normal=D)


H = at(0, 690, 190)                                                       # her face


def spider(w):
    F = W.unit(at(0, -0.50, 0.86)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "head"
    ball(w, H, (S_, U, F), (158, 130, 104), 130, (40, 24, 40), lambda q, d: W.BLUE if q % 10 == 0 else SPIDER)
    for m_ in (-1, 1):
        e = H + S_ * m_ * 86 + U * 8 + F * 84
        w.part = "eye"
        ball(w, e, (S_, U, F), (78, 78, 66), 70, (26, 18, 26), lambda q, d: W.BLUE if d[2] > 0.72 else SILK)
        w.part = "jaw"
        w.rod([hold(H + S_ * m_ * 34 - U * (70 + 32 * s) + F * (70 - 8 * s), 480, 1130) for s in range(3)], 36, 30, 30, SPIDER, normal=F)
    b = B.Body(B.path([hold(p, 520, 1130) for p in (at(0, 740, 120), at(10, 830, 40), at(-10, 940, -40), at(0, 1040, -130), at(0, 1090, -230))]), [(0, 90), (0.2, 62), (0.45, 92), (0.8, 70), (1, 24)], [(0, 80), (0.2, 60), (0.5, 84), (1, 22)], back=Z)
    skin(w, b, 14, 38, 20, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 2 else SPIDER))
    for k, c in enumerate(CORNERS):                                        # four that hold it
        sx = 1 if c @ X > 0 else -1
        lo = c @ Y < 0
        r = H + X * sx * 100 + Y * 30 - Z * (0 if lo else 60)
        knee = X * sx * (900 if lo else 620) + Y * (560 if lo else 900) + Z * (170 if lo else -180)
        P = [r, r + X * sx * 220 + Y * 190, knee, c * 1.24 + Y * 120, c * 1.05]
        R = W.resample(np.array([hold(p, 520, 1105) for p in B.bezier(P, 70)]), 42)
        w.part = "arm"
        w.rod(R, 56, 46, 41, lambda i, *_: W.BLUE if i % 6 == 4 else SPIDER, normal=Z, taper=lambda t: 1.25 - 0.7 * t)
    for m_ in (-1, 1):                                                     # and four that hold on
        for j, (x, y, z) in enumerate(((560, 930, -200), (330, 1040, -290))):
            r = at(m_ * 80, 800, 60 - 50 * j)
            P = [r, r + X * m_ * 200 + Y * 120, at(m_ * x * 0.9, y - 40, z + 130), at(m_ * x, y, z)]
            w.part = "leg"
            w.rod(W.resample(np.array([hold(p, 520, 1105) for p in B.bezier(P, 50)]), 42), 46, 38, 41, lambda i, *_: W.BLUE if i % 6 == 4 else SPIDER, normal=Z, taper=lambda t: 1.2 - 0.6 * t)


def twigs(w):
    for sx in (-1, 1):
        P = [at(sx * 900, -640, -200), at(sx * 1080, -100, -260), at(sx * 940, 520, -330), at(sx * 520, 960, -330), at(sx * 60, 1080, -330)]
        R = W.resample(np.array([hold(p, 1000, 1085) for p in B.bezier(P, 80)]), 46)
        w.part = "twig"
        w.rod(R, 70, 60, 45, lambda i, *_: W.BLUE if i % 9 == 8 else TWIG, normal=Z, taper=lambda t: 1.4 - 0.8 * t)
        for i in range(3, len(R) - 4, 4):
            m_ = 1 if (i // 4) % 2 else -1
            g = W.unit(R[i + 1] - R[i - 1]); o = W.unit(R[i])
            d = W.unit(g * 0.6 + np.cross(g, o) * m_); s = np.cross(d, o)
            for j in range(6):
                u = (j + 0.5) / 6
                half = 84 * math.sin(math.pi * (0.08 + 0.9 * u) ** 0.8)
                for v in (-0.5, 0.5):
                    w.part = "leaf"
                    w.plate(hold(R[i] + d * (50 + 230 * u) + s * v * half - o * 50 * u * u, 480, 1138), W.unit(o + s * v * 0.5), d, (half * 0.44, 26, 34), W.BLUE if j == 2 else TWIG)


def build(w):
    spider(w)
    net(w)
    twigs(w)
    B.first(w, "eye", "jaw", "head", "arm", "body", "leg", "rim", "net", "twig", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(130, 420, 1080).tolist(), "target": at(0, 680, 180).tolist(), "fov": 98},
    "inside": {"pos": at(640, 560, 760).tolist(), "target": at(-60, -160, -60).tolist(), "fov": 112},
    "below": {"pos": at(-500, -900, 480).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossBeard", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "CorkscrewHazel", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Weaver", "Charge"), ("Midge", "Time"), ("Ichneumon", "Space"))]
HIVES = []
