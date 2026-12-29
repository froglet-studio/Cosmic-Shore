"""The inside of a glass marble: four vanes of colour twisted once round the core while the glass was still soft, and the bubbles that got caught.

It takes about four seconds to make. A rod with the colours in it is pulled, turned and snipped, and rolled down a groove until it is round.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "swapyou"
SEED = 1597
NAME = "I Will Swap You Two for It"
DESCRIPTION = "Hold it up to the light and shut one eye. There is a twist in there, and nobody can say how it got in. It was won on a Tuesday, fairly, against somebody bigger. Since then it has lived in a pocket with some string. It has been offered for, twice. It is not for swaps. Fly in between two of the blades where they are wide, go round with them as they turn, and come out at the other end by the pinch where it was snipped off. Mind the bubbles, they have been in there since it was made."
ORIGIN = {
    "maker": "a rod of soft glass, one twist, and a pair of scissors",
    "today": "it is being held up to a window",
    "needs": "a wall that sets round whatever was moving in it",
}
SEA, PLUM, SUN = W.TEAMS
A = W.unit([0.42, 0.78, 0.46])                                               # the way it was pulled
S = W.unit(np.cross([0.0, 0.0, 1.0], A))
T = np.cross(A, S)


def turn(a):
    return S * math.cos(a) + T * math.sin(a)


def vane(w, a0, dom, seed):
    """One blade: wide by the core, closing to nothing at each end, wrung round as it goes, in three skins with a stripe down it."""
    step = 56
    for i, h in enumerate(np.arange(-1010, 1012, step)):
        f = h / 1010
        wide = 1015 * math.sqrt(max(0.0, 1 - f * f)) * (0.90 + 0.05 * math.sin(5 * f + seed))
        inner = math.sqrt(max(0.0, 452 ** 2 - h * h)) if abs(h) < 452 else 20
        a = a0 + 1.9 * f + 0.10 * math.sin(4 * f + seed)
        n = int((wide - inner) / step)
        for j in range(n):
            r = inner + step * (j + 0.5)
            curl = a + 0.00042 * r                                           # the blade is hooked a little, like a sail
            o = turn(curl)
            t = np.cross(A, o)
            g = W.unit(A + t * r * 1.9 / 1010)                               # along the wring
            nrm = W.unit(np.cross(g, W.unit(o + t * r * 0.00042)))
            p = A * h + o * r
            edge = j == n - 1
            stripe = 0.42 < (r - inner) / max(1.0, wide - inner) < 0.56
            for k in ((0,) if not edge else (-1, 0, 1)):
                w.part = "edge" if edge else "vane"
                w.plate(p + nrm * 20 * k, nrm, g, (step * 0.90, 13, step * 0.92), W.BLUE if edge or stripe else dom)


def build(w):
    for k in range(4):
        vane(w, math.tau * k / 4, (SEA, SUN, PLUM, SUN)[k], k * 1.7)
    for q in range(3):                                                       # threads of a second colour, laid just under the skin and wrung with the rest
        for s in (-1, 1):
            P = []
            for h in np.arange(-900, 905, 36):
                f = h / 1010
                P.append(A * h + turn(math.tau * (q + 0.5) / 3 + 1.9 * f + 0.09 * s) * 1085 * math.sqrt(1 - (h / 1085) ** 2))
            w.part = "thread"
            w.rod(P, 34, 13, 70, PLUM if s > 0 else SEA, normal=P[25])
    for s in (-1, 1):                                                        # the pinch at each end
        for k in range(5):
            w.part = "pinch"
            w.ring(A * s * (1100 - 13 * k), A, 40 + 42 * k, 8 + 5 * k, 20, 30, W.BLUE if k % 2 else SUN)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, W.unit([0.0, 0.1, 1.0]), 260)
    for k, p in enumerate(e.places(34, 70, 110, low=500)):                   # bubbles, drawn out a little along the pull
        R = 24 + 26 * rng.random() ** 2
        w.part = "bubble"
        for q in W.fibonacci(12):
            c = p + q * R + A * float(q @ A) * R * 0.5
            w.plate(c, q, W.tangent_pair(q)[0], (R * 0.80, 7, R * 0.80), W.BLUE)
    c = W.unit([-0.4, 0.55, 0.73])                                           # the window it is being held up to, bent over the glass
    u, v = W.tangent_pair(c)
    for i in range(-4, 5):
        for j in range(-5, 6):
            if i and j:
                p = W.unit(c * 1120 + u * 58 * i + v * 58 * j) * 1122
                w.part = "shine"
                w.plate(p, W.unit(p), v, (50, 7, 50), W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "edge", "vane", "thread", "pinch", "bubble", "shine")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 1, 0)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 820 + turn(2.6) * 700, [0, 0, 0], 108),
    "side": eye(np.array([0.0, 0.1, 1.0]) * 1160, [0, 0, 0], 114),
    "between": eye(turn(0.8) * 1010 + A * 120, -A * 300, 104),
    "other": eye([-520, -160, -1000], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Samurai", "membrane": "Popped", "cytoplasm": ("Rod", "even"), "sky": "Masthead"}
FLORA = [
    {"species": "Blowball", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Tulip", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 4), ("Weevil", "Charge", 3), ("Grasshopper", "Space", 3), ("Koi", "Time", 2))]
HIVES = []
