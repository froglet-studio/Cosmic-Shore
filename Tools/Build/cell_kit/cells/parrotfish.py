"""A parrotfish asleep on the reef in the bubble it has blown for itself, with the core tucked under its fin.

It takes an hour to make and it is thrown away every morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotfish"
SEED = 1254
NAME = "It Makes Its Own Bed Every Night"
DESCRIPTION = "All day it bites lumps off the reef with a beak like a parrot's and eats them, and what comes out at the other end is a white beach. When it gets dark it wedges itself in and starts to blow. The bubble comes out of its mouth and goes back over its head and shuts behind its tail. It is there to keep the smell in, so that the eel does not find out who is at home, and to keep out the small things that bite. It snores with its eyes open. Come in through the hole that it leaves at the front for breathing, along its side, round the core, and out where the bubble has not quite shut."
PARTS = {"nucleus": "Hesstillinit", "membrane": "Kelpforest", "cytoplasm": ("Firstswim", "even"), "sky": "Fancorals"}
ORIGIN = {
    "maker": "a living parrotfish on a coral reef at night",
    "today": "a creature that sleeps goes and hides",
    "needs": "a creature that makes itself a room, wherever it is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BUBBLE, REEF, FISH = W.TEAMS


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


def fish(w):
    P = curve([at(840, -60, 250), at(620, -330, 330), at(230, -520, 380), at(-240, -530, 360), at(-620, -330, 280), at(-850, 10, 160), at(-900, 260, 60)], 560, 1000, 34); n = len(P)
    up = Z * 0.55 - Y * 0.75
    skin(w, B.Body(B.path(P), [(0, 58), (0.12, 128), (0.4, 150), (0.75, 110), (1, 40)], [(0, 76), (0.12, 180), (0.4, 240), (0.75, 150), (1, 74)], back=up), n, 48, 22, lambda s, f, i, q: ("scale", W.BLUE if (i + 2 * q) % 6 == 0 else REEF if i < n * 0.16 and q % 3 == 0 else FISH))
    c = P[0]; g = W.unit(P[0] - P[2]); u = W.unit(up - g * (up @ g)); s = np.cross(u, g)
    for m in (-1, 1):                                                      # the beak, in two halves, with a smile
        for i in range(5):
            for q in range(-2, 3):
                w.part = "beak"
                w.plate(hold(c + g * (16 + 28 * i) + u * m * (58 - 8 * i) + s * q * (25 - 3.6 * i), 470, 1130), W.unit(u * m + s * q * 0.4 + g * 0.3 * i / 4), g, (25 - 3 * i, 26, 27), W.BLUE if i == 4 else REEF)
        k = int(n * 0.13); o = P[k] + s * m * 140 + u * 78; n_ = W.unit(s * m + u * 0.2); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        w.plate(hold(o + n_ * 14, 470, 1130), n_, b_, (38, 30, 38), W.BLUE)
        for q in range(12):
            t = q / 12 * math.tau; e = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(o + n_ * 8 + e * 52, 470, 1130), n_, W.unit(e), (28, 32, 28), REEF)
        k = int(n * 0.30); o = P[k] + s * m * 146 - u * 20
        for j in range(9):                                                 # a fin like a hand under a pillow
            a = -0.7 + 0.19 * j; e = W.unit(-g * math.cos(a) + u * math.sin(a) + s * m * 0.42); w.part = "fin"
            w.rod([hold(o + e * (24 + 34 * i), 470, 1130) for i in range(8 - abs(j - 4) // 2)], 32, 15, 33, lambda i, *_: W.BLUE if i % 3 == 2 else REEF, normal=W.unit(np.cross(e, u)))
    for i in range(int(n * 0.16), int(n * 0.90)):                          # one long fin along the top and one below
        t = i / n; gg = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); v = W.unit(up - gg * (up @ gg)); h = np.interp(t, (0, 0.12, 0.4, 0.75, 1), (76, 180, 240, 150, 74))
        for m in (1, -1):
            if m < 0 and t < 0.5:
                continue
            w.part = "crest"
            w.rod([hold(P[i] + v * m * (h + 22 + 32 * j) + gg * 12 * j, 470, 1130) for j in range(4)], 30, 16, 31, lambda j, *_: W.BLUE if j == 3 else REEF, normal=np.cross(gg, v))
    e = P[-1]; g = W.unit(P[-1] - P[-4]); v = W.unit(up - g * (up @ g))
    for j in range(9):
        a = (j - 4) * 0.22; d = W.unit(g * math.cos(a) + v * math.sin(a)); w.part = "tail"
        w.rod([hold(e + d * (16 + 34 * i), 470, 1130) for i in range(6 + abs(j - 4) // 2)], 32, 16, 33, lambda i, *_: W.BLUE if i % 3 == 2 else FISH, normal=np.cross(d, v))


def bubble(w):
    """Blown in rings, from the front to the back, and thinner than it looks."""
    ax = W.unit(at(0.16, 0.10, 0.98)); a_ = W.unit(np.cross(ax, Y)); b_ = np.cross(a_, ax); R = 1060
    for i in range(5, 23):
        th = i / 24 * math.pi; r = R * math.sin(th); k = int(math.tau * r / 74); wob = 16 * math.sin(2.1 * i)
        for q in range(k):
            t = (q + 0.5 * (i % 2)) / k * math.tau; d = W.unit(ax * math.cos(th) + (a_ * math.cos(t) + b_ * math.sin(t)) * math.sin(th))
            if d @ Y < -0.70:
                continue
            w.part = "bubble"
            w.plate(d * (R + wob + 14 * math.sin(3 * t + i)), d, W.unit(np.cross(ax, d)), (13, 24, 62), W.BLUE if (q + i) % 5 == 0 else BUBBLE)
    for q in range(20):                                                    # small ones, that it did not mean
        t = q * W.GOLDEN; d = W.unit(ax * (0.99 - 0.3 * ((q * 0.7549) % 1)) + (a_ * math.cos(t) + b_ * math.sin(t)) * 0.55 * ((q * 0.5698) % 1 + 0.35)); r = 22 + 24 * ((q * 0.38) % 1); c = d * (640 + 260 * ((q * 0.618) % 1)); w.part = "small"
        for j in range(3):
            e1 = (X, Y, Z)[j]; e2 = (Y, Z, X)[j]; k = 7 + int(r / 12)
            for i in range(k):
                a = i / k * math.tau; o = e1 * math.cos(a) + e2 * math.sin(a)
                w.plate(c + o * r, o, W.unit(np.cross(o, np.cross(e1, e2))), (10, 12, math.tau * r / k * 0.8), BUBBLE if i % 3 else W.BLUE)


def reef(w):
    for q in range(62):
        a = q * W.GOLDEN; h = -0.60 - 0.37 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); kind = q % 3; u = W.unit(np.cross(d, X + 0.2 * Z)); v = np.cross(d, u); c = d * 1090
        if kind == 0:                                                      # brain
            R = 74 + 44 * ((q * 0.5698) % 1); w.part = "coral"
            ball(w, d * 1070, (u, -d, v), (R, R * 0.8, R), int(R * 0.62), (36, 26, 36), lambda i, e: W.BLUE if math.sin(9 * e[0] + 4 * math.sin(5 * e[2])) > 0.7 else REEF, keep=lambda e: e[1] > -0.2)
        elif kind == 1:                                                    # staghorn
            for j in range(7):
                g = W.unit(-d + 0.9 * (u * math.cos(0.9 * j) + v * math.sin(0.9 * j)) * (0.3 + 0.1 * j)); w.part = "horn"
                w.rod([hold(c + g * (10 + 31 * i), 720, 1130) for i in range(4 + (q + j) % 4)], 27, 26, 30, lambda i, *_: W.BLUE if i > 3 else REEF, taper=lambda t: 1.2 - 0.5 * t)
        else:                                                              # a table
            for i in range(3):
                k = (1, 7, 13)[i]
                for j in range(k):
                    t = j / k * math.tau; w.part = "table"
                    w.plate(d * 1000 + (u * math.cos(t) + v * math.sin(t)) * 44 * i, -d, W.unit(u * math.cos(t) + v * math.sin(t)), (40, 18, 40), REEF if i < 2 else W.BLUE)
            w.part = "table"
            w.rod([d * (1020 + 26 * j) for j in range(4)], 40, 38, 25, REEF)


def build(w):
    fish(w)
    bubble(w)
    reef(w)
    B.first(w, "eye", "eye ring", "beak", "fin", "scale", "crest", "tail", "small", "bubble", "coral", "horn", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 260, 760).tolist(), "target": at(640, -160, 260).tolist(), "fov": 92},
    "behind": {"pos": at(-860, 420, 640).tolist(), "target": at(-300, -120, 180).tolist(), "fov": 104},
    "below": {"pos": at(120, -760, 860).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Mass"), ("Eel", "Charge"), ("Octopus", "Time"), ("Harlequin", "Space"))]
HIVES = []
