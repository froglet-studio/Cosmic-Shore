"""A flea on its way through a cat: a body as thin as a coin, plated like a ship, with the core inside, pushing between hairs as thick as trees.

Everything on it points backwards. It can go forward through fur at a run, and nothing can pull it out the way it came.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "wasthecat"
SEED = 1487
NAME = "It Was the Cat"
DESCRIPTION = "It wasn't the dog, whatever anybody says. This one has lived on the cat since Tuesday and has no plans to move. It is as thin as a coin so that it can run between the hairs, and every spine on it points backwards, so you can't comb it out. The knees are the clever bit. There is a lump of rubber in each hip, squashed flat and held with a catch, and when the catch goes it leaves faster than a rocket and has no idea where it will land. Fly up through the fur and round the big back legs, but not directly behind them."
ORIGIN = {
    "maker": "a flea, a cat, and nobody owning up",
    "today": "it is wound up to jump, and the catch has not gone",
    "needs": "a creature that stores a push for a long time and spends it in one go",
}
FUR, HULL, LEGS = W.TEAMS
UP = W.unit([0.12, 1.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
X = W.unit(np.cross(UP, Z))                                                  # it is going towards +X


def at(x, y, z):
    return X * x + UP * y + Z * z


def hull(w):
    """Hoops from head to tail, each lapped over the one behind it, tall and narrow, with the near side opened to show the core."""
    n = 15
    for i in range(n):
        t = i / (n - 1)
        x = 640 - 1330 * t
        tall = 640 * math.sin(math.pi * (0.10 + 0.84 * t) ** 0.80) ** 0.62
        thin = 500 * math.sin(math.pi * (0.08 + 0.86 * t)) ** 0.42
        lift = 40 * math.sin(math.pi * t) + 60 * (t - 0.5)
        m = max(8, int(math.pi * (tall + thin) / 74))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = UP * math.cos(a) * tall + Z * math.sin(a) * thin
            c = at(x, lift, 0) + o
            if math.sin(a) > 0.52 and 3 <= i <= 10:                          # the window
                continue
            nrm = W.unit(UP * math.cos(a) / tall + Z * math.sin(a) / thin)
            if not 446 < np.linalg.norm(c) < 1110:
                continue
            edge = math.sin(a) > 0.36 and 3 <= i <= 10
            w.part = "hull"
            w.plate(c, W.unit(nrm + X * 0.24), X, (math.pi * (tall + thin) / m * 0.88, 14, 98), W.BLUE if edge else HULL)
            if i in (4, 7, 9, 11) and j % 2 == 0 and not edge:               # a fringe of spines at the back of every other hoop
                r = W.unit(nrm - X * 1.5)
                w.part = "spine"
                w.plate(c - X * 40 + nrm * 34 + r * 30, np.cross(r, W.unit(np.cross(nrm, X))), r, (11, 11, 96), W.BLUE)
    head = at(760, -70, 0)
    ball(w, head, ((X, 1.0), (UP, 1.15), (Z, 0.62)), 200, 96, "head", HULL, lambda q: q[0] < -0.55, 14, cut=lambda q: q[0] < -0.75)
    for s in (-1, 1):
        for k in range(3):
            w.part = "eye"
            w.ring(head + X * 60 + UP * 60 + Z * s * (134 - 2 * k), Z * s, 52 - 17 * k, 18, 14, 9 - 2 * k, W.BLUE if k != 1 else LEGS)
        for k in range(7):                                                   # the comb on its cheek, which is how you tell whose flea it is
            r = W.unit(-X - UP * 0.4)
            b = head + at(110 - 42 * k, -212 + 4 * k * k * 0.6, s * 66)
            w.part = "comb"
            w.plate(b + r * 24, Z, r, (22, 10, 84), LEGS)
    for q in (-1, 1):                                                        # what all the trouble is about
        limb(w, bend([head + at(90, -190, q * 22), head + at(110, -330, q * 22), head + at(80, -460, q * 12)]), (22, 16, 9), 5, 36, 10, "mouth", LEGS, band=3)


def legs(w):
    for s in (-1, 1):
        # the ones that do the jumping: a great thigh, a shin with bristles, five small bones and two hooks
        hip, knee = at(-170, -330, s * 330), at(-20 if s > 0 else -90, -60, s * 700)
        ankle, toe = at(-640, -330, s * 760), at(-520, -800, s * 520)
        limb(w, bend([hip, (hip + knee) / 2 + UP * 30, knee]), (92, 128, 118, 66), 9, 42, 14, "leg", LEGS, band=5)
        limb(w, bend([knee, (knee + ankle) / 2 + UP * 50, ankle]), (62, 58, 44, 36), 7, 42, 13, "leg", LEGS, band=5)
        limb(w, bend([ankle, at(-680, -560, s * 640), toe]), (34, 27, 22, 15), 6, 38, 11, "leg", LEGS, band=3)
        for k in range(8):
            p = knee + (ankle - knee) * (k + 1) / 9 + UP * 82
            r = W.unit(UP * 0.7 - X)
            w.part = "spine"
            w.plate(p + r * 34, Z, r, (12, 12, 104), W.BLUE)
        for h in (-1, 1):
            limb(w, bend([toe, toe + at(-40, -60, h * 30), toe + at(20, -120, h * 40)]), (11, 7), 4, 34, 8, "leg", W.BLUE, band=0)
        for k, (hx, kx, tx) in enumerate(((470, 560, 380), (180, 190, -60))):    # and the four that hold on
            a, b = at(hx, -430, s * 250), at(kx, -560, s * (560 - 40 * k))
            c, d = at(kx - 170, -760, s * (610 - 60 * k)), at(tx, -930, s * 420)
            limb(w, bend([a, b, c, d]), (56, 50, 34, 26, 16), 6, 42, 12, "leg", LEGS, band=4)


CLEAR = [(at(860, 60, 740), W.unit(at(-800, -150, -740))), (at(1110, -120, 160), W.unit(at(-610, 40, -160)))]    # ways in that no hair stands across


def fur(w):
    """Hairs, each with its cuffs of scale, all leaning the way the cat was last stroked."""
    rng = np.random.default_rng(SEED)
    kept = []
    for _ in range(4000):
        q = rng.uniform(-1, 1, 2) * 1080
        if len(kept) >= 26:
            break
        if abs(q[1]) < 640 and abs(q[0]) < 1000 or q[1] > 560 and abs(q[0]) < 420 or math.hypot(*q) > 1010 or any(math.hypot(*(q - k)) < 190 for k in kept):
            continue
        kept.append(q)
    for k, (x, z) in enumerate(kept):
        lean, r = rng.uniform(0.16, 0.34), rng.uniform(30, 58)
        P = []
        for y in np.linspace(-1100, 1100, 70):
            p = at(x - lean * y + 40 * math.sin(y / 300 + k), y, z + 60 * math.sin(y / 500 + 2 * k))
            if 470 < np.linalg.norm(p) < 1085 and min(np.linalg.norm(np.cross(p - c, g)) if 0 < (p - c) @ g < 1000 else 999 for c, g in CLEAR) > 260:
                P.append(p)
            elif len(P) > 8:
                break
            else:
                P = []
        if len(P) > 8:
            limb(w, P, (r, r * 1.04, r * 0.8), 7, 56, 13, "hair", FUR, band=3)


def build(w):
    legs(w)
    hull(w)
    fur(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, W.unit(Z + X * 0.4), 330)
    for k, p in enumerate(e.places(46, 40, 110, low=470)):                   # flakes of cat
        n = W.unit(rng.normal(size=3))
        w.part = "flake"
        w.plate(p, n, W.tangent_pair(n)[0], (44, 7, 34), W.BLUE if k % 3 else FUR)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "comb", "head", "leg", "mouth", "spine", "hull", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(860, 60, 740), at(60, -90, 0), 112),
    "face": eye(at(1110, -120, 160), at(500, -80, 0), 100),
    "legs": eye(at(-900, -330, 660), at(-100, -260, 200), 104),
    "above": eye(at(-560, 900, 380), at(160, 0, 0), 104),
}
PARTS = {"nucleus": "Sphinx", "membrane": "Plumage", "cytoplasm": ("Catflap", "even"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Teasel", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Grasshopper", "Charge", 4), ("Kangaroo", "Time", 3), ("Jerboa", "Space", 4))]
HIVES = []
