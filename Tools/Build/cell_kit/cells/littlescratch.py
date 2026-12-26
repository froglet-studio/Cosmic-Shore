"""A syringe from the inside: a clear barrel with its marks, a rubber plunger coming down it, the thin needle at the far end and one drop on the tip.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "littlescratch"
SEED = 2129
NAME = "You Will Feel a Little Scratch"
DESCRIPTION = "Which arm do you write with? Give me the other one. The core is a very small amount of something that is going to be extremely good for you, floating in the middle of a clear barrel with the numbers up the side, and behind it there is a rubber wall, and the wall is on its way. In front the barrel comes down to a shoulder, and the shoulder comes down to a neck, and the neck goes on for a long time and gets very thin. There is one gold drop on the end. That is just to get the air out. Fly in between the marks and out along the needle, that is how the rest of it is going. Look at the poster. There is a dog on the poster. Do you have a dog? You will feel a little scratch. What is it called? All done. Hold that there."
ORIGIN = {
    "maker": "a man who made fountains, and somebody else who saw what it was really for",
    "today": "a hall with forty chairs in it, and a sticker for everybody",
    "needs": "a clear pipe with a wall coming down one end and hardly any way out at the other",
}
GLASS, PLUNGER, MARK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.86, -0.46, 0.22])                                              # which way it is going
U = W.unit(UP - A * float(UP @ A))
V = np.cross(A, U)


def ok(p, lo=446, hi=1160):
    return lo < np.linalg.norm(p) < hi


def out(f):
    return U * math.cos(f) + V * math.sin(f)


def ring(w, a, r, m, size, tilt, part, colour, every=0, skip=lambda j: False):
    for j in range(m):
        if skip(j):
            continue
        f = math.tau * j / m
        p = A * a + out(f) * r
        if ok(p):
            w.part = part
            w.plate(p, W.unit(out(f) * math.cos(tilt) + A * math.sin(tilt)), A * math.cos(tilt) - out(f) * math.sin(tilt), (math.tau * r / m * 0.92, size[0], size[1]), W.BLUE if every and j % every == 0 else colour)


def barrel(w):
    """The clear barrel: long staves with gaps between, tied by hoops, and the flange that two fingers hold."""
    for i in range(-9, 3):
        a = i * 84.0
        hoop = i % 4 == 0
        ring(w, a, 500, 40, (8, 77), 0, "glass", GLASS, 10, lambda j: not hoop and j % 4 in (1, 2))
    for k, r in enumerate((530, 600)):
        ring(w, -800, r, 44, (13, 66), math.pi / 2, "flange", GLASS, 0, lambda j: k == 1 and 7 < j % 22 < 15)
    for i in range(1, 7):                                                    # the shoulder and the neck
        t = i / 6
        r = 500 - 400 * t ** 1.6
        ring(w, 200 + 420 * t ** 0.8, r, max(9, int(math.tau * r / 80)), (9, 76), 0.12 + 0.9 * t, "shoulder", GLASS, 7)


def marks(w):
    """The numbers up the side: a long mark every fifth, on both sides, standing just off the glass."""
    for s in (0, math.pi):
        for i in range(-22, 7):
            a = i * 31.0
            n = 5 if i % 5 == 0 else 2
            for j in range(n):
                f = 0.95 + s + 0.112 * j
                p = A * a + out(f) * 552
                if ok(p):
                    w.part = "mark"
                    w.plate(p, out(f), A, (57, 20, 19), MARK)


def plunger(w):
    """The rubber wall with its two lips, and the long cross-shaped stick behind it, with a round place for a thumb."""
    ring(w, -628, 452, 36, (24, 70), 0, "plunger", PLUNGER)
    ring(w, -712, 452, 36, (24, 70), 0, "plunger", PLUNGER)
    for r in range(1, 6):
        ring(w, -606 + 0.00045 * (76.0 * r) ** 2 * 0 + (5 - r) * 26 - 40, 76.0 * r, max(6, int(math.tau * r * 76 / 72)), (20, 72), math.pi / 2 - 0.30, "plunger", PLUNGER, 5 if r % 2 else 0)
    for k in range(4):
        d = out(math.pi / 4 + math.pi / 2 * k)
        for i in range(5):
            for r in (40, 110, 180):
                p = A * (-790 - 66 * i) + d * r
                if ok(p):
                    w.part = "stick"
                    w.plate(p, np.cross(A, d), A, (64, 18, 60), PLUNGER)
    for r in range(1, 4):
        ring(w, -1105, 74.0 * r, max(6, int(math.tau * r * 74 / 70)), (22, 68), math.pi / 2, "stick", PLUNGER)


def needle(w):
    """The needle, cut off at a slant, and one drop to get the air out."""
    for i in range(10):
        a = 660 + 44 * i
        r = 104 if i < 3 else 40
        ring(w, a, r, 9 if i < 3 else 6, (16, 41), 0, "hub" if i < 3 else "needle", PLUNGER)
    for i in range(3):
        p = A * (1078 + 26 * i) + out(math.pi) * (20 + 6 * i)
        if ok(p):
            w.part = "needle"
            w.plate(p, out(math.pi), A, (52 - 14 * i, 14, 24), PLUNGER)
    c = A * 1010 + out(math.pi) * 215                                        # the drop, just let go
    for i, d in enumerate(W.fibonacci(44)):
        k = max(0.0, float(d @ out(0)))
        p = c + d * 82 + out(0) * 78 * k ** 3 - (d - out(0) * float(d @ out(0))) * 60 * k ** 2
        if ok(p):
            w.part = "drop"
            w.plate(p, d, W.tangent_pair(d)[0], (36, 18, 36), MARK)


def wash(w):
    """What is in the barrel, on its way past: threads of it, bending round the core."""
    rng = np.random.default_rng(SEED)
    for k in range(12):
        f = math.tau * k / 12 + 0.13
        for i in range(9):
            a = -520 + 84 * i + rng.uniform(-14, 14)
            p = A * a + out(f + 0.0011 * a) * 462
            if np.linalg.norm(p) > 474:
                w.part = "wash"
                w.plate(p, out(f), A + np.cross(A, out(f)) * 0.45, (20, 14, 72), MARK if k % 2 else W.BLUE)


def build(w):
    needle(w)
    marks(w)
    wash(w)
    plunger(w)
    barrel(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "drop", "needle", "hub", "mark", "wash", "plunger", "stick", "shoulder", "glass", "flange")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(V * 1040 + U * 420 + A * 180, A * 60, 112),
    "needle": eye(A * 760 + V * 760 + U * 330, A * 900 - U * 60, 96),
    "wall": eye(A * 330 + V * 330 + U * 330, A * -700, 108),
    "far": eye(A * -500 - V * 960 + U * 300, A * 60, 108),
}
PARTS = {"nucleus": "Shattered", "membrane": "Cilia", "cytoplasm": ("Rain", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Koi", "Time", 3), ("Starling", "Space", 4), ("Crab", "Charge", 3))]
HIVES = []
