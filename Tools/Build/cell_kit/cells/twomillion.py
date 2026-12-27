"""Bone marrow at work: a nurse cell with the core in it, holding out a ring of young red cells on its arms, beside the vessel they are leaving by.

They come to the nurse large and round. They fill with red, spit out their own middles, cave in, and squeeze through the wall one at a time.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "twomillion"
SEED = 1399
NAME = "Two Million a Second"
DESCRIPTION = "This is going on in your bones at the moment. The one in the middle is a nurse, and the core is hers. She has a child in every hand. They come to her round and pale, and she feeds them iron until they are red all through. Then each one spits out its own middle, which she eats, and that is why a red cell has a dent in it. After that it goes through the wall to work and never comes home. She lets go of two million of them every second. Fly round the ring of them from youngest to oldest, then squeeze out through the wall and go along with the traffic."
ORIGIN = {
    "maker": "a nurse cell in the marrow, and the children she is bringing up",
    "today": "the young cells hang on her arms and the grown ones hang in the vessel, all standing still",
    "needs": "a cell that hands a body on from arm to arm, a little more grown each time, and lets it go into a stream",
}
RED, NURSE, WALL = W.TEAMS
UP = W.unit([0.10, 1.0, 0.05])
Z = np.array([0.30, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
RING = 13                                                                    # children in the ring, youngest first


def seat(i):
    """Where the i-th child is held: a ring that leans toward the pilot, a little up and down."""
    f = math.tau * i / RING + 2.2
    return (X * math.cos(f) + (UP * 0.86 + Z * 0.52) * math.sin(f)) * 815 + Z * 110 + UP * (24 * math.sin(3 * f) + 60)


def disc(w, c, n, R, part="red", dom=RED):
    """A grown red cell: a rolled rim, and a face on either side that dips to the middle."""
    x, y = W.tangent_pair(n)
    w.part = part
    for a in (0, 1):
        m = 14
        for j in range(m):
            f = math.tau * (j + 0.5 * a) / m
            o = x * math.cos(f) + y * math.sin(f)
            lean = (0.0, 1.0)[a]
            if a == 0:
                w.plate(c + o * R, o, n, (math.tau * R / m * 0.9, 12, R * 0.46), dom)
            else:
                for s in (-1, 1):
                    if j % 2 == 0:
                        w.plate(c + o * R * 0.68 + n * s * R * 0.24, W.unit(n * s - o * 0.35), o, (math.tau * R * 0.68 / m * 1.7, 10, R * 0.42), dom)
    for s in (-1, 1):
        w.plate(c + n * s * R * 0.12, n, x, (R * 0.62, 9, R * 0.62), W.BLUE)


def child(w, i, c, d):
    """A young cell at step i of the ring: pale and large, then red, then caught with its middle half out, then a disc."""
    x, y = W.tangent_pair(d)
    t = i / (RING - 1)
    if t < 0.36:
        ball(w, c, ((d, 1), (x, 1), (y, 1)), 126 - 40 * t, 46, "young", W.BLUE, lambda q: True, 12)
        for k, q in enumerate(W.fibonacci(14)):                              # the first of the red, in patches
            if k < 5 + 26 * t:
                w.part = "young"
                w.plate(c + q * (143 - 40 * t), q, W.tangent_pair(q)[0], (42, 10, 42), RED)
    elif t < 0.80:
        R = 106 - 14 * t
        ball(w, c, ((d, 1), (x, 1), (y, 1)), R, 40, "red", RED, lambda q: False, 12)
        if t > 0.55:                                                         # out comes the middle
            o = W.unit(UP * 0.5 + d + Z * 0.4)
            ball(w, c + o * (R + 34 + 70 * (t - 0.55)), ((o, 1), (W.tangent_pair(o)[0], 1), (W.tangent_pair(o)[1], 1)), 50, 26, "middle", NURSE, lambda q: q[0] < -0.5, 11)
    else:
        disc(w, c, W.unit(d + Z * 0.8), 104)


def nurse(w):
    """Her body: a loose coat round the core, an arm to every child, and a hand spread on it."""
    for k, d in enumerate(W.fibonacci(150)):
        lump = 478 + 26 * math.sin(4 * d[0] + 1) * math.sin(5 * d[1])
        if d @ Z > 0.55 or k % 7 == 0:
            continue
        w.part = "coat"
        w.plate(d * lump, d, W.tangent_pair(d)[0], (74, 13, 74), W.BLUE if k % 5 == 0 else NURSE)
    for i in range(RING):
        c = seat(i)
        d = W.unit(c)
        side = np.cross(d, Z)
        end = c - d * 170
        limb(w, bend([d * 486, d * 570 + side * 34 * (-1) ** i, end]), (46, 27, 22, 30), 7, 34, 11, "arm", NURSE, band=4)
        x, y = W.tangent_pair(d)
        for j in range(3):                                                   # fingers round it
            a = math.tau * j / 3 + i
            o = x * math.cos(a) + y * math.sin(a)
            limb(w, bend([end + o * 20, c - d * 128 + o * 100, c - d * 60 + o * 146]), (17, 14, 9), 4, 34, 11, "finger", NURSE, band=0)


def road(t):
    """The vessel: it comes up from below on the left, goes behind, and passes under the ring's far side."""
    f = -2.5 + 4.6 * t
    return W.unit(np.cos(f) * X * 1.0 - math.sin(f) * Z * 0.72 - UP * (0.62 - 0.30 * math.sin(math.pi * t))) * 935


