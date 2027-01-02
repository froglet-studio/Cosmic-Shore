"""A family of clownfish at home in an anemone, with the core for its mouth.

It stings everybody else. The biggest of them is in charge, and is somebody's mother and used to be somebody's father.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "clownfish"
SEED = 967
NAME = "It Stings Everybody Else"
DESCRIPTION = "An anemone looks like a flower and stings like a nettle, and these four live in it. They were very careful to begin with, a touch at a time, until it stopped noticing them. The core is where dinner goes in. Fly down among the arms as they do, round the core, out past the biggest one, who runs the place, and under the skirt."
PARTS = {"nucleus": "Onlyalittlescratch", "membrane": "Eitherendofit", "cytoplasm": ("Eelgrass", "even"), "sky": "Madamorderedthefish"}
ORIGIN = {
    "maker": "a living anemone and four clownfish",
    "today": "a plant or a creature treats everything that touches it the same way",
    "needs": "a truce: one creature that can live among the danger prisms of another, because it has let itself be known there a little at a time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ARMS, TIPS, FISH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def arms(w):
    """Blunt, a bit swollen at the end, and all leaning the way the water goes."""
    for q, d in enumerate(W.fibonacci(230)):
        if d @ Y < -0.30 or (d @ Z > 0.42 and abs(d @ X) < 0.72 and d @ Y < 0.70):
            continue
        a, b = W.tangent_pair(d)
        L = 330 + 60 * math.sin(q * 2.4)
        sway = W.unit(X * 0.8 + Y * 0.35 + a * 0.5 * math.sin(q * 1.7) + b * 0.5 * math.cos(q * 1.1))
        P = [d * 486, d * (486 + L * 0.4), d * (486 + L * 0.8) + sway * L * 0.22, d * (486 + L) + sway * L * 0.58]
        R = W.resample(np.array(B.bezier(P, 20)), 45)
        n = len(R)
        for i in range(n - 1):
            g = W.unit(R[i + 1] - R[i])
            o = W.unit(b - g * (b @ g))
            tip = i >= n - 3
            r = 26 if not tip else 34
            w.part = "tip" if tip else "arm"
            w.plate((R[i] + R[i + 1]) / 2, o, g, (r * 1.7, r * 0.55, 39), TIPS if tip else W.BLUE if (i + q) % 6 == 0 else ARMS)


def skirt(w):
    """The body of it, folded like a curtain, down to the rock."""
    n = 40
    for i in range(n):
        f = math.tau * i / n
        for j in range(11):
            t = (j + 0.5) / 11
            r = 500 - 190 * math.sin(math.pi * min(1, t * 1.15) * 0.62) + 170 * max(0, t - 0.72) * 3 + 26 * math.cos(10 * f)
            y = -330 - 660 * t
            p = at(r * math.sin(f), y, r * math.cos(f))
            if not 500 < np.linalg.norm(p) < 1120 or (i % 8 in (0, 1) and 2 < j < 8):
                continue                                                   # gaps to go in by
            w.part = "skirt"
            w.plate(p, W.unit(at(math.sin(f), 0.2, math.cos(f)) + at(math.cos(f), 0, -math.sin(f)) * 0.5 * math.sin(10 * f)), Y, (math.tau * r / n * 0.80, 14, 52), TIPS if j % 5 != 4 else W.BLUE)


def fish(w, c, g, k, up=None):
    """Three pale bands, dark edges, and fins like paddles."""
    g = W.unit(g)
    o = W.unit((Y if up is None else up) - g * ((Y if up is None else up) @ g))
    s_ = np.cross(o, g)
    P = [c - g * 270 * k, c - g * 90 * k, c + g * 90 * k, c + g * 240 * k]
    rows = max(9, int(17 * k ** 0.6))

    def dom(s, f, i, q):
        band = min(abs(s - 0.20), abs(s - 0.52), abs(s - 0.80))
        return ("fish", W.BLUE if band < 0.045 else ARMS if band < 0.085 else FISH)
    b = tube(w, P, [(0, 26 * k), (0.25, 62 * k), (0.55, 92 * k), (0.82, 78 * k), (1, 34 * k)], [(0, 50 * k), (0.25, 104 * k), (0.55, 164 * k), (0.82, 122 * k), (1, 44 * k)], rows, 40 * k ** 0.7, dom, back=o, lo=520, hi=1125, thick=46)
    for m in (-1, 1):
        w.part = "eye"
        e = b.at(0.88, m * 1.15, 12 * k)
        w.ring(e, b.out(0.88, m * 1.15), 32 * k, 24 * k, 16, 9, TIPS, face="axis")
        w.plate(e + b.out(0.88, m * 1.15) * 8, b.out(0.88, m * 1.15), g, (24 * k, 20, 24 * k), W.BLUE)
        r = b.at(0.64, m * 1.75, 4)
        for i in range(5):
            d = W.unit(-g * (0.9 - 0.10 * i) + s_ * m * 0.75 - o * (0.7 - 0.35 * i))
            w.part = "fin"
            w.rod([r + d * L * k for L in (18, 54, 90, 122)], 32 * k, 11, 33 * k, ARMS if i in (0, 4) else FISH, normal=s_, taper=lambda t: 0.7 + 0.6 * t)
    for s0, s1, sg, h in ((0.30, 0.74, 1, 92), (0.22, 0.42, -1, 80)):      # top and bottom
        n = max(4, int((s1 - s0) * 540 * k / 34))
        for i in range(n):
            s = s0 + (s1 - s0) * (i + 0.5) / n
            q = b.at(s, 0.0 if sg > 0 else math.pi, 6)
            d = W.unit(o * sg - g * 0.45)
            hh = h * k * (0.8 + 0.4 * math.sin(math.pi * 2 * i / n) ** 2)
            w.part = "fin"
            w.plate(q + d * hh / 2, s_, d, (29, 24, hh * 0.9), FISH if i % 4 else ARMS)
    for i in range(7):
        a = (i - 3) * 0.27
        d = W.unit(-g * math.cos(a) + o * math.sin(a))
        w.part = "tail"
        w.rod([c - g * 262 * k + d * L * k for L in (20, 58, 96, 130)], 28 * k, 11, 35 * k, ARMS if i in (0, 6) else FISH, normal=s_, taper=lambda t: 0.6 + 0.7 * t)


def build(w):
    fish(w, at(560, 330, 600), at(-0.96, -0.16, 0.22), 1.08)
    fish(w, at(-620, 420, 560), at(0.95, -0.10, 0.26), 0.80)
    fish(w, at(-420, -420, 700), at(0.90, 0.30, 0.10), 0.58)
    fish(w, at(360, -300, 760), at(-0.92, 0.25, 0.10), 0.46)
    arms(w)
    skirt(w)
    B.first(w, "eye", "fish", "fin", "tail", "tip", "arm", "skirt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 160, 1160).tolist(), "target": at(0, 10, 0).tolist(), "fov": 118},
    "mother": {"pos": at(330, 440, 1060).tolist(), "target": at(470, 360, 560).tolist(), "fov": 86},
    "above": {"pos": at(-420, 1030, 380).tolist(), "target": at(0, 120, 0).tolist(), "fov": 108},
    "under": {"pos": at(620, -760, 640).tolist(), "target": at(0, -300, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Mass"), ("Seahorse", "Space"), ("Copepod", "Time"), ("Crab", "Charge"))]
HIVES = []
