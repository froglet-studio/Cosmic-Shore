"""A great argus showing her everything he has, with the core at the bottom of it.

His own head is behind all that. He has to look round the side to see how it is going.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "argus"
SEED = 1080
NAME = "Well, What Do You Think"
DESCRIPTION = "He is a brown pheasant until he opens his wings, and then he is a funnel, as wide as he is long, lined with rows of golden balls that look solid and are painted on. She is standing in front of it. She has seen three of these today. His head is at the back, and he is looking round the edge to find out what she thinks. Fly down the funnel to the core."
PARTS = {"nucleus": "Donotlook", "membrane": "Templesteps", "cytoplasm": ("Feather", "clumps"), "sky": "Andhowdidthatmakeyoufeel"}
ORIGIN = {
    "maker": "a living argus and the patch of forest floor that he sweeps every morning",
    "today": "what is shown on a surface is flat",
    "needs": "a creature that can make a flat thing look round, so that others steer for something that is not there",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VANE, BIRD, EYE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


N = 27


def funnel(t, a, up=0.0):
    """t runs from the root of a feather (0) to its tip (1); a is in degrees round the core, 90 is up."""
    r = 455 + 590 * t
    z = -470 + 90 * t + 560 * t * t
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    out = X * c + Y * s
    dr, dz = 590.0, 90 + 1120 * t
    n = W.unit(Z * dr - out * dz)                                          # towards the inside of the funnel
    g = W.unit(out * dr + Z * dz)
    return out * r + Z * z + n * up, n, g


def feather(w, i):
    a = -62 + 304 * i / (N - 1)
    long = 0.90 + 0.10 * math.sin(math.radians(a)) + 0.03 * (-1) ** i
    steps = 17
    for j in range(steps):
        t = (j + 0.5) / steps * long
        p, n, g = funnel(t, a, 8 * (i % 2))
        if not 480 < np.linalg.norm(p) < 1128:
            continue
        s = np.cross(n, g)
        half = math.radians(304 / (N - 1)) * (455 + 590 * t) * 0.47 * (1 if j < steps - 2 else 0.72 if j == steps - 2 else 0.4)
        w.part = "quill"
        w.plate(p + n * 14, n, g, (13, 20, 40), W.BLUE)
        for m in (-1, 1):
            w.part = "vane"
            w.plate(p + s * m * (half * 0.55 + 3), n, W.unit(g + s * m * 0.10), (half * 0.82, 10, 38), VANE if (j + (m > 0)) % 5 else W.BLUE)
    for j in range(8):                                                     # the golden balls, getting bigger
        t = (0.10 + 0.112 * j) * long
        r = 15 + 3.4 * j
        p, n, g = funnel(t, a, 34)
        s = np.cross(n, g)
        c = p + s * (12 + 2.2 * j)
        if np.linalg.norm(c) > 1110:
            continue
        w.part = "eye"
        k = 8
        for q in range(k):
            f = q / k * math.tau
            d = g * math.cos(f) + s * math.sin(f)
            w.plate(c + d * r, W.unit(n + d * 0.5), np.cross(n, d), (r * 0.72, 18, r * 0.70), EYE)
        w.plate(c + n * 9, n, g, (r * 0.9, 20, r * 0.9), W.BLUE if j % 3 == 2 else EYE)


def plume(w):
    """Two tail feathers longer than he is, standing up behind."""
    for m in (-1, 1):
        P = B.bezier([at(m * 90, 560, -560), at(m * 130, 900, -480), at(m * 210, 1030, -60), at(m * 330, 900, 420), at(m * 360, 760, 640)], 60)
        R = W.resample(np.array([hold(p, 620, 1126) for p in P]), 44)
        for i in range(1, len(R) - 1):
            g = W.unit(R[i + 1] - R[i - 1])
            o = W.unit(-R[i] + g * (R[i] @ g))
            s = np.cross(g, o)
            half = 46 * (1 - 0.5 * i / len(R))
            for u in (-1, 1):
                w.part = "plume"
                w.plate(R[i] + s * u * half * 0.55, o, g, (half * 0.95, 20, 40), W.BLUE if i % 4 == 0 else BIRD)


def himself(w):
    """What can be seen of him: a head, round the edge, and two feet."""
    c = at(-905, -330, 330)
    F = W.unit(at(0.72, 0.10, 0.62))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)
    tube(w, [at(-560, -560, -430), at(-820, -600, -160), at(-930, -480, 120), c - F * 60 - U * 40], [(0, 110), (0.6, 70), (1, 60)], [(0, 100), (0.6, 66), (1, 56)], 13, 42, lambda s, f, i, q: ("neck", W.BLUE if (i + q) % 7 == 0 else BIRD), lo=560, hi=1080, thick=16)
    w.part = "head"
    ball(w, c, (S_, U, F), (76, 80, 96), 64, (34, 18, 34), BIRD)
    for m in (-1, 1):
        w.part = "his eye"
        n_ = W.unit(S_ * m + F * 0.35 + U * 0.15)
        w.ring(c + S_ * m * 82 + F * 34 + U * 20, n_, 25, 14, 22, 20, EYE, face="axis")
        w.plate(c + S_ * m * 86 + F * 34 + U * 20, n_, U, (16, 22, 16), W.BLUE)
    w.part = "beak"
    w.rod([hold(c + F * L - U * (0.0022 * (L - 90) ** 2), 480, 1135) for L in (112, 146, 178)], 40, 34, 33, EYE, normal=U, taper=lambda t: 1.2 - 0.8 * t)
    for j in range(4):                                                     # a small crest, that he can put up
        w.part = "crest"
        w.plate(hold(c + U * (104 + 8 * j) - F * (10 + 34 * j), 480, 1135), F, W.unit(U - F * 0.7), (18, 26, 58), EYE)
    for m in (-1, 1):
        P = [at(m * 190, -520, -330), at(m * 220, -720, -210), at(m * 200, -880, -60)]
        w.part = "leg"
        w.rod(W.resample(np.array(B.bezier(P, 20)), 42), 48, 48, 39, EYE, normal=X)
        for j in range(4):
            f = (-0.7, 0, 0.7, math.pi)[j]
            d = W.unit(Z * math.cos(f) + X * math.sin(f) - Y * 0.10)
            w.part = "toe"
            w.rod([hold(P[-1] + d * L - Y * 14, 500, 1130) for L in (44, 82, 120)], 30, 24, 35, EYE, normal=Y, taper=lambda t: 1.1 - 0.4 * t)


def herself(w):
    """In front, side on, not saying anything."""
    c = at(520, -640, 560)
    F = W.unit(at(-0.92, 0.0, 0.25))
    U = W.unit(at(0.0, 1, -0.28) - F * (at(0.0, 1, -0.28) @ F))
    S_ = np.cross(U, F)
    w.part = "hen"
    ball(w, c, (S_, U, F), (88, 92, 156), 108, (36, 16, 38), lambda q, d: W.BLUE if q % 6 == 0 else BIRD)
    tube(w, [c + F * 110 + U * 50, c + F * 190 + U * 130, c + F * 200 + U * 230], [(0, 52), (1, 38)], [(0, 52), (1, 38)], 6, 34, lambda s, f, i, q: ("hen", BIRD), lo=500, hi=1120, thick=14)
    h = c + F * 214 + U * 270
    w.part = "hen's head"
    ball(w, h, (S_, U, F), (44, 46, 54), 28, (27, 18, 27), BIRD)
    w.plate(h + F * 78 - U * 6, U, F, (18, 20, 40), EYE)
    for m in (-1, 1):
        w.plate(h + S_ * m * 50 + F * 16 + U * 10, S_ * m, U, (20, 16, 20), W.BLUE)
        w.part = "hen's leg"
        w.rod([hold(c + S_ * m * 40 - U * L + F * 14, 500, 1135) for L in (112, 150, 188)], 24, 24, 35, EYE, normal=F)
    w.part = "hen's tail"
    for j in range(4):
        for m in (-1, 0, 1):
            w.plate(hold(c - F * (176 + 36 * j) + S_ * m * (20 + 9 * j) + U * (10 + 10 * j), 500, 1135), U, W.unit(-F + S_ * m * 0.25), (26, 13, 34), BIRD)


def build(w):
    for i in range(N):
        feather(w, i)
    plume(w)
    himself(w)
    herself(w)
    B.first(w, "his eye", "beak", "crest", "head", "hen's head", "hen's leg", "hen's tail", "hen", "eye", "toe", "leg", "neck", "plume", "quill", "vane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "her": {"pos": at(900, -420, 960).tolist(), "target": at(200, -300, 200).tolist(), "fov": 110},
    "him": {"pos": at(-560, -260, 1010).tolist(), "target": at(-820, -340, 200).tolist(), "fov": 104},
    "eyes": {"pos": at(300, 560, 640).tolist(), "target": at(380, 700, -200).tolist(), "fov": 104},
}
FLORA = [
    {"species": "FanPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Peafowl", "Space"), ("Ant", "Mass"), ("Butterfly", "Time"), ("Hornet", "Charge"))]
HIVES = []
