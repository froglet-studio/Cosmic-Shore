"""Each of them only watches the next one, and waits a little, or hurries a little.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allatonce"
SEED = 2702
NAME = "Nobody Is in Charge and They All Do It at Once"
DESCRIPTION = "On one river, on one side of it, the trees are full of small beetles with lamps in them. At dusk they flash as they like. Then each one that sees a flash a little before its own hurries up a little, and one that sees it a little after waits. That is the whole of the rule. In a quarter of an hour the bank is dark, and then the bank is light, and then it is dark, for a hundred yards, all together, and a man who saw it a hundred years ago wrote to say that it could not be so, and that it must have been his own eyelids."
SUBJECT = "Fireflies in a tree flashing in step, synchronisation of coupled oscillators."
ORIGIN = {
    "maker": "ten thousand beetles, each watching the next one",
    "today": "dark, and light, and dark",
    "needs": "a warm river, and nobody in charge",
}
TREE, WATER, LAMP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
RIVER = -590.0


def river(w):
    """The river, slow, with the lamps in it upside down."""
    for j in range(30):
        z = -870 + 60 * j
        for i in range(-8, 9):
            x = 62 * i + 60 * math.sin(z / 330) + (31 if j % 2 else 0)
            c = np.array([x, RIVER - 9 * math.sin(x / 90 + z / 70), z])
            if fits(c, 470, 1115) and (i * 3 + j * 5) % 7 != 0:
                w.part = "river"
                w.plate(c, UP + np.array([0.10 * math.cos(x / 90 + z / 70), 0, 0]), [0, 0, 1], (24 + 9 * ((i + j) % 3), 10, 52), WATER)
                if i > 1 and (i * 5 + j * 3) % 4 == 0:
                    w.part = "lamp in the water"
                    w.plate(c + UP * 20, UP, [0, 0, 1], (12, 11, 33), LAMP)


def line(w, pts, wide, high, step, part, dom):
    pts = [x for x in pts if fits(x)]
    if len(pts) > 1:
        w.part = part
        w.rod(pts, wide, high, step, dom)


def tree(w, foot, tall, k, lit):
    """A mangrove, up on its own knees, and every leaf with a beetle on it."""
    rng = np.random.default_rng(50 + k)
    lean = W.unit(UP + np.array([-0.16 if foot[0] > 0 else 0.16, 0, 0.12 * math.sin(k)]))
    knee = foot + lean * 170
    for i in range(6):                                                       # the roots, that stand in the water
        f = math.tau * i / 6 + k
        o = np.array([math.cos(f), 0, math.sin(f)])
        pts = [knee + o * 128 * u - UP * 170 * u ** 1.7 for u in np.linspace(0.05, 1, 12)]
        line(w, pts, 17, 15, 42, "roots", TREE)
    pts = [knee + lean * tall * u + np.array([22 * math.sin(4 * u + k), 0, 0]) for u in np.linspace(0, 1, 14)]
    line(w, pts, 36, 32, 50, "trunk", TREE)
    for b in range(9):                                                       # its branches, each with a clump at the end
        u = 0.36 + 0.64 * b / 8
        f = b * W.GOLDEN + k
        a = knee + lean * tall * u
        o = W.unit(np.array([math.cos(f), 0.42, math.sin(f)]))
        long = 175 * (1.15 - 0.5 * u)
        tip = a + o * long
        line(w, (a + o * 30, a + o * long * 0.5 + UP * 8, tip), 14, 13, 40, "branch", TREE)
        for i, q in enumerate(W.fibonacci(17)):
            x = tip + q * np.array([84, 52, 84]) * (0.7 + 0.45 * rng.random())
            if not fits(x):
                continue
            w.part = "leaf"
            w.plate(x, W.unit(q + UP * 0.8), W.unit(np.cross(q, UP) + 0.01), (24, 6, 47), TREE)
            if lit and i % 2 == 0:
                y = x + W.unit(q + UP * 0.4) * 27
                if fits(y):
                    w.part = "lamp"
                    w.plate(y, W.unit(q + 0.01), UP, (17, 17, 17), LAMP)
                    for v in range(2):
                        w.part = "shine"
                        w.plate(y + W.unit(q + 0.01) * 17, W.tangent_pair(W.unit(q + 0.01))[v], W.tangent_pair(W.unit(q + 0.01))[1 - v], (6, 6, 47), LAMP)


def banks(w):
    for k in range(7):                                                       # this side, where they are
        z = -720 + 235 * k
        tree(w, np.array([610.0 + 110 * math.sin(2.2 * k), RIVER + 20, z]), 420 + 90 * math.sin(1.7 * k), k, True)
    for k in range(5):                                                       # and that side, where there are none, and nobody knows why
        z = -560 + 270 * k
        tree(w, np.array([-690.0 - 70 * math.sin(1.9 * k), RIVER + 20, z]), 330 + 80 * math.cos(1.3 * k), 20 + k, False)


def rule(w):
    """The whole of the rule: one flashes, and the ring goes out from it, and the next one waits a little or hurries a little."""
    for k, (c, s) in enumerate((([330.0, 640.0, -560.0], 1.0), ([-60.0, 790.0, -420.0], 0.8), ([-400.0, 700.0, -300.0], 0.62))):
        c = np.array(c)
        n = W.unit(c)
        p, q = W.tangent_pair(n)
        for m in range(4):
            r = (44 + 38 * m) * s
            count = int(math.tau * r / 25)
            for i in range(count):
                f = math.tau * i / count
                o = p * math.cos(f) + q * math.sin(f)
                if fits(c + o * r):
                    w.part = "ring"
                    w.plate(c + o * r, n, np.cross(n, o), (13 - 2 * m, 13, 18), LAMP if m < 3 else W.BLUE)
        w.part = "beetle"
        w.plate(c, n, p, (30 * s, 24, 52 * s), W.BLUE)
        for e in (-1, 1):                                                    # wing cases up, lamp on
            w.plate(c + q * e * 26 * s + n * 15, W.unit(n + q * e), p, (22 * s, 9, 50 * s), WATER)


def boat(w):
    """Somebody has come to look, and has shipped the oars."""
    c = np.array([-90.0, RIVER + 42, -660.0])
    for j in range(-4, 5):
        half = 52 * math.sqrt(max(0.05, 1 - (j / 4.6) ** 2))
        for e in (-1, 1):
            x = c + np.array([half * e, 0, 47.0 * j])
            if fits(x):
                w.part = "boat"
                w.plate(x, [e, 0.35, 0.3 * j / 4 ], [-0.22 * e * j / 4, 0, 1], (52, 12, 45), WATER if j % 3 else W.BLUE)
        w.plate(c + np.array([0, -20, 47.0 * j]), UP, [0, 0, 1], (max(14, 1.5 * half), 10, 40), WATER)
    for i in range(3):
        w.part = "somebody"
        w.plate(c + UP * (34 + 34 * i), [0, 0, -1], UP, (52 - 6 * i, 34, 30), W.BLUE if i == 2 else WATER)
    w.plate(c + UP * 142, [0, 0, -1], UP, (36, 36, 36), W.BLUE)


def build(w):
    rule(w)
    boat(w)
    banks(w)
    river(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beetle", "ring", "somebody", "boat", "lamp", "trunk", "branch", "roots", "shine", "leaf", "lamp in the water", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-230, 90, -1110], [80, -90, 0], 112),
    "lit": eye([140, -430, -560], [660, -120, 160], 104),
    "above": eye([-300, 1040, -300], [40, -100, 0], 110),
    "dark side": eye([420, -120, -960], [-420, -260, 60], 106),
}
PARTS = {"nucleus": "Television", "membrane": "Musicfestival", "cytoplasm": ("Dust", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Crocodile", "Mass", 2), ("Nightjar", "Space", 3), ("FlyingFrog", "Time", 3))]
HIVES = []
