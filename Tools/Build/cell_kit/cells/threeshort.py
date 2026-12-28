"""The lamp of a firefly from inside: rosettes of lamp cells round air pipes, a window of clear skin below, and a white mirror behind.

No heat comes off it at all. It lets air in for a moment, and the lamp is lit until the air runs out.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import bend, limb

KEY = "threeshort"
SEED = 1553
NAME = "Three Short, One Long"
DESCRIPTION = "Down in the grass somebody is waiting for exactly this. Not two short, and not three short and nothing, which is a different sort of beetle altogether, and hungry. The lamp is made of petals round a pipe. The pipe lets in a breath of air, the petals light up, the air is gone and they go out. No heat comes off it. Nobody has ever made a lamp that good. Fly up a pipe to where it splits, come out through a lit flower, and see if you can count how many are on."
ORIGIN = {
    "maker": "a beetle with one thing to say",
    "today": "it is half way through the third short one",
    "needs": "a wall that lights where a breath of air has just been let in",
}
LAMP, PIPE, DARK = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = W.unit([0.10, 1.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
X = W.unit(np.cross(UP, Z))
FRONT = W.unit(Z + UP * 0.12)


def lit(d):
    """Whether the breath has reached this flower yet: it spreads from the lower left."""
    s = float(d @ W.unit(-X * 0.8 - UP * 0.5 - Z * 0.2)) + 0.12 * math.sin(6 * float(d @ X) + 4 * float(d @ UP))
    return s > 0.02


def flower(w, c, n, R, on, spin):
    """One rosette: petals standing round a pipe mouth in two rows, wide open when it is lit."""
    u, v = W.tangent_pair(n)
    for row, (m, r, tilt) in enumerate(((7, 0.42, 1.0), (11, 0.82, 0.55))):
        t = tilt if on else tilt * 0.35 + 1.0
        for j in range(m):
            a = spin + math.tau * (j + 0.5 * row) / m
            o = u * math.cos(a) + v * math.sin(a)
            g = W.unit(o + n * t)
            p = c + o * R * r * (1.0 if on else 0.62) + n * (26 * row + R * 0.24 * t)
            w.part = "petal"
            w.plate(p, W.unit(n - o * t), g, (math.tau * R * r * (1.0 if on else 0.62) / m * 0.84, 14, R * 0.50), LAMP if on else DARK)
    w.part = "mouth"
    w.ring(c + n * 10, n, R * 0.20, 7, 22, 12, W.BLUE)


def build(w):
    spots = []
    for d in W.fibonacci(96):
        if d @ FRONT > 0.66:
            continue
        spots.append(d)
    for k, d in enumerate(spots):
        flower(w, d * 860, -d, 142, lit(d), k * 0.9)
    trunks = [W.unit(q) for q in (X + UP * 0.2 - Z * 0.5, -X * 0.9 + UP * 0.6 - Z * 0.5, -UP - Z * 0.5 + X * 0.2, UP * 0.9 + X * 0.4 - Z * 0.7)]
    for d in spots:                                                          # every flower has its own pipe, off the nearest trunk behind the wall
        t = max(trunks, key=lambda q: float(q @ d))
        a = W.unit(d * 0.35 + t * 0.65)
        P = bend([d * 890, d * 985, W.unit(d * 0.7 + t * 0.3) * 1040, a * 1062])
        w.part = "pipe"
        w.rod(P, 26, 26, 50, PIPE, normal=d)
    for t in trunks:
        s = W.tangent_pair(t)[0]
        P = [W.unit(t * math.cos(a) + s * math.sin(a)) * 1085 for a in np.linspace(-0.9, 0.9, 40)]
        limb(w, P, (34, 46, 34), 7, 46, 12, "trunk", PIPE, band=4)
        # and one great branch of each comes in past the core
        q = W.unit(np.cross(t, FRONT))
        limb(w, bend([t * 1010, t * 800 + q * 120, t * 610 + q * 260, t * 500 + q * 420]), (44, 38, 30, 24), 7, 44, 12, "trunk", PIPE, band=4)
    u, v = W.tangent_pair(FRONT)
    for row in range(5):                                                     # the window: clear skin in six sided panes, only its frames showing
        b = 0.90 - 0.085 * row
        n = max(6, int(math.tau * 1040 * math.sin(b) / 150))
        for j in range(n):
            f = math.tau * (j + 0.5 * (row % 2)) / n
            d = FRONT * math.cos(b) + (u * math.cos(f) + v * math.sin(f)) * math.sin(b)
            if row > 1 and math.sin(3 * f) > 0.0:
                continue
            w.part = "pane"
            w.ring(d * 1060, d, 72, 6, 13, 13, W.BLUE)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(56, 34, 100, low=470)):                   # sparks, nearer the lit side
        d = W.unit(p)
        n = W.unit(rng.normal(size=3))
        w.part = "spark"
        for q in range(2):
            g = W.tangent_pair(n)[q]
            w.plate(p, n, g, (10, 10, 58), LAMP if lit(d) else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 760), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "petal", "mouth", "trunk", "pipe", "pane", "spark")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1080, UP * 0, 116),
    "lit": eye(X * 560 + Z * 260 + UP * 160, -X * 860 - UP * 420 - Z * 100, 100),
    "edge": eye(-Z * 80 + UP * 660 + X * 160, -UP * 860 + X * 160 - Z * 300, 104, up=Z),
    "back": eye(-X * 420 + UP * 420 - Z * 420, X * 700 - UP * 200 + Z * 100, 104),
}
PARTS = {"nucleus": "Onlyawasher", "membrane": "Spacestation", "cytoplasm": ("Lamplight", "even"), "sky": "Lamplighters"}
FLORA = [
    {"species": "PampasGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Lantern", "element": "Charge", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 8), ("Ladybird", "Mass", 4), ("Lacewing", "Space", 3), ("Moloch", "Time", 2))]
HIVES = []
