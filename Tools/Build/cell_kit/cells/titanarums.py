"""Titan arums: a flower as big as a house that opens for one night in ten years, and what the plant does with the other nine.

Three plants of the one kind stand here at three times of life. In most years it is a single leaf that has made itself into
a tree. Once, it is a pleated vase with a tower standing in it, warm and stinking. After that it is a club of berries.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "titanarums"
SEED = 769
NAME = "Titan Arums"
DESCRIPTION = "The largest flower there is, open for one night, a pleated vase with a hollow tower in the middle. Dive between the vase and the tower, and go out by the hole at the bottom. The trees around it are each a single leaf."
ORIGIN = {
    "maker": "a living root that saves for ten years and spends it all in one night",
    "today": "a plant looks the same from the day it is grown",
    "needs": "a plant with three lives: leaf, flower and fruit, which the cell can tell the time by",
}


def vase(w, c, d, S, dom, tower, k, spent=0.0):
    """The bloom: `S` its size, `spent` how far the vase has folded shut round the tower."""
    x, y = W.tangent_pair(d)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    prof = lambda v: 0.30 + 0.36 * math.sin(math.pi * min(1, v / 0.72)) ** 1.2 * (1 - 0.55 * v) + (1.06 - 0.80 * spent) * max(0, v - 0.30) ** 1.5 * 1.25
    us, vs = np.linspace(0, math.tau, 45), np.linspace(0, 1, 11)

    def f(a, v):
        r = S * prof(v) * (1 + 0.075 * math.cos(22 * a) * min(1, 3 * v))
        h = S * (1.42 * v - 0.34 * (1 - spent) * max(0, v - 0.72) ** 1.3 * 2.6 + 0.09 * math.sin(7 * a + k) * max(0, v - 0.6) * 2)
        return c + o_(a + k) * r + d * h
    w.part = "vase"
    T.sheet(w, f, us, vs, dom, skip=lambda i, j: (i % 22 in (2, 3, 4, 5) and j in (1, 2)) or (i % 22 in (3, 4) and j in (0, 3)), thick=6, fill=0.95)
    w.part = "tower"
    H = S * 2.35
    T.stem(w, [c + d * (S * 0.10 + H * t) + x * 16 * math.sin(2.6 * t + k) for t in np.linspace(0, 1, 18)], lambda t: S * 0.21 * (1 - t) ** 0.42 * (0.80 + 0.5 * math.sin(math.pi * min(1, t * 1.8)) * 0.5) + 4, 9, 34, tower, thick=7, stagger=0.5)
    w.part = "floret"
    for z in range(3):                                          # the real flowers, a band of them, down in the warm
        for i in range(14):
            o = o_((i + z / 2) * math.tau / 14)
            w.plate(c + d * S * (0.16 + 0.085 * z) + o * S * 0.27, W.unit(o + d * 0.2), d, (S * 0.075, 14, S * 0.06), T.after(tower))


def leaftree(w, foot, d, H, dom, spots, k):
    """The one leaf: a mottled stalk, three arms, each forked, with leaflets growing longer toward the ends."""
    x, y = W.tangent_pair(d)
    bow = T.round_about(d, k * 1.7)
    axis = lambda t: foot + d * H * t + bow * 30 * math.sin(2 * t)
    w.part = "stalk"
    T.stem(w, [axis(t) for t in np.linspace(0, 1, 14)], lambda t: 27 - 11 * t, 7, 36, lambda r, i: spots if (r * 5 + i * 3 + k) % 11 == 0 else dom, thick=7, stagger=0.5)
    top = axis(1.0)

    def arm(p, g, up, L, wide, deep, z):
        e = lambda t: p + g * L * t + up * L * (0.24 * t - 0.40 * t * t)
        w.part = "arm"
        w.rod([e(t) for t in np.linspace(0.03, 1, 7)], wide, wide * 0.8, 30, dom, normal=up, taper=lambda t: 1.1 - 0.4 * t)
        s = np.cross(up, g)
        w.part = "leaflet"
        for j in range(4 if deep else 5):
            t = 0.30 + 0.70 * j / (3 if deep else 4)
            for q in (-1, 1):
                a = 1.15 - 0.55 * t
                h = W.unit(g * math.cos(a) + s * q * math.sin(a) - up * (0.10 + 0.22 * t))
                n = W.unit(up - h * (up @ h))
                l = 58 + 62 * t
                m = np.cross(n, h)
                T.sheet(w, lambda u, v: e(t) + h * (8 + l * v) + m * (u - 0.5) * 44 * math.sin(math.pi * (0.16 + 0.80 * v)) ** 0.8 + n * (9 * abs(2 * u - 1) - 16 * v * v), (0, 0.5, 1), (0, 0.5, 1), dom, thick=4)
        if deep:
            for q in (-1, 1):
                arm(e(0.62), W.unit(g * 0.75 + s * q * 0.8), up, L * 0.62, wide * 0.7, deep - 1, z + q)
    for i in range(3):
        g = T.round_about(d, i * math.tau / 3 + k)
        arm(top, W.unit(g + d * 0.12), d, 175, 15, 1, i)


def club(w, foot, d, S, dom, fruit, k):
    """The third life: the vase gone, and a club of berries on the stalk that is left."""
    x, y = W.tangent_pair(d)
    w.part = "stalk"
    T.stem(w, [foot + d * z for z in np.linspace(0, S * 1.0, 6)], lambda t: S * 0.17, 7, 36, dom, thick=7, stagger=0.5)
    T.stem(w, [foot + d * (S * 1.0 + z) for z in np.linspace(0, S * 1.6, 8)], lambda t: S * 0.15, 6, 40, dom, thick=6, stagger=0.5)
    w.part = "berry"
    for i in range(54):
        t = (i + 0.5) / 54
        a = i * W.GOLDEN
        o = x * math.cos(a) + y * math.sin(a)
        R = S * (0.34 + 0.15 * math.sin(math.pi * t))
        c = foot + d * S * (1.05 + 1.5 * t) + o * R
        n = W.unit(o + d * 0.25)
        u, v = W.tangent_pair(n)
        r = S * 0.115
        w.plate(c + n * r * 0.9, n, u, (r * 1.15, 6, r * 1.15), fruit)
        for z in range(4):
            g = u * math.cos(z * math.pi / 2) + v * math.sin(z * math.pi / 2)
            w.plate(c + g * r * 0.85, g, n, (r * 1.2, 5, r * 1.3), fruit)


def build(w):
    feet = T.spread(17, 769, jitter=0.3)
    for i, d in enumerate(feet):
        foot = d * (T.FLOOR + 6)
        dom = W.TEAMS[i % 3]
        kind = "vase" if i % 5 in (0, 2) else "club" if i % 5 == 4 else "leaf"
        if kind == "vase":
            S = (212, 176, 232, 190)[(i // 2) % 4]
            vase(w, foot + d * 6, d, S, dom, T.after(dom, 1 + i % 2), i * 0.9, spent=0.85 if i == 7 else 0.0)
        elif kind == "club":
            club(w, foot, d, 190, dom, T.after(dom, 1), i)
        else:
            leaftree(w, foot, d, 390 + 90 * math.sin(i * 2.3), dom, T.after(dom, 2), i)
        w.part = "corm"                                         # the root shows its shoulders
        for z in range(9):
            o = T.round_about(d, z * math.tau / 9 + i)
            w.plate(T.ground(d, o, 88 if kind == "vase" else 56, 24), W.unit(d + o * 0.8), np.cross(d, o), (30, 10, 44 if kind == "vase" else 28), dom)
        for z in range(2):
            b = T.ground(d, T.round_about(d, z * math.pi + i), 168, 2)
            w.sow(b, b, W.BED)
        if kind == "leaf":
            o = T.round_about(d, i * 1.7)
            w.sow(foot + d * 200 + o * 34, o, W.LEDGE)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, vase=W.TEAMS[1], leaflet=W.TEAMS[0], stalk=W.TEAMS[0], arm=W.TEAMS[0], tower=W.TEAMS[2], berry=W.TEAMS[2], floret=W.TEAMS[2], corm=W.TEAMS[2])


D0 = T.spread(17, 769, jitter=0.3)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bloom": {"pos": (D0 * 930 + X0 * 520).tolist(), "target": (D0 * 650).tolist(), "fov": 80},
    "down": {"pos": (D0 * 1010 + X0 * 170 + Y0 * 60).tolist(), "target": (D0 * 520).tolist(), "fov": 92},
    "under": {"pos": (D0 * 500 - Y0 * 420).tolist(), "target": (D0 * 780 + Y0 * 60).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Bigmantis", "membrane": "Bighat", "cytoplasm": ("Hoverby", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Rafflesia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "JugVine", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Monstera", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "GhostBells", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Mass"), ("Ladybird", "Space"), ("Toucan", "Charge"), ("Gecko", "Time"), ("Flittermouse", "Time"), ("Silkmoth", "Mass"), ("LeafInsect", "Charge"))]
HIVES = []
