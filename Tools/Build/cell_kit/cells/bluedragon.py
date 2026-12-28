"""A blue dragon floating on its back under the top of the sea, with the core for the bubble it swallowed.

The stings are not its own. It ate somebody who had some.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bluedragon"
SEED = 1213
NAME = "It Is Wearing Its Dinner"
DESCRIPTION = "It is about as long as a thumbnail and it lives upside down under the top of the sea, held up by one bubble that it swallowed on purpose. It eats the jellyfish that everybody else gets out of the water for. It does not digest the stings. It keeps the best ones, and carries them out to the ends of its fingers, and has them ready. Come in between two of its hands, go round the bubble, out along one finger as far as the tip, and back down the tail to see what is left of lunch."
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Itisallhers", "cytoplasm": ("Drop", "beads"), "sky": "Doyouneedahand"}
ORIGIN = {
    "maker": "a living blue dragon on the open sea",
    "today": "a creature eats and it is gone",
    "needs": "a creature that puts on the weapons of whatever it eats",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, STING, SLUG = W.TEAMS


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


def fan(w, root, a0, n, L, spread):
    """A hand: a short arm and a great many fingers, longest in the middle."""
    d = at(math.cos(a0), math.sin(a0), 0)
    w.part = "arm"
    Q = [hold(root + d * x + Z * 0.10 * x, 486, 1130) for x in (-10, 20, 50, 80)]
    skin(w, B.Body(B.path(Q), [(0, 88), (1, 58)], [(0, 74), (1, 50)], back=Z), 4, 36, 24, lambda s, f, i, q: ("arm", W.BLUE if i == 3 else SLUG))
    c = Q[-1]
    for q in range(n):
        x = 2 * q / (n - 1) - 1; a = a0 + spread * x; g = at(math.cos(a), math.sin(a), 0); ln = L * (1 - 0.42 * x * x)
        m = max(4, int(ln / 38)); lift = 0.42 * (-1) ** q
        for j in range(m):
            t = j / (m - 1); p = c + g * (46 + ln * t) + Z * (lift * 90 * math.sin(math.pi * 0.5 * t) + 40 * t)
            if not 486 < np.linalg.norm(p) < 1128:
                continue
            wd = (30 + 40 * math.sin(math.pi * (0.12 + 0.80 * t))) * (1 - 0.25 * t)
            w.part = "finger"
            w.plate(p, Z, g, (wd, 22, ln / m * 0.92), STING if j == m - 1 else W.BLUE if j == m - 2 else SLUG)


def slug(w):
    for m in (-1, 1):                                                      # its two sides, stretched round the bubble
        P = [at(m * 560 * math.sin(x), 590 * math.cos(x), 30) for x in np.linspace(0.16, math.pi - 0.14, 44)]
        r = [(0, 60), (0.35, 74), (1, 50)]
        skin(w, B.Body(B.path(P), r, r, back=Z), 42, 36, 14, lambda s, f, i, q: ("side", SEA if abs(f) < 0.55 else W.BLUE if i % 6 == 5 else SLUG))
        for a, y, n, L, sp in ((0.46, 290, 11, 520, 0.98), (-0.24, -110, 9, 430, 0.74), (-0.92, -440, 7, 330, 0.72)):
            x = 560 * math.sqrt(max(0, 1 - (y / 590) ** 2)) + 50
            fan(w, at(m * x, y, 40), a if m > 0 else math.pi - a, n, L, sp)
    P = curve([at(0, 590, 40), at(0, 690, 50), at(0, 800, 70), at(0, 880, 100)], 520, 1000, 32)
    r = [(0, 90), (0.6, 104), (1, 82)]
    skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 34, 16, lambda s, f, i, q: ("neck", SEA if abs(f) < 0.5 else W.BLUE if i % 4 == 3 else SLUG))
    c = at(0, 925, 130); w.part = "head"
    ball(w, c, (X, Y, Z), (104, 72, 88), 80, (34, 22, 34), lambda q, d: W.BLUE if q % 8 == 0 else SLUG, keep=lambda d: np.linalg.norm(c + at(d[0] * 104, d[1] * 72, d[2] * 88)) < 1125)
    for m in (-1, 1):
        for g, o in ((W.unit(at(m * 0.75, 0.62, 0.35)), at(m * 78, 34, 40)), (W.unit(at(m * 0.95, 0.10, 0.45)), at(m * 104, -14, 50))):
            w.part = "horn"
            w.rod([hold(c + o + g * 30 * j, 500, 1134) for j in range(4)], 24, 24, 27, STING)
        w.part = "eye"
        w.plate(hold(c + at(m * 40, 8, 104), 500, 1134), W.unit(at(m * 0.3, 0, 1)), Y, (28, 24, 34), W.BLUE)
    T = curve([at(0, -590, 30), at(20, -720, 40), at(90, -850, 60), at(210, -930, 90), at(330, -900, 130)], 520, 1060, 32)
    r = [(0, 84), (0.5, 50), (1, 16)]
    skin(w, B.Body(B.path(T), r, r, back=Z), len(T), 32, 22, lambda s, f, i, q: ("tail", SEA if abs(f) < 0.5 else W.BLUE if i % 4 == 3 else SLUG))


def lunch(w):
    """What is left of a man of war: the float, with its sail, and some of the strings."""
    c = at(-520, -560, 470); g = W.unit(at(0.8, 0.25, 0.2)); u = W.unit(at(-0.2, 1, 0)); u = W.unit(u - g * (u @ g)); s_ = np.cross(g, u)
    w.part = "float"
    ball(w, c, (s_, u, g), (76, 78, 150), 100, (38, 40, 38), lambda q, d: W.BLUE if q % 6 == 0 else STING, keep=lambda d: np.linalg.norm(c + s_ * d[0] * 76 + u * d[1] * 78 + g * d[2] * 150) < 1120)
    for i in range(8):
        w.part = "sail"
        w.plate(hold(c + g * (i - 3.5) * 36 + u * (104 + 22 * math.sin(math.pi * i / 7)), 500, 1130), s_, u, (32, 22, 40 + 26 * math.sin(math.pi * i / 7)), W.BLUE if i % 2 else SLUG)
    for q in range(9):
        R = [hold(c + g * (q - 4) * 30 - u * (84 + 32 * j) + s_ * 22 * math.sin(0.9 * j + q), 500, 1125) for j in range(4 + (q * 5) % 5)]
        w.part = "string"
        w.rod(R, 20, 20, 29, lambda j, *_: W.BLUE if j % 3 == 2 else STING)


def sea(w):
    """The top of the sea, all round the outside, in long low waves."""
    for q, d in enumerate(W.fibonacci(2600)):
        k = math.sin(10 * (d @ Y) + 2.2 * math.sin(3 * (d @ X)))
        if d @ Z > -0.30 or k < 0.10:
            continue
        w.part = "wave"
        w.plate(d * (1092 + 24 * k), -d, W.unit(np.cross(d, Y)), (44, 24, 72), W.BLUE if k > 0.95 else STING if k > 0.62 else SEA)


def build(w):
    slug(w)
    lunch(w)
    sea(w)
    B.first(w, "eye", "horn", "head", "neck", "arm", "side", "finger", "tail", "sail", "float", "string", "wave")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "hand": {"pos": at(700, 560, 880).tolist(), "target": at(560, 300, 60).tolist(), "fov": 110},
    "lunch": {"pos": at(-240, -560, 1080).tolist(), "target": at(-420, -520, 300).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 180, -780).tolist(), "target": at(0, 0, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glaucus", "Mass"), ("Siphon", "Charge"), ("Porpita", "Time"), ("Octopus", "Space"))]
HIVES = []
