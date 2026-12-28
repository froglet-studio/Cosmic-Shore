"""A scallop that has seen something, with all of its eyes, and the core half way in at the door.

It is the only shell that can get up and go.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "scallop"
SEED = 1101
NAME = "It Has Two Hundred Eyes and No Head"
DESCRIPTION = "All along the edge of each half there is a row of small bright eyes, and every one of them has a mirror at the back like a telescope. There is no head for them to belong to. When enough of them have seen a starfish it claps its shell shut and shoots off backwards like a set of false teeth. The core is in the door. Fly along the row of eyes and see how many look round."
PARTS = {"nucleus": "Scallops", "membrane": "Bigtank", "cytoplasm": ("Seabed", "streams"), "sky": "Peacocks"}
ORIGIN = {
    "maker": "a living scallop getting up to leave, and the starfish that is the reason",
    "today": "a creature sees with its head",
    "needs": "a creature that sees all along its edge and has nobody in charge",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELL, EYES, MANTLE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


RIBS = 17


def valve(s, u, v):
    """One half of the shell, s is 1 for the upper and -1 for the lower. u runs across the ribs, v from the hinge to the edge."""
    a = (u - 0.5) * 2 * 1.36
    open_ = math.radians(27)
    R = 1360 * v * (1 - 0.06 * abs(2 * u - 1) ** 3)
    x = R * math.sin(a) * 0.80
    f = R * math.cos(a) * 1.0 + 60 * v
    dome = 210 * math.sin(math.pi * min(1, v * 0.80 + 0.10)) * math.cos(a * 0.72)
    rib = 17 * math.cos(math.tau * RIBS * u) * v
    h = dome + rib
    # turned about the hinge, which is behind the core
    z = -720 + f * math.cos(open_) - h * math.sin(open_)
    y = s * (120 + f * math.sin(open_) + h * math.cos(open_) * 1.0)
    return at(x, y, z)


def grid(s, u, v):
    p = valve(s, u, v)
    e = 0.004
    du = valve(s, min(1, u + e), v) - valve(s, max(0, u - e), v)
    dv = valve(s, u, min(1, v + e)) - valve(s, u, max(0, v - e))
    n = W.unit(np.cross(du, dv))
    if n @ (Y * s) < 0:
        n = -n
    return p, n, W.unit(dv), np.linalg.norm(du) / (2 * e)


def shells(w):
    rows = 20
    for s in (1, -1):
        for r in range(rows):
            v = 0.16 + 0.84 * (r + 0.5) / rows
            for c in range(RIBS * 2):
                u = (c + 0.5) / (RIBS * 2)
                p, n, d, L = grid(s, u, v)
                R = np.linalg.norm(p)
                if not 440 < R < 1140:
                    continue
                w.part = "shell"
                w.plate(p, n, d, (L / (RIBS * 2) * 0.90, 5, 1360 * 0.84 / rows * 0.92), W.BLUE if r % 5 == 4 or c % 2 == 0 and r % 5 == 1 else SHELL)
        for m in (-1, 1):                                                  # the two ears by the hinge
            for i in range(4):
                for j in range(4 - i // 2):
                    w.part = "hinge"
                    w.plate(at(m * (90 + 76 * j), s * (70 + 40 * i), -760 + 50 * i), W.unit(at(0, s, -0.6)), X, (44, 16, 70), W.BLUE if j == 3 else SHELL)


def edge(w):
    """A curtain, a fringe and the eyes."""
    for s in (1, -1):
        U_ = np.linspace(0.03, 0.97, 60)
        for k, u in enumerate(U_):
            for v in (0.95, 0.90, 0.80):
                p, n, d, L = grid(s, u, v)
                R = np.linalg.norm(p)
                if R > 1100:
                    continue
                q = p - n * (30 if v > 0.92 else 62)
                if v > 0.92 and k % 2 == 0:
                    e = W.unit(d - n * 0.9)
                    w.part = "eye"
                    ball(w, hold(q + d * 18 - n * 24, 470, 1130), (X, Y, Z), (28, 28, 28), 14, (24, 24, 24), lambda i, dd: W.BLUE if dd @ e > 0.55 else EYES)
                elif v > 0.92:
                    w.part = "fringe"
                    for j in range(3):
                        e = W.unit(d * 0.7 - n * (0.8 + 0.2 * j))
                        w.plate(hold(q + e * (30 + 40 * j), 470, 1138), W.unit(np.cross(e, X)), e, (17, 26, 38), MANTLE)
                else:
                    w.part = "curtain"
                    w.plate(hold(q - n * 14 * math.sin(k * 0.9), 455, 1130), W.unit(n + 0.5 * np.cross(d, n) * math.cos(k * 0.9)), d, (L / 60 * 0.94, 28, 70), W.BLUE if k % 6 == 0 else MANTLE)


def going(w):
    """Two jets, out by the hinge, and the sand that it has just left."""
    for m in (-1, 1):
        for k in range(4):
            P = [at(m * 330, 40 * (k - 1.5), -640), at(m * 640, 50 * (k - 1.5), -760), at(m * (900 - 30 * k), 130 * (k - 1.5), -560 - 40 * k)]
            w.part = "jet"
            w.rod(W.resample(np.array([hold(p, 560, 1110) for p in B.bezier(P, 24)]), 52), 26, 18, 48, W.BLUE, normal=Y, taper=lambda t: 0.5 + 0.8 * t)


def star(w):
    """It is coming as fast as it can."""
    c = at(560, -760, 560)
    n = W.unit(at(-0.35, 0.86, -0.20)); u = W.unit(np.cross(n, Z)); v = np.cross(n, u)
    for k in range(5):
        a = k / 5 * math.tau + 0.3
        for i in range(8):
            bend = 0.10 * i * (0.5 if k % 2 else -0.4)
            d = u * math.cos(a + bend) + v * math.sin(a + bend)
            g = np.cross(n, d)
            wd = 74 - 8 * i
            for j in (-1, 1):
                w.part = "starfish"
                w.plate(hold(c + d * (36 + 40 * i) + g * j * wd * 0.42 + n * (24 - 2.2 * i), 480, 1138), W.unit(n + g * j * 0.6), d, (wd * 0.8, 18, 37), W.BLUE if i == 7 else EYES)
            w.part = "starfish"
            w.plate(hold(c + d * (36 + 40 * i) + n * (46 - 3.6 * i), 480, 1138), n, d, (16, 16, 24), MANTLE)


def build(w):
    edge(w)
    shells(w)
    star(w)
    going(w)
    B.first(w, "eye", "fringe", "curtain", "starfish", "hinge", "shell", "jet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "door": {"pos": at(-760, 120, 860).tolist(), "target": at(0, 40, 0).tolist(), "fov": 110},
    "above": {"pos": at(420, 1010, 360).tolist(), "target": at(0, 0, -60).tolist(), "fov": 112},
    "side": {"pos": at(1100, 40, -120).tolist(), "target": at(0, 0, -60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Scallop", "Time"), ("Starfish", "Mass"), ("Crab", "Charge"), ("Stingray", "Space"))]
HIVES = []
