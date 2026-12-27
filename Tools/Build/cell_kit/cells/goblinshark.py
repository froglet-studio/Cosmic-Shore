"""A goblin shark in the act, with its jaws thrown out of its face and shut round the core.

The rest of the shark has not got there yet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goblinshark"
SEED = 1107
NAME = "It Can Throw Its Face"
DESCRIPTION = "It is slow, and flabby, and it lives where there is no light, and it has never caught anything by chasing it. What it does is get nearly close enough. Then its jaws go without it, right out of the front of its head, and come back with somebody in them. The core is somebody. Fly in through the teeth on one side and out on the other, before it remembers to put its face back."
PARTS = {"nucleus": "Sharks", "membrane": "Familytree", "cytoplasm": ("Feeding", "layers"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "a living goblin shark a long way down",
    "today": "a creature's mouth is where its face is",
    "needs": "a creature that can send its jaws on ahead of it, and has to wait for them to come back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHARK, JAW, TOOTH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


LINE = polar([(172, 800, 30), (190, 850, 20), (212, 885, 20), (238, 885, 30), (266, 890, 20), (294, 910, 10), (318, 950, 0), (340, 1010, 0)])


def shark(w):
    prof = [(0, 210), (0.14, 226), (0.4, 190), (0.7, 104), (0.9, 46), (1, 22)]

    def look(s, f, i, q):
        if 0.07 < s < 0.20 and i % 2 == 0 and 0.5 < abs(f) < 1.9:
            return "gill", W.BLUE
        return "hide", W.BLUE if i % 5 == 3 else SHARK
    b = body(w, LINE, prof, [(0, 200), (0.14, 214), (0.4, 182), (0.7, 100), (0.9, 44), (1, 20)], 56, 44, look, thick=11)
    for s, L, lean, part in ((0.36, 230, 0.9, "fin"), (0.66, 150, 0.9, "fin")):        # low round fins on its back
        c, z, o, s_ = b.frame(s)
        g = W.unit(b.path(s + 0.02) - b.path(s - 0.02))
        o = W.unit(b.path(s)); o = W.unit(o - g * (o @ g))
        r = 170 if s < 0.5 else 96
        for j in range(5):
            for q in range(4):
                u = (j + 0.5) / 5
                p = c + o * (r + 26 + L * u * 0.62) + g * (60 * (q - 1.5) * (1 - 0.5 * u) + 90 * u)
                w.part = "fin"
                w.plate(hold(p, 480, 1138), np.cross(o, g), o, (50 * (1 - 0.45 * u), 18, L * 0.62 / 5 * 0.9), W.BLUE if j == 4 else SHARK)
    c, z, o, s_ = b.frame(0.24)
    for m in (-1, 1):                                                      # and two in front that it steers with
        for j in range(7):
            for q in range(4):
                u = (j + 0.5) / 7
                g = W.unit(b.path(0.26) - b.path(0.22))
                p = c + Z * m * (190 + 300 * u) + g * (56 * (q - 1.5) * (1 - 0.4 * u) + 170 * u) - Y * 60 * u
                w.part = "fin"
                w.plate(hold(p, 480, 1138), W.unit(Y + X * 0.2), Z, (48 * (1 - 0.35 * u), 18, 39), W.BLUE if j == 6 else SHARK)
    L = np.array([hold(p, 480, 1128) for p in B.bezier([LINE(0.93), at(960, -180, -40), at(1040, 60, 120), at(960, 330, 280)], 40)])   # a tail that is nearly all top half
    R = W.resample(L, 42)
    for i, p in enumerate(R[:-1]):
        g = W.unit(R[i + 1] - p); o = W.unit(-p + g * (p @ g))
        for q in range(4):
            w.part = "tail"
            w.plate(hold(p + o * (44 * q - 20) * (1.15 - 0.7 * i / len(R)), 480, 1138), np.cross(o, g), g, (40 * (1.15 - 0.7 * i / len(R)), 18, 38), W.BLUE if q == 3 else SHARK)


def face(w):
    n0 = at(-640, 250, 60)
    P = [n0, at(-430, 610, 40), at(-60, 800, 20), at(420, 840, 0)]              # the blade on the front of it
    R = W.resample(np.array([hold(p, 640, 1100) for p in B.bezier(P, 60)]), 40)
    n = len(R)
    for i in range(n - 1):
        g = W.unit(R[i + 1] - R[i]); o = W.unit(R[i] - g * (R[i] @ g))
        t = i / (n - 1)
        half = 190 * (1 - t) ** 0.6 + 14
        cols = max(1, int(half / 22))
        for q in range(cols):
            v = (q + 0.5) / cols * 2 - 1
            for r in (1, -1):
                w.part = "snout"
                w.plate(hold(R[i] + Z * v * half + o * r * (12 + 74 * (1 - t) * math.sqrt(1 - v * v)), 480, 1138), W.unit(o * r + Z * v * 0.8), g, (2 * half / cols * 0.88, 12, 36), W.BLUE if (i % 6 == 2 or q in (0, cols - 1) and cols > 2) else SHARK)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, at(-690, 250, 60 + 226 * m), (X, Y, Z), (46, 46, 46), 34, (25, 18, 25), lambda q, d: W.BLUE if (d @ Z) * m > 0.68 else TOOTH)


def jaws(w):
    """Two horseshoes round the core, on the end of a long wet sleeve."""
    for i in range(6):                                                     # the sleeve
        x = -505 - 38 * i
        w.part = "sleeve"
        w.ring(at(x, -20, 30), X, 236 - 9 * (i % 2) - 4 * i, 30, 24, 30, W.BLUE if i % 3 == 1 else JAW)
    for s in (1, -1):
        gum = []
        for a in np.linspace(0.16, math.tau - 0.16, 150):                  # 0 is the hinge, pi is the lip out in front
            y = s * (215 + 175 * (0.5 - 0.5 * math.cos(a)))
            r = math.sqrt(max(0.0, 590.0 ** 2 - y * y))
            gum.append(at(-r * math.cos(a), y, r * math.sin(a)))
        R = W.resample(np.array(gum), 38)
        for j in range(3):                                                 # a thick gum
            w.part = "gum"
            for i in range(len(R) - 1):
                p = R[i] * (1 + 0.075 * j) + Y * s * 20 * j
                g = W.unit(R[i + 1] - R[i]); o = W.unit(R[i] - g * (R[i] @ g))
                w.plate(p, o, g, (44, 26, 35), W.BLUE if (i + j) % 8 == 0 else JAW)
        T = W.resample(np.array(gum), 58)
        for i in range(1, len(T) - 1):                                     # nails, all different, and all pointing in
            L = 170 + 46 * math.sin(i * 2.2)
            c = T[i]
            d = W.unit(-Y * s + W.unit(c) * 0.10)
            for q in range(3):
                w.part = "tooth"
                w.plate(hold(c + d * (44 + L / 3 * (q + 0.1)), 476, 1138), W.unit(c), d, (30 - 9 * q, 36 - 7 * q, L / 3 * 0.9), TOOTH)


def small(w):
    """Everybody who was standing next to somebody."""
    for k in range(26):
        a = -0.75 + 1.5 * ((k * 0.7549) % 1)
        r = 720 + 330 * ((k * 0.5698) % 1)
        z = -260 + 620 * ((k * 0.618) % 1)
        c = hold(at(r * math.cos(a), 0.9 * r * math.sin(a), z), 700, 1050)
        F = W.unit(at(math.cos(a), math.sin(a), 0.4 * math.sin(k)))
        S_ = W.unit(np.cross(Y, F)); U = np.cross(F, S_)
        for i in range(5):
            w.part = "fish"
            w.plate(hold(c - F * 30 * (i - 2), 480, 1138), S_, F, ((40, 60, 52, 28, 56)[i], 20, 27), W.BLUE if i == 1 and k % 2 else TOOTH)


def build(w):
    jaws(w)
    face(w)
    shark(w)
    small(w)
    B.first(w, "tooth", "gum", "eye", "sleeve", "snout", "gill", "hide", "tail", "fin", "fish")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "teeth": {"pos": at(1010, 60, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "face": {"pos": at(-480, 420, 1000).tolist(), "target": at(-420, 160, 60).tolist(), "fov": 100},
    "above": {"pos": at(200, 1090, 260).tolist(), "target": at(-120, 0, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Time", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shark", "Mass"), ("Anglerfish", "Charge"), ("Squid", "Space"), ("Krill", "Time"))]
HIVES = []
