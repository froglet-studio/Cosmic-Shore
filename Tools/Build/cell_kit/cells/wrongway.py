"""Inside a windpipe, with one side taken away: a carpet of beating hairs, a raft of slime they carry up, and the core for a crumb.

Every hair beats a moment after the one below it, so the beat goes up the pipe in waves, and the slime rides the waves with everything that got stuck
in it. It goes one way only.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "wrongway"
SEED = 1373
NAME = "Down the Wrong Way"
DESCRIPTION = "Somebody laughed while they were eating toast. The core is the crumb, and it should not be in here. The walls of a windpipe are covered in hairs, and the hairs are covered in slime, and the hairs all beat upward, one just after another, twelve times a second for your whole life. So the slime climbs, and takes with it the dust, and the pollen, and whatever that is. It works for nearly everything. For a crumb they send for the cough. Come in by the open side, ride up the waves between the hairs and the slime, and get out before it arrives."
ORIGIN = {
    "maker": "a wall of small hairs that agree on when",
    "today": "a wall is something to fly along, and does nothing",
    "needs": "a wall that carries things: hairs that beat in waves and hand a pilot or a crystal along from one to the next",
}
HAIR, WALL, SLIME = W.TEAMS
UP = W.unit([0.22, 1.0, -0.10])                                              # toward the throat
Z = np.array([0.24, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))                                           # the side taken away, toward the pilot
X = np.cross(UP, Z)
CUT = 0.98
TALL = 690


def out(f):
    return Z * math.cos(f) + X * math.sin(f)


def beat(f, y):
    """Where in its beat a hair is: the wave leans as it climbs."""
    return y / 88.0 - 1.6 * f


def build(w):
    rows, many = 25, 68
    for i in range(rows):                                                    # the wall, tile by tile, with a bulging cup here and there
        y = -TALL + 2 * TALL * (i + 0.5) / rows
        for j in range(many):
            f = CUT + (math.tau - 2 * CUT) * (j + 0.5 + 0.22 * (-1) ** i) / many
            edge = j in (0, many - 1)
            cup = (i * 7 + j * 3) % 29 == 0
            w.part = "wall"
            w.plate(out(f) * 936 + UP * y, out(f), UP, (936 * (math.tau - 2 * CUT) / many * 0.90, 12, 2 * TALL / rows * 0.90), W.BLUE if edge or i % 8 == 4 else WALL)
            if cup and not edge:                                             # a cup, which makes the slime
                c = out(f) * 868 + UP * y
                for m in range(8):
                    a = math.tau * m / 8
                    g = np.cross(UP, out(f)) * math.cos(a) + UP * math.sin(a)
                    w.part = "cup"
                    w.plate(c + g * 30, W.unit(g - out(f) * 0.3), out(f), (22, 11, 74), SLIME)
    for i in range(21):                                                      # the hairs
        y = -TALL + 40 + (2 * TALL - 80) * i / 20
        for j in range(54):
            f = CUT + 0.03 + (math.tau - 2 * CUT - 0.06) * (j + 0.5 * (i % 2)) / 53.5
            b = beat(f, y)
            lean, long = 0.95 * math.sin(b), 172 + 26 * math.cos(b)
            foot = out(f) * 918 + UP * y
            P = [foot - out(f) * long * t * math.cos(lean * t) + UP * long * t * math.sin(lean * t) for t in np.linspace(0, 1, 7)]
            w.part = "hair"
            w.rod(P, 15, 12, 40, W.BLUE if math.sin(b) > 0.93 else HAIR, normal=np.cross(UP, out(f)), taper=lambda t: 1.25 - 0.55 * t)
    for i in range(24):                                                      # the slime, lying on the tips, torn into rafts
        y = -TALL + 20 + (2 * TALL - 40) * i / 23
        for j in range(52):
            f = CUT + 0.05 + (math.tau - 2 * CUT - 0.10) * (j + 0.5 * (i % 2)) / 51.5
            raft = math.sin(2.1 * f + 0.0065 * y) + 0.55 * math.sin(3.7 * f - 0.010 * y + 1)
            if raft < 0.28:
                continue
            r = 690 - 26 * math.cos(beat(f, y))
            w.part = "slime"
            w.plate(out(f) * r + UP * y, W.unit(out(f) + UP * 0.30 * math.sin(beat(f, y))), UP, (690 * (math.tau - 2 * CUT) / 52 * 0.92, 10, 53), W.BLUE if raft < 0.40 else SLIME)
    rng = np.random.default_rng(SEED)
    k = 0
    for f, y, what in ((1.7, -430, 0), (2.5, 160, 1), (3.3, -120, 2), (4.0, 420, 0), (4.6, -330, 1), (2.2, 520, 2), (3.7, -520, 1), (5.0, 180, 0), (2.9, 610, 1)):
        c = out(f) * 588 + UP * y                                            # what is stuck in it
        if np.linalg.norm(c) < 500:
            c = W.unit(c) * 520
        k += 1
        if what == 0:                                                        # pollen, all spikes
            ball(w, c, ((UP, 1), (X, 1), (Z, 1)), 46, 30, "pollen", WALL, lambda q: False, 13)
            for q in W.fibonacci(18):
                w.part = "spike"
                w.rod([c + q * 54, c + q * 84], 13, 13, 26, WALL, taper=lambda t: 1.2 - 0.8 * t)
        elif what == 1:                                                      # soot, all corners
            for m in range(16):
                d = W.unit(rng.normal(size=3))
                w.part = "soot"
                w.plate(c + W.unit(rng.normal(size=3)) * 34 * rng.random() ** 0.4, d, W.tangent_pair(d)[0], (26, 26, 26), W.BLUE)
        else:                                                                # fluff, off somebody's jumper
            a, b = rng.normal(size=3), rng.normal(size=3)
            w.part = "fluff"
            w.rod([c + 62 * np.array([math.sin(5 * t + a[0]), math.sin(7 * t + a[1]), math.cos(6 * t + a[2])]) for t in np.linspace(0, 2.2, 40)], 10, 8, 24, HAIR)
    for m in range(5):                                                       # the hoops of gristle that hold the pipe open
        y = -560 + 280 * m
        w.part = "hoop"
        w.rod([out(f) * 992 + UP * y for f in np.linspace(CUT + 0.04, math.tau - CUT - 0.04, 90)], 74, 26, 52, W.BLUE, normal=lambda p: W.unit(p - UP * float(p @ UP)))
    e = setting.Empty(w, Z, 260)
    for k, p in enumerate(e.places(30, 40, 120)):                            # smaller crumbs, and dust that has not landed
        d = W.unit(rng.normal(size=3))
        w.part = "crumb"
        for m in range(3):
            w.plate(p + W.unit(rng.normal(size=3)) * 14, W.unit(rng.normal(size=3)), d, (26, 20, 24), SLIME if k % 2 else WALL)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hair", "slime", "cup", "pollen", "spike", "wall", "hoop", "fluff", "soot", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "open": eye(Z * 1140, UP * 0, 112),
    "up": eye(Z * 700 - UP * 820, UP * 160 - Z * 200, 106),
    "waves": eye(Z * 420 + X * 560 + UP * 60, out(4.2) * 860 + UP * 40, 100),
    "above": eye(UP * 1060 + Z * 420, -UP * 100, 106, -Z),
}
PARTS = {"nucleus": "Satonawall", "membrane": "Upforthewedding", "cytoplasm": ("Crumbs", "streams"), "sky": "Inthecurl"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BeardLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Radiolarian", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Samara", "Space", 5), ("Phage", "Charge", 4), ("Tumbleweed", "Mass", 3), ("Spore", "Time", 4))]
HIVES = []
