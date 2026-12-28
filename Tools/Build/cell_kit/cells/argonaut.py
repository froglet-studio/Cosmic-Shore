"""An argonaut in the paper shell she makes for her eggs, with the core for the lamp inside it.

It is not part of her. She builds it, holds on to it with two broad arms, and can leave.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "argonaut"
SEED = 877
NAME = "She Made It Herself"
DESCRIPTION = "An argonaut is an octopus who lives in a boat. The shell is as thin as paper, she made it herself out of two of her own arms, and it is really for the eggs. Fly in under her chin past the strings of eggs, round the core inside the shell with the ribs going by like a paper lamp, and out between two of them."
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Lighthouse", "cytoplasm": ("Hatchery", "beads"), "sky": "Tallships"}
ORIGIN = {
    "maker": "a living argonaut and the shell she made",
    "today": "a creature carries only the prisms that are its own body",
    "needs": "a maker: a creature that builds a shell of prisms round something it wants to keep, holds on to it, and can let go and swim off without it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAPER, HER, EGG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


MOUTH = 0.42                                                               # the angle the shell opens at


def keel(t):
    """The outline, t from 0 at the first turn to 1 at the lip."""
    a = MOUTH + 0.62 + t * 4.55
    return a, 560 + 480 * max(t, 0.0) ** 1.25


def wall(t, v, m, out=0.0):
    """v from 0 on the keel to 1 at the middle of one side."""
    a, R = keel(t)
    e = v * math.pi / 2
    depth = 505 + 95 * t * math.sin(2 * e)
    r = R * math.cos(e) ** 0.8
    p = at(r * math.cos(a), r * math.sin(a), m * depth * math.sin(e))
    return hold(p + W.unit(p) * out, 492, 1130)


def shell(w):
    n = 34
    for i in range(n + 1):
        t = i / n
        for m in (-1, 1):
            P = np.array([wall(t + 0.012 * math.sin(7 * v), v, m) for v in np.linspace(0.04, 0.80, 40)])
            R = W.resample(P, 46)
            for j in range(1, len(R) - 1):
                g = W.unit(R[j + 1] - R[j - 1])
                o = W.unit(R[j] * np.array([1, 1, 1.0]))
                w.part = "lip" if i == n else "rib"
                v = j / len(R)
                wd = (30 if i % 2 else 46) * (1.0 - 0.45 * v) * (1.5 if i == n else 1)
                if i % 2 and v > 0.66:
                    continue
                w.plate(R[j], W.unit(o - g * (o @ g)), g, (wd, 14, 41), PAPER if i % 4 else W.BLUE)
        a, r = keel(t)                                                     # two rows of points along the keel
        for m in (-1, 1):
            d = at(math.cos(a), math.sin(a), 0)
            w.part = "point"
            c = hold(d * (r + 26) + Z * m * 52, 520, 1125)
            w.plate(c, Z, W.unit(d + Z * m * 0.4), (34, 30, 66), PAPER)


def her(w):
    a0 = MOUTH
    g = W.unit(at(math.cos(a0), math.sin(a0), 0.10))
    up = W.unit(at(-math.sin(a0), math.cos(a0), 0))
    s_ = np.cross(up, g)
    c = g * 720 + up * 40
    w.part = "head"
    ball(w, c, (s_, up, g), (190, 180, 170), 190, (50, 14, 50), lambda q, d: W.BLUE if q % 9 == 0 else HER)
    for m in (-1, 1):
        e = c + s_ * m * 176 + g * 40 + up * 30
        o = W.unit(s_ * m + g * 0.25)
        a, b = W.tangent_pair(o)
        w.part = "eye"
        for r, n, z, dom in ((96, 16, 20, EGG), (60, 10, 34, PAPER), (24, 5, 46, HER)):
            for i in range(n):
                f = math.tau * i / n
                d = a * math.cos(f) + b * math.sin(f)
                w.plate(e + o * z + d * r, o, d, (math.tau * r / n * 0.86, 30, 32), dom)
    for i in range(6):                                                     # six arms, curled
        m = -1 if i % 2 else 1
        k = i // 2
        r = c + g * 110 + s_ * m * (40 + 45 * k) + up * (70 - 90 * k)
        aim = [up * 0.95 + g * 0.35, g * 0.75 - up * 0.15, -up * 1.0 + g * 0.30][k]
        aim = W.unit(aim + s_ * m * 0.55)
        L = (470, 330, 560)[k]
        curl = np.cross(aim, s_ * m)
        P = [r, r + g * 90 + aim * 60, r + aim * L * 0.45 + g * 70, r + aim * L * 0.8 + curl * 60, r + aim * L + curl * 170, r + aim * (L - 100) + curl * 240, r + aim * (L - 170) + curl * 160]
        tube(w, [hold(p, 500, 1080) for p in P], [(0, 50), (0.5, 30), (1, 10)], [(0, 50), (0.5, 30), (1, 10)], 30, 28,
             lambda s, f, i, q: ("sucker", EGG) if abs(f) > 2.2 and i % 2 else ("arm", HER), lo=490, hi=1105, thick=11)
    # the two broad arms laid back over the shell
    for m in (-1, 1):
        for i in range(15):
            t = 0.985 - i * 0.034
            for j in range(6):
                v = 0.10 + 0.085 * j
                if j > 5 - 0.28 * i + 2.6 or (i > 11 and j > 2):
                    continue
                p = wall(t, v, m, 44)
                a = wall(t + 0.01, v, m, 44) - wall(t - 0.01, v, m, 44)
                b = wall(t, v + 0.01, m, 44) - wall(t, v - 0.01, m, 44)
                w.part = "sail"
                w.plate(p, W.unit(np.cross(a, b)), W.unit(a), (np.linalg.norm(b) / 0.02 * 0.085 * 0.80, 9, np.linalg.norm(a) / 0.02 * 0.034 * 0.80), W.BLUE if (i + j) % 7 == 0 else HER)


def eggs(w):
    a0 = MOUTH - 0.42
    for k in range(11):
        z = -300 + 60 * k
        a = a0 - 0.10 * math.sin(k * 1.9)
        d = at(math.cos(a), math.sin(a), 0)
        side = at(math.sin(a), -math.cos(a), 0)
        for j in range(9):
            p = d * (560 + 30 * math.sin(k * 1.3)) + Z * z + side * (j * 56) + d * 26 * math.sin(j * 0.9 + k)
            if 490 < np.linalg.norm(p) < 1100:
                w.part = "egg"
                ball(w, p, (X, Y, Z), (22, 22, 22), 8, (27, 24, 27), EGG if (j + k) % 5 else W.BLUE)


def build(w):
    her(w)
    shell(w)
    eggs(w)
    B.first(w, "eye", "head", "sail", "arm", "sucker", "lip", "point", "rib", "egg")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 60, 1160).tolist(), "target": at(40, 20, 0).tolist(), "fov": 116},
    "face": {"pos": at(860, 250, 780).tolist(), "target": at(420, 180, 60).tolist(), "fov": 104},
    "behind": {"pos": at(-980, 260, 560).tolist(), "target": at(0, 0, 0).tolist(), "fov": 106},
    "eggs": {"pos": at(1020, -330, 330).tolist(), "target": at(260, -60, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glaucus", "Space"), ("Squid", "Mass"), ("Copepod", "Time"), ("Siphon", "Charge"))]
HIVES = []
