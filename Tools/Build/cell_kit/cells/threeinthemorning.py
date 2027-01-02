"""A smoke alarm at three in the morning: a round slotted case, a square battery nearly flat, the brass horn that chirps, and the chamber that sniffs the air.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "threeinthemorning"
SEED = 2127
NAME = "It Only Does It at Three in the Morning"
DESCRIPTION = "Chirp. There is no fire. There has never been a fire, there was some toast once, in the spring. It has been up here on the ceiling for nine years with its little red light, awake, so that you did not have to be, and all it wants is a battery. The core is the button in the middle that you are trying to reach with a broom. Fly in through the slots, where the smoke would go. There is a cage inside that smells the air, all day, a mouthful at a time. There is a brass dish that can wake a street. There is a gold box, a big one, with two studs on the top, and it is nearly empty, and it is spending the last of itself on telling you. It waits just long enough for you to get back into bed. Chirp."
ORIGIN = {
    "maker": "somebody who was trying to make a thing that smelled poison, and lit a cigarette because it did not work",
    "today": "three o'clock, and it is raining, and nobody can find the steps",
    "needs": "a round lid with slots to slip in by, and a noise with rings coming off it",
}
CASE, HORN, POWER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Z = W.unit([-0.34, -0.42, 0.84])                                             # out of the ceiling, down at whoever has the broom
Y = W.unit(UP - Z * float(UP @ Z))
X = np.cross(Y, Z)


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1145):
    return lo < np.linalg.norm(p) < hi


def ring(w, c, r, z, size, normal, part, colour, every=0, gap=lambda f: False, m=None):
    m = m or int(math.tau * r / size[0])
    for j in range(m):
        f = math.tau * j / m
        if gap(f):
            continue
        d = X * math.cos(f) + Y * math.sin(f)
        p = c + d * r + Z * z
        if ok(p):
            w.part = part
            w.plate(p, d * normal[0] + Z * normal[1], np.cross(Z, d), (size[1], size[2], math.tau * r / m * 0.92), W.BLUE if every and j % every == 0 else colour)


def case(w):
    """The lid: rings stepping in to the middle, held apart by fins, so the air can get in all round and light cannot."""
    o = np.zeros(3)
    for k, (r, z, n) in enumerate(((1010, -300, (1, 0)), (1010, -222, (1, 0.1)), (985, -40, (0.8, 0.6)), (930, 40, (0.6, 0.8)), (800, 150, (0.4, 1)), (725, 190, (0.3, 1)), (590, 285, (0.3, 1)), (515, 318, (0.2, 1)))):
        ring(w, o, r, z, (66, 74, 14), n, "lid", CASE, 11)
    for j in range(44):                                                      # the fins between the rings
        f = math.tau * j / 44
        d = X * math.cos(f) + Y * math.sin(f)
        for r, z in ((1000, -130), (866, 98), (658, 240)):
            p = d * r + Z * z
            if (r < 700 and j % 2) or not ok(p):
                continue
            w.part = "fin"
            w.plate(p, np.cross(Z, d) + d * 0.5, Z if r > 990 else d, (54, 13, 84), CASE)
    for i in range(-7, 8):                                                   # the ceiling plate behind, with the rows of holes
        for j in range(-7, 8):
            r = math.hypot(i, j) * 112
            if 560 < r < 940:
                p = at(i * 112, j * 112, -470)
                if ok(p):
                    w.part = "plate"
                    w.plate(p, Z, Y, (88, 12, 88), W.BLUE if (i + j) % 4 == 0 else CASE)


def horn(w):
    """The brass dish and its noise: a bowl with a disc in it, and four rings coming away."""
    c = at(-520, 330, -190)
    for k, (r, z) in enumerate(((60, 0), (120, 8), (182, 34), (238, 82), (276, 146))):
        ring(w, c, r, z, (54, 66, 16), (-0.18 * k, 1), "horn", HORN, 0)
    for k in range(4):
        q = c + W.unit(at(-0.62, 0.42, 0.66)) * (330 + 118 * k)
        n = W.unit(at(-0.62, 0.42, 0.66))
        a, b = W.tangent_pair(n)
        r = 170 + 74 * k
        m = 16 + 5 * k
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            p = q + d * r
            if ok(p) and j % 4:
                w.part = "chirp"
                w.plate(p, n, d, (math.tau * r / m * 0.86, 20, 34), HORN)


def nose(w):
    """The cage that smells the air: a round pen of upright bars with a floor in it."""
    c = at(480, 440, -230)
    for j in range(22):
        f = math.tau * j / 22
        d = X * math.cos(f) + Y * math.sin(f)
        for z in (-80, 0, 80, 160):
            p = c + d * 232 + Z * z
            if ok(p):
                w.part = "cage"
                w.plate(p, d, Z, (34, 18, 74), HORN)
    for r in (232, 160, 88):
        ring(w, c, r, 212, (54, 40, 16), (0, 1), "cage", HORN)
        ring(w, c, r, -132, (54, 40, 16), (0, 1), "cage", W.BLUE)
    rng = np.random.default_rng(SEED)                                        # what it has smelled lately: toast
    for i in range(40):
        p = c + at(*(rng.uniform(-150, 150, 3) + (0, 0, 40)))
        if ok(p):
            w.part = "toast"
            w.plate(p, rng.normal(size=3), rng.normal(size=3), (24, 18, 28), POWER)


def battery(w):
    """The gold box, with its two studs, one round and one like a crown, and a wire from each."""
    c = at(60, -720, -120)
    hx, hy, hz = 330, 178, 150
    for s in (-1, 1):
        for i in range(-4, 5):
            for j in range(-2, 3):
                p = c + at(i * 73, j * 73, s * hz)
                if ok(p):
                    w.part = "battery"
                    w.plate(p, Z * s, X, (68, 15, 68), W.BLUE if i == 3 else POWER)
            for k in range(-1, 3):
                p = c + at(i * 73, s * hy, k * 73 - 36)
                if ok(p):
                    w.part = "battery"
                    w.plate(p, Y * s, X, (68, 15, 68), W.BLUE if i == 3 else POWER)
        for j in range(-2, 3):
            for k in range(-1, 3):
                p = c + at(s * hx, j * 73, k * 73 - 36)
                if ok(p):
                    w.part = "battery"
                    w.plate(p, X * s, Y, (68, 15, 68), POWER)
    for s in (-1, 1):
        q = c + at(hx + 40, 86 * s, 0)
        m = 6 if s > 0 else 9
        for j in range(m):
            f = math.tau * j / m
            d = Y * math.cos(f) + Z * math.sin(f)
            p = q + d * 52
            if ok(p):
                w.part = "stud"
                w.plate(p, d, X, (math.tau * 52 / m * 0.9, 16, 62), HORN)
        path = [q + X * 50]                                                  # the wire, up and round the edge
        for i in range(1, 15):
            t = i / 14
            f = -0.72 + (1.35 + 0.16 * s) * t
            path.append((X * math.cos(f) + Y * math.sin(f)) * (800 + 34 * s) + Z * (-120 - 60 * s * t))
        w.part = "wire"
        w.rod([p for p in path if ok(p, 470, 1120)], 28, 28, 62, HORN if s > 0 else POWER)


def build(w):
    battery(w)
    horn(w)
    nose(w)
    case(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "toast", "stud", "battery", "horn", "chirp", "cage", "wire", "fin", "lid", "plate")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, -160, 1130), at(0, 0, 0), 112, Y),
    "inside": eye(at(-40, -120, -1060), at(0, 0, 0), 112, Y),
    "battery": eye(at(700, -560, 560), at(0, -500, -100), 100, Y),
    "side": eye(at(-1060, -80, 160), at(0, 60, -60), 108, Y),
}
PARTS = {"nucleus": "Threeofus", "membrane": "Stillgoinground", "cytoplasm": ("Filament", "layers"), "sky": "Veryloud"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Gecko", "Time", 3), ("Firefly", "Charge", 4), ("Hedgehog", "Mass", 2))]
HIVES = []
