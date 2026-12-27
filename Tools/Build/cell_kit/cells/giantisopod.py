"""A giant isopod at the bottom of a tank, gone nearly right round the core, not eating.

This one is a true story.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "giantisopod"
SEED = 1334
NAME = "It Was Not Hungry"
DESCRIPTION = "It lives in an aquarium in Japan, and it's a woodlouse as big as a shoe. On the second of January it had a mackerel. Then it stopped. They gave it another mackerel, and it went over and put its face on it, and thought, and went away again. They tried it with squid. It did that for five years and forty-three days. People came to see it not eating. Somebody made a hat. It was exactly the same weight at the end, and they never found out why. Down where it comes from there might be one whale in a lifetime, so it may only have been waiting for somebody to ask it properly."
SUBJECT = "Giant isopod No. 1, Bathynomus, at Toba Aquarium in Japan, which fasted for five years and refused its mackerel."
PARTS = {"nucleus": "Lobstercatch", "membrane": "Rigging", "cytoplasm": ("Bubbles", "even"), "sky": "Portholes"}
ORIGIN = {
    "maker": "living giant isopods and something that has sunk",
    "today": "a creature that can go for years on one meal",
    "needs": "a floor where food comes down once in a very long time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYE, FISH, PLATE = W.TEAMS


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


def polar(d, r, z=0):
    """Round the core by degrees, a little nearer to whoever is looking."""
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 120)


SEG = 13


def louse(w):
    """In plates, side on, with its back to the wall and all its feet to the core."""
    A0, A1 = 208, -52
    def frame(s):
        d = A0 + (A1 - A0) * s; o = W.unit(polar(d, 1) - polar(d, 0)); g = W.unit(polar(d - 0.5, 700) - polar(d + 0.5, 700)); return polar(d, 742), o, g
    for k in range(SEG):
        s0 = 0.085 + 0.80 * k / SEG; wd = 236 * math.sin(math.pi * (0.20 + 0.66 * (k + 0.5) / SEG)) ** 0.7; ht = 172 * math.sin(math.pi * (0.22 + 0.62 * (k + 0.5) / SEG)) ** 0.7
        for row in range(3):
            c, o, g = frame(s0 + 0.80 / SEG * (row + 0.35) / 3.3); lip = 9 * row; m = max(9, int(math.pi * (wd + ht) / 2 / 33))
            for q in range(m):
                t = (q + 0.5) / m * math.pi - math.pi / 2; e = o * math.cos(t) * (ht + lip) + Z * math.sin(t) * (wd * 0.86 + lip); w.part = "plate"
                w.plate(hold(c + e, 474, 1145), W.unit(o * math.cos(t) / ht + Z * math.sin(t) / wd - g * 0.0012), g, (math.pi * (wd + ht) / 2 / m * 0.88, 11, 60 + 20 * math.cos(t)), W.BLUE if row == 2 else PLATE)
        c, o, g = frame(s0 + 0.03)
        for m in (-1, 1):
            w.part = "skirt"
            w.rod([hold(c + Z * m * (wd * 0.88 + 12 + 5 * i) - o * (16 + 25 * i) + g * 7 * i, 474, 1140) for i in range(3)], 44, 17, 25, lambda i, *_: W.BLUE if i == 2 else PLATE, normal=Z)
            if k < 7 or k % 2:                                             # seven pairs of legs
                L = [c + Z * m * wd * 0.52 - o * 40, c + Z * m * (wd * 0.60) - o * 130 + g * 24, c + Z * m * wd * 0.42 - o * 215 + g * (40 if k < 4 else -30)]; w.part = "leg"
                w.rod([hold(v, 446, 1130) for v in W.resample(np.array(L), 25)], 26, 24, 25, lambda i, *_: W.BLUE if i % 4 == 3 else EYE)
    c, o, g = frame(0.045); s = Z; w.part = "head"                       # a face like a helmet
    ball(w, c + o * 26, (Z, o, -g), (152, 118, 92), 190, (33, 20, 33), lambda i, d: W.BLUE if i % 9 == 0 else PLATE)
    for m in (-1, 1):
        for i in range(7):                                                 # big shiny triangles for eyes
            for j in range(7 - i):
                w.part = "eye"
                w.plate(hold(c + o * (60 - 19 * i) + Z * m * (146 + 6 * i - 2 * j) - g * (64 - 23 * j - 11 * i) , 474, 1140), W.unit(Z * m + o * 0.25 - g * 0.35), g, (18, 24, 20), W.BLUE if i + j == 6 else EYE)
        T = curve([c + Z * m * 60 - g * 70, c + Z * m * 150 - g * 190 + o * 60, c + Z * m * 200 - g * 330 + o * 20, c + Z * m * 180 - g * 440 - o * 90], 474, 1130, 27); w.part = "feeler"
        w.rod(T, 24, 24, 27, lambda i, *_: W.BLUE if i % 4 == 3 else PLATE, taper=lambda t: 1.3 - 0.8 * t)
    for j in range(-4, 5):                                                 # and a fan at the other end
        c, o, g = frame(0.90); e = W.unit(g + Z * 0.17 * j - o * 0.12); w.part = "fan"
        w.rod([hold(c + o * (90 - 7 * abs(j)) + Z * 24 * j + e * (20 + 30 * i), 474, 1140) for i in range(8 - abs(j) // 2)], 30, 20, 30, lambda i, *_: W.BLUE if i % 4 == 3 else PLATE, normal=W.unit(o + Z * 0.1 * j))


def mackerel(w, o, f, u, k):
    f = W.unit(f); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    P = [o + f * (-150 + 27 * i) * k for i in range(12)]; W_ = [(0, 12 * k), (0.4, 46 * k), (0.75, 50 * k), (1, 20 * k)]
    skin(w, B.Body(B.path(P), [(a, 0.7 * b) for a, b in W_], W_, back=u), 12, 26, 15, lambda s_, g, i, q: ("fish", W.BLUE if abs(g) < 1.0 and i % 2 else FISH))
    for m in (-1, 1):
        w.part = "fish"
        w.rod([hold(P[0] - f * (20 + 22 * i) * k + u * m * (12 + 19 * i) * k, 474, 1130) for i in range(3)], 24, 14, 24, lambda i, *_: W.BLUE if i == 2 else FISH, normal=s)
        w.plate(hold(P[-2] + s * m * 26 * k + u * 8, 474, 1130), s * m, f, (22, 20, 22), EYE)


def tank(w):
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 66 * i, 66 * j; p = at(x, -1010 + 0.00016 * (x * x + z * z), z)
            if np.linalg.norm(p) < 1120:
                w.part = "gravel"
                w.plate(p, W.unit(at(0.14 * math.sin(i * 2.1 + j), 1, 0.14 * math.cos(j * 1.9))), X, (57, 14, 57), W.BLUE if (i * 3 + j * 5) % 8 == 0 else EYE if (i + j) % 2 else FISH)
    mackerel(w, at(760, -560, 260), at(0.75, -0.35, 0.2), Y, 1.15)         # Monday's
    mackerel(w, at(850, 120, -160), at(-0.4, -0.8, 0.2), at(-0.8, 0.4, 0), 0.9)
    mackerel(w, at(640, 700, -260), at(-0.6, -0.6, 0.3), at(-0.7, 0.6, 0), 0.9)
    for q in range(90):                                                    # the glass, one side of it, and people's hands on it
        x = -900 + 200 * (q % 10); y = -540 + 130 * (q // 10); p = at(x, y, -640); w.part = "glass"
        if 700 < np.linalg.norm(p) < 1100 and (q % 10 + q // 10) % 2:
            for h in (-1, 1):
                w.plate(p + X * 90 * h, Z, Y, (17, 15, 96), W.BLUE)


def build(w):
    louse(w)
    tank(w)
    B.first(w, "eye", "head", "feeler", "fan", "plate", "skirt", "leg", "fish", "gravel", "glass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-1000, -520, 560).tolist(), "target": at(-660, -260, 140).tolist(), "fov": 92},
    "line": {"pos": at(300, 840, 820).tolist(), "target": at(100, 720, 140).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