def vessel(w):
    L = W.resample(np.array([road(t) for t in np.linspace(0, 1, 120)]), 46)
    R = 142
    doors = {int(len(L) * f): a for f, a in ((0.18, 0.2), (0.40, 5.8), (0.62, 0.1), (0.82, 0.4))}
    for i in range(len(L) - 1):
        c, g = (L[i] + L[i + 1]) / 2, W.unit(L[i + 1] - L[i])
        x = W.unit(-c + g * float(c @ g))
        y = np.cross(g, x)
        m = 18
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = x * math.cos(a) + y * math.sin(a)
            p = c + o * R
            if np.linalg.norm(p) > 1150 or any(abs(i - k) < 2.4 and abs((a - at + math.pi) % math.tau - math.pi) < 0.62 for k, at in doors.items()):
                continue
            if (i // 3 + j // 3) % 5 == 0:                                   # it is a leaky wall
                continue
            w.part = "vessel"
            w.plate(p, o, g, (math.tau * R / m * 0.88, 13, 42), W.BLUE if i % 6 == 0 else WALL)
    for k, a in doors.items():                                               # somebody going through each door
        c, g = L[k], W.unit(L[k + 1] - L[k - 1])
        x = W.unit(-c + g * float(c @ g))
        o = x * math.cos(a) + np.cross(g, x) * math.sin(a)
        disc(w, c + o * (R + 12), g, 78)
    for k, t in enumerate(np.linspace(0.05, 0.97, 11)):                      # and the traffic
        i = int(t * (len(L) - 2))
        g = W.unit(L[i + 1] - L[i])
        x, y = W.tangent_pair(g)
        disc(w, L[i] + x * 26 * math.sin(k * 2.0) + y * 26 * math.cos(k * 2.7), W.unit(g + x * math.sin(k * 1.9) + y * math.cos(k)), 74)


def giant(w):
    """The other one who works here: a great lumpy cell that feeds ribbons through the wall and lets the traffic tear them up."""
    c = W.unit(X * 0.80 + UP * 0.62 - Z * 0.42) * 860
    d = W.unit(c)
    for k, (o, r) in enumerate((((0, 0, 0), 150), ((120, 70, 20), 104), ((-110, 86, 10), 112), ((10, -120, 40), 108), ((96, -76, -20), 92), ((-96, -70, 16), 96))):
        x, y = W.tangent_pair(d)
        p = c + x * o[0] + y * o[1] - d * o[2]
        ball(w, p, ((d, 0.86), (x, 1), (y, 1)), r, 50, "giant", WALL, lambda q, k=k: k == 0, 13)
    for m in range(4):
        q = road(0.62 + 0.09 * m)
        side = W.unit(np.cross(d, q)) * (60 * (m - 1.5))
        P = bend([c * 0.98 + side, (c + q) / 2 * 1.12 + side * 1.6, q * 0.99 + W.unit(-q) * 190])
        limb(w, P, (30, 20, 24, 14), 5, 34, 10, "ribbon", WALL, band=3)
        for j in range(4):
            w.part = "scrap"
            n = W.unit(q + side * 0.01 * j)
            w.plate(P[-1] + side * 0.4 * (j - 1.5) - UP * 34 * j, n, UP, (34, 10, 30), WALL)


def build(w):
    nurse(w)
    for i in range(RING):
        child(w, i, seat(i), W.unit(seat(i)))
    vessel(w)
    giant(w)
    rng = np.random.default_rng(SEED)
    for m in range(7):                                                       # the bone they are all inside, in a few curved struts
        a = W.unit(rng.normal(size=3))
        b = W.tangent_pair(a)[0]
        P = [W.unit(a * math.cos(s) + b * math.sin(s)) * 1105 for s in np.linspace(0, 1.5, 24)]
        if any(p @ Z > 830 for p in P):
            continue
        limb(w, P, (50, 26, 24, 46), 8, 40, 13, "bone", W.BLUE, band=0)
    e = setting.Empty(w, Z, 280)
    for k, p in enumerate(e.places(36, 40, 110, low=440)):                   # iron
        w.part = "iron"
        n = W.unit(rng.normal(size=3))
        w.plate(p, n, W.tangent_pair(n)[0], (24, 24, 24), RED)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "red", "young", "middle", "arm", "finger", "coat", "giant", "vessel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1150 + UP * 60, UP * 10, 112),
    "ring": eye(Z * 760 + X * 620 + UP * 300, X * 300 + UP * 330, 100),
    "wall": eye(-X * 900 + Z * 560 - UP * 240, road(0.25), 100),
    "back": eye(-Z * 1040 + UP * 420 - X * 200, -UP * 200, 106),
}
PARTS = {"nucleus": "Clawmachine", "membrane": "Bloodstream", "cytoplasm": ("Dig", "streams"), "sky": "Laboratory"}
FLORA = [
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "JugVine", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.3},
    {"species": "RockJasmine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Pelican", "Mass", 3), ("Kangaroo", "Space", 3), ("Phage", "Charge", 5), ("Minnow", "Time", 5))]
HIVES = []
