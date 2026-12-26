"""The inside of one beating hair, cut across: nine double pipes in a ring, two rows of hands on each, and the core running up the middle.

The same nine and the same two are in a sperm's tail, a windpipe, a fern's sperm and a pond animal's oars. Nobody has found a better number.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import bend

KEY = "pullleft"
SEED = 1511
NAME = "Everybody on the Left, Pull"
DESCRIPTION = "This is what is inside anything small that swims. Nine double pipes stand in a ring, and every pipe has two rows of hands that catch hold of the next one and walk up it. If all of them pulled at once nothing would happen. So the left side pulls, and the hair bends one way, and then the right side pulls. That is swimming. It has been nine pipes for a thousand million years, in your windpipe and in the pond, and nobody has ever tried ten. Fly up between two pipes and mind the hands."
ORIGIN = {
    "maker": "whatever first needed to be somewhere else",
    "today": "the left side is pulling, and the ring is bent",
    "needs": "a tower that bends when one side of it is told to climb",
}
PIPE, TWIN, HAND = W.TEAMS
A = W.unit([0.16, 0.50, 0.85])                                               # up the hair, and towards whoever is looking
S = W.unit(np.cross([0.0, 1.0, 0.0], A))
T = np.cross(A, S)


def spine(h):
    """The middle of the hair at this height: straight by the core and swept to the left above and below it."""
    return A * h - S * (0.00020 * h * h) + T * 30 * math.sin(h / 420)


def ring(k, h):
    """Where pipe k is at height h, with the directions out from the middle and round the ring."""
    a = math.tau * k / 9 + 0.00012 * h
    o = S * math.cos(a) + T * math.sin(a)
    return spine(h) + o * 660, o, np.cross(A, o)


def pipes(w):
    for k in range(9):
        for q, (dom, shift, r, m) in enumerate(((PIPE, -58, 74, 11), (TWIN, 62, 74, 11))):
            top = 960 - 95 * ((k * 4) % 5) if k % 2 else 900                 # cut off at different heights, so that the ends show
            for i, h in enumerate(np.arange(-930, top, 58.0)):
                p, o, t = ring(k, h)
                c = p + t * shift + o * (14 if q else -10)
                for j in range(m):
                    a = math.tau * (j + 0.5 * (i % 2)) / m
                    n = o * math.cos(a) + t * math.sin(a)
                    if q and n @ t < -0.62:                                  # the second pipe leans on the first and saves itself a wall
                        continue
                    s = c + n * r
                    if not 446 < np.linalg.norm(s) < 1120:
                        continue
                    w.part = "pipe" if q == 0 else "twin"
                    w.plate(s, n, A, (math.tau * r / m * 0.86, 11, 52), W.BLUE if i % 6 == 5 else dom)


def hands(w):
    """Two rows to a pipe, reaching for the next one: the left side has hold, the right side is waiting."""
    for k in range(9):
        for i, h in enumerate(np.arange(-860, 880, 128.0)):
            p, o, t = ring(k, h)
            pull = o @ S < 0.1
            for row, r in enumerate((44, -44)):
                b = p + t * 144 + o * r
                e = b + t * (96 if pull else 52) + A * (46 if pull else -34) + o * (0 if pull else 24 * (1 if row == 0 else -1))
                if not 470 < np.linalg.norm(b) < 1085 or np.linalg.norm(e) < 450:
                    continue
                g = W.unit(e - b)
                w.part = "hand"
                w.rod([b, e], 21, 21, 60, HAND)
                for f in (-1, 0, 1):                                         # three fingers
                    d = W.unit(g + A * 0.55 * f)
                    w.plate(e + d * 24, o, d, (13, 13, 40), HAND if f else W.BLUE)


def spokes(w):
    """From each pipe to the hub, with a knob on the end, and the two pipes of the middle opened out to go round the core."""
    for k in range(9):
        for i, h in enumerate(np.arange(-820, 860, 164.0)):
            p, o, t = ring(k, h)
            a, b = p - o * 100, p - o * (250 if abs(h) > 330 else 170)
            if min(np.linalg.norm(a), np.linalg.norm(b)) < 470 or np.linalg.norm(a) > 1090:
                continue
            w.part = "spoke"
            w.rod([a, b], 15, 15, 80, W.BLUE)
            w.plate(b - o * 16, o, A, (52, 18, 66), TWIN)
    for q in (-1, 1):
        for h in np.arange(-900, 960, 56.0):
            wide = 92 + 470 * math.exp(-(h / 420) ** 4)
            c = spine(h) + S * q * wide
            m = 8
            for j in range(m):
                a = math.tau * j / m
                n = S * math.cos(a) + T * math.sin(a)
                s = c + n * 52
                if 446 < np.linalg.norm(s) < 1110 and abs(h) > 420:
                    w.part = "middle"
                    w.plate(s, n, A, (35, 12, 50), PIPE if q < 0 else TWIN)


def skin(w):
    """The hair's own skin, left on along the back."""
    for i, h in enumerate(np.arange(-900, 700, 86.0)):
        for j in range(44):
            a = math.tau * (j + 0.5 * (i % 2)) / 44
            o = S * math.cos(a) + T * math.sin(a)
            if o @ S < 0.30 + 0.25 * math.sin(h / 170):
                continue
            s = spine(h) + o * 930
            if np.linalg.norm(s) < 1130:
                w.part = "skin"
                w.plate(s, o, A, (118, 11, 74), W.BLUE if (i + j) % 7 else HAND)


def build(w):
    pipes(w)
    hands(w)
    spokes(w)
    skin(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, A, 260)
    for k, p in enumerate(e.places(40, 34, 100, low=470)):                   # fuel, on its way to the hands
        d = W.unit(rng.normal(size=3))
        w.part = "fuel"
        u = W.tangent_pair(d)[0]
        for q in range(3):
            w.plate(p + d * (24 * q - 24), d, u, (24, 18, 24), HAND if q == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "pipe", "twin", "middle", "spoke", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=T):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 1150 + S * 60, A * 0 - S * 40, 114),
    "hands": eye(-S * 380 + T * 900 + A * 420, ring(2, -300)[0], 100, up=A),
    "side": eye(-S * 1120 + A * 160 + T * 120, S * 100, 108, up=A),
    "back": eye(-A * 1130 + T * 160 - S * 260, S * 40, 108),
}
PARTS = {"nucleus": "Molecule", "membrane": "Fangs", "cytoplasm": ("Solution", "streams"), "sky": "River"}
FLORA = [
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bamboo", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Paramecium", "Time", 4), ("Polliwog", "Mass", 4), ("WaterStrider", "Space", 3), ("Tripos", "Charge", 4))]
HIVES = []
