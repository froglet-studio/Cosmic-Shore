"""One round room inside a sponge: thirty cells stand on its wall, each a collar of bristles with a whip in it, and all of them are beating.

Nobody is in time with anybody. The water comes in at small pores between them, loses what it carried to the collars, and leaves by the one big door.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, limb

KEY = "everybodystir"
SEED = 1381
NAME = "Everybody Stir"
DESCRIPTION = "You are in one room of a sponge, and it is lunch. A sponge has no mouth, no stomach, no heart and no head, so everybody helps. Every cell on the wall has a whip, and it whips, and nobody is keeping time. It works anyway. Water comes in at the little pores, leaves its crumbs on the collars, and goes out by the big door. A sponge the size of your thumb gets through a bath a day like this. Fly in at the door against the stream, weave between the whips, and go out by a pore if you can find one that fits."
ORIGIN = {
    "maker": "a sponge, a room at a time",
    "today": "the collars and their whips stand still, frozen between two beats",
    "needs": "a whip that beats, and water that moves because of it and carries small things to the wall",
}
COLLAR, BODY, WHIP = W.TEAMS
UP = W.unit([0.08, 1.0, 0.0])
Z = np.array([0.24, 0.06, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
DOOR = math.cos(0.60)


def cells():
    return [(i, d) for i, d in enumerate(W.fibonacci(36)) if d @ Z < DOOR - 0.08]


def collar(w, i, d):
    """One cell: a round body on the wall, a ring of bristles leaning out from it like a shuttlecock, and the whip up the middle."""
    x, y = W.tangent_pair(d)
    turn = i * 2.4
    x, y = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
    ball(w, d * 1030, ((d, 0.92), (x, 1), (y, 1)), 128, 54, "body", BODY, lambda q: q[0] < -0.45, 13)
    tall = 250 + 34 * math.sin(i * 1.7)
    n = 14
    for j in range(n):
        a = math.tau * j / n
        o = x * math.cos(a) + y * math.sin(a)
        side = np.cross(d, o)
        for k in range(3):
            t0, t1 = k / 3, (k + 1) / 3
            r0, r1 = (74 + 96 * t ** 1.4 for t in (t0, t1))
            p, q = d * (925 - tall * t0) + o * r0, d * (925 - tall * t1) + o * r1
            w.part = "collar"
            w.plate((p + q) / 2, np.cross(W.unit(q - p), side), W.unit(q - p), (14, 10, tall / 3 * 0.92), COLLAR)
    for t in (0.97,):                                                   # the web that holds the bristles a hair apart
        r = 74 + 96 * t ** 1.4
        w.part = "web"
        w.ring(d * (925 - tall * t), d, r + 11, 16, 8, 14, W.BLUE)
    L = []
    for s in np.linspace(0, 1, 40):                                          # the whip, caught in the middle of a beat
        swing = 86 * s ** 0.8 * math.sin(math.tau * 1.45 * s - i * 1.31)
        L.append(d * (920 - (345 + 24 * math.sin(i)) * s) + x * swing + y * 0.35 * swing * math.cos(i))
    limb(w, L, (24, 20, 15, 9), 4, 42, 12, "whip", WHIP, band=0)


def wall(w, C):
    """The skin between them, in small tiles, with a pore wherever three neighbours leave room for one."""
    D = np.array([d for _i, d in C])
    pores = []
    for d in W.fibonacci(900):
        c = np.sort(D @ d)[::-1]
        if d @ Z < DOOR - 0.10 and c[0] < math.cos(0.30) and all(d @ q < math.cos(0.36) for q in pores):
            pores.append(d)
    for d in W.fibonacci(520):
        if d @ Z > DOOR or (D @ d).max() > math.cos(0.135) or any(d @ q > math.cos(0.085) for q in pores):
            continue
        x, _y = W.tangent_pair(d)
        w.part = "skin"
        w.plate(d * 1062, d, x, (104, 13, 104), W.BLUE)
    for q in pores:
        w.part = "pore"
        w.ring(q * 1040, q, 74, 34, 14, 12, BODY)
    return pores


def door(w):
    """The way out: a throat of long cells laid side by side, wide at the lip."""
    for k in range(4):
        a = 0.60 - 0.035 * k
        r = 1040 - 66 * k + 24 * (k == 3)
        w.part = "door"
        n = 40 - 3 * k
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o = X * math.cos(f) + UP * math.sin(f)
            d = Z * math.cos(a) + o * math.sin(a)
            w.plate(d * r, W.unit(d * 0.35 - o), Z, (math.tau * r * math.sin(a) / n * 0.84, 13, 58), W.BLUE if k == 1 else BODY)


def star(w, c, d, size, turn):
    """A splinter of the sponge's skeleton: three glass arms, and one that points out."""
    x, y = W.tangent_pair(d)
    for j in range(3):
        a = turn + math.tau * j / 3
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "star"
        w.rod([c + o * 12, c + o * size + d * size * 0.12], 12, 12, 46, W.BLUE, normal=d, taper=lambda t: 1 - 0.6 * t)


def build(w):
    C = cells()
    for i, d in C:
        collar(w, i, d)
    pores = wall(w, C)
    door(w)
    for i, d in enumerate(W.fibonacci(60)):
        if d @ Z < DOOR - 0.06 and all(d @ q < math.cos(0.12) for q in pores):
            star(w, d * 1128, d, 92, i * 1.1)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, Z, 240)
    for k, p in enumerate(e.places(40, 30, 105, low=440)):                   # crumbs
        w.part = "crumb"
        n = W.unit(rng.normal(size=3))
        w.plate(p, n, W.tangent_pair(n)[0], (26, 22, 26), (WHIP, COLLAR)[k % 2])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 985), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "collar", "whip", "body", "web", "door", "pore")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 985, -Z * 200, 106),
    "in": eye(Z * 700 + X * 260 + UP * 120, -X * 500 - Z * 260, 100),
    "whips": eye(-X * 560 + UP * 250 + Z * 330, X * 500 - UP * 420 - Z * 200, 100),
    "back": eye(-Z * 640 - UP * 160, Z * 700 + UP * 200, 104),
}
PARTS = {"nucleus": "Anyminutenow", "membrane": "Bodyworks", "cytoplasm": ("Bubbles", "streams"), "sky": "Curlytails"}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "VenusBasket", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Paramecium", "Charge", 5), ("Krill", "Time", 5), ("Seahorse", "Space", 3), ("SeaSpider", "Mass", 3))]
HIVES = []
