"""A seal pup curled round the core on the ice, white all over, looking at you.

It thought that you might be its mother.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealpup"
SEED = 1382
NAME = "She Said She Was Only Going Down There"
DESCRIPTION = "It's nine days old and it's as white as it will ever be. She feeds it for twelve days, on something like mayonnaise, and it goes from thin to a cushion, it gets four pounds heavier every day and it can't do anything about it. Every so often she goes down the hole. There's a ring of black water there and she's gone. It lies beside it and waits. The wind makes a noise. When anything comes up it looks with the whole of both eyes, they've got tears frozen round them, but they aren't crying, it's how they keep them clean. It's you. It's quite pleased anyway. One day she'll go down there and that'll be that, and it'll wait for about six weeks, and get thinner, and then it'll be hungry enough to go and have a look."
SUBJECT = "A white-coated harp seal pup waiting on the ice beside a breathing hole for its mother."
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Icebergtall", "cytoplasm": ("Coastguard", "even"), "sky": "Fjord"}
ORIGIN = {
    "maker": "living seals, and ice with a hole in it",
    "today": "a small creature waiting beside a hole",
    "needs": "a floor that's frozen and a sea underneath it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYES, ICE, PUP = W.TEAMS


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


def pup(w):
    """Seen from over it: a fat comma, with its chin at the edge of the hole."""
    P = curve([at(-560, 470, 260), at(-130, 760, 220), at(360, 720, 190), at(690, 380, 160), at(740, -60, 140), at(590, -440, 130), at(330, -640, 120)], 640, 980, 28); n = len(P); W_ = [(0, 142), (0.10, 168), (0.35, 218), (0.62, 196), (0.88, 94), (1, 54)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 46, 8, lambda t, f, i, q: ("pup", W.BLUE if (i * 5 + q * 3) % 15 == 0 or i % 9 == 8 else PUP))
    for i in range(3, n - 5, 2):                                           # fluff
        for a in (-1.15, -0.5, 0.2, 0.9):
            q0 = b.at(i / (n - 1), a + 0.2 * math.sin(i), 4); o = W.unit(q0 - P[i]); g = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); w.part = "fluff"; w.rod([hold(q0 + W.unit(o * 0.5 + g) * (12 + 21 * j), 474, 1135) for j in range(2)], 15, 13, 20, lambda j, *_: W.BLUE if j else PUP)
    c = at(-600, 420, 360); f = W.unit(at(-0.16, -0.10, 0.98)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"
    ball(w, c, (s, u, f), (190, 174, 160), 200, (38, 18, 38), lambda i, d: W.BLUE if i % 14 == 0 else PUP)
    for m in (-1, 1):                                                      # nearly all eye
        e = c + W.unit(s * m * 0.52 + u * 0.24 + f * 0.8) * 168
        for r, z in ((0, 40), (27, 34), (50, 18)):
            k = max(1, int(math.tau * r / 29))
            for q in range(k):
                t = q / k * math.tau; w.part = "eye"; w.plate(hold(e + (s * math.cos(t) + u * math.sin(t)) * r + f * z, 474, 1145), W.unit(f + (s * math.cos(t) + u * math.sin(t)) * r / 120), s, (27, 26, 27), W.BLUE if r == 28 and q == 1 else EYES)
        for i in range(3):
            w.part = "brow"; w.plate(hold(e + u * (84 + 6 * i) + s * m * (18 * i - 18) + f * 18, 474, 1145), f, s, (17, 24, 17), EYES)
        for j in range(5):
            d = W.unit(s * m * 0.95 + u * (0.10 * j - 0.45) + f * 0.35); w.part = "whisker"; w.rod([hold(c + f * 172 - u * 52 + s * m * 46 + d * (16 + 24 * i), 474, 1145) for i in range(7)], 11, 11, 23, lambda i, *_: W.BLUE if i % 3 == 2 else EYES)
    for i in range(3):
        for j in range(3 - i):
            w.part = "nose"; w.plate(hold(c + f * 184 - u * (20 + 23 * i) + s * 27 * (j - (2 - i) / 2), 474, 1145), f, s, (25, 26, 21), EYES)
    for q0, d in ((at(-250, 640, 400), at(-0.75, -0.55, 0.1)), (at(-330, 880, 230), at(-0.75, 0.35, 0))):       # front flippers
        w.part = "flipper"
        for j in range(-2, 3):
            g = W.unit(d + at(-0.12 * j, 0.20 * j, 0)); w.rod([hold(q0 + g * 25 * i, 474, 1130) for i in range(6 - abs(j) // 2)], 25, 20, 24, lambda i, *_: W.BLUE if i == 5 else PUP, normal=Z)
    g = W.unit(P[-1] - P[-3]); e = np.cross(Z, g)
    for m in (-1, 1):
        for j in range(4):
            w.part = "flipper"; w.rod([hold(P[-1] + W.unit(g + e * m * (0.15 + 0.22 * j)) * (22 + 25 * i), 474, 1125) for i in range(7)], 24, 16, 24, lambda i, *_: W.BLUE if i == 6 else PUP, normal=Z)


def ice(w):
    for ring_ in range(10):                                                # floes, and cracks
        r = 520 + 62 * ring_; k = int(math.tau * r / 80)
        for q in range(k):
            a = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); p = o * r + Z * (-70 - 0.00020 * (r - 500) ** 2); w.part = "ice"; crack = abs(math.sin(2.5 * a + 0.0035 * r)) < 0.10
            if np.linalg.norm(p) < 1115 and not crack:
                w.plate(p, Z, at(-math.sin(a), math.cos(a), 0), (57, 22, math.tau * r / k * 0.90), W.BLUE if (q * 3 + ring_ * 5) % 8 == 0 else ICE)
    for ring_ in range(5):                                                 # the hole
        for q in range(38):
            a = (q + 0.5 * (ring_ % 2)) / 38 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "hole"; r = 500 - 3 * ring_
            if (q + 2 * ring_) % 7:
                w.plate(o * r + Z * (-130 - 72 * ring_), o, Z, (74, 34, 64), W.BLUE if q % 3 == 0 else EYES)


def build(w):
    pup(w)
    ice(w)
    B.first(w, "nose", "eye", "brow", "whisker", "head", "flipper", "pup", "fluff", "hole", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-640, 480, 1090).tolist(), "target": at(-600, 410, 350).tolist(), "fov": 80},
    "hole": {"pos": at(160, -700, 860).tolist(), "target": at(40, -300, -60).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Gull", "Space"))]
HIVES = []
