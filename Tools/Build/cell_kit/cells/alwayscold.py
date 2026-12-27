"""One round room of the thyroid gland with the core for the store in the middle: a wall of tall cells with their nuclei, fingers reaching in to drink, little gates with atoms queueing at them, and a basket of blood vessels round the outside.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "alwayscold"
SEED = 2371
NAME = "Is It Cold in Here or Is It Me"
DESCRIPTION = "It is about the size of a bow tie and it sits just where a bow tie would. The core is what it has put by, enough for two months, in a round room with a wall of tall patient cells all looking in. Every one of them has a gate on the outside, and the blood goes past with hardly anything in it, one grain in a million, the kind you get out of the sea, and the gate waits, and waits, and grabs. Go in between two of them where one has stepped back. When a note comes down from upstairs that says a bit faster, they put out their fingers and take a sip. That is all, just a sip, and in a kitchen a long way from here somebody opens a window. Or puts on a second cardigan. Is it cold in here, or is it me?"
ORIGIN = {
    "maker": "something that lived in the sea, had plenty of this, and never thought to write down why it mattered",
    "today": "the second week of November, and the heating is not on yet",
    "needs": "a round room with a wall that is all doors, and something rare outside",
}
CELL, BLOOD, SEED_ = (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
DOOR = W.unit([0.34, 0.16, 0.93])


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def cells(w):
    """The wall: each cell a tall six sided box with a floor, a pale round nucleus low down, and fingers at the top."""
    rng = np.random.default_rng(SEED)
    pts = np.array(W.fibonacci(78))
    for n, d in enumerate(pts):
        gap = math.acos(max(-1, min(1, float(d @ DOOR))))
        if gap < 0.50:
            continue
        near = np.argsort(-(pts @ d))[1:7]
        u, v = W.tangent_pair(d)
        tall = 215 + 22 * math.sin(n * 1.7)
        busy = n % 4 == 0
        for k in near:                                                       # a side towards each neighbour
            m = pts[k] - d * float(pts[k] @ d)
            m = W.unit(m)
            s = np.cross(d, m)
            half = math.acos(max(-1, min(1, float(pts[k] @ d)))) / 2
            for i in range(2):
                r = 560 + tall * (i + 0.5) / 2
                c = W.unit(d + m * math.tan(half) * 0.88) * r
                if ok(c):
                    w.part = "side"
                    w.plate(c, m, d, (r * half * 1.02, 6, tall / 2 * 0.93), W.BLUE if i == 0 else CELL)
        c = d * (560 + tall * 0.66)                                          # the nucleus
        for q in W.fibonacci(10):
            p = c + q * 46
            w.part = "nucleus"
            w.plate(p, q, W.tangent_pair(q)[0], (34, 11, 34), W.BLUE if q @ d > 0.3 else SEED_)
        for k in range(6 if busy else 3):                                    # the fingers, that drink
            f = math.tau * k / (6 if busy else 3) + n
            e = W.unit(u * math.cos(f) + v * math.sin(f))
            base = d * 566 + e * 34
            for i in range(3 if busy else 1):
                p = base - d * (20 + 32 * i) - e * 10 * i * i
                if ok(p, 456):
                    w.part = "finger"
                    w.plate(p, e, d + e * 0.3 * i, (15, 13, 30), SEED_ if busy else CELL)
        for k in range(2):                                                   # drops on their way up through the cell
            p = d * (640 + 70 * k) + (u * math.cos(n + 3 * k) + v * math.sin(n + 3 * k)) * 26
            if busy:
                w.part = "drop"
                w.plate(p, d, u, (24, 24, 24), SEED_)


def vessels(w):
    """The basket: vessels that wander over the outside and join, with holes in their walls and the red cells in single file."""
    rng = np.random.default_rng(SEED + 1)
    axes = [W.unit(q) for q in ((0.2, 1, 0.1), (1, 0.25, -0.3), (-0.5, 0.3, 1), (0.7, -0.6, 0.6), (-0.8, 0.7, 0.2), (0.3, 0.6, -1))]
    for n, ax in enumerate(axes):
        u, v = W.tangent_pair(ax)
        P = []
        for t in np.linspace(0, math.tau, 100):
            d = W.unit(u * math.cos(t) + v * math.sin(t) + ax * (0.34 * math.sin(3 * t + n) + 0.16 * math.sin(5 * t)))
            P.append(d * (905 + 40 * math.sin(2 * t + n)))
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        P = np.array(P)
        m = int(L[-1] / 62)
        Q = np.stack([np.interp(np.linspace(0, L[-1], m + 1), L, P[:, k]) for k in range(3)], axis=1)
        for i in range(m):
            p, g = (Q[i] + Q[i + 1]) / 2, W.unit(Q[i + 1] - Q[i])
            if float(W.unit(p) @ DOOR) > 0.93:
                continue
            o = W.unit(p - g * float(p @ g))
            b = np.cross(g, o)
            for j in range(5):
                f = math.tau * j / 5
                if (i * 2 + j) % 6 == 0:                                     # the holes
                    continue
                e = o * math.cos(f) + b * math.sin(f)
                q = p + e * 27
                if ok(q, 446, 1150):
                    w.part = "vessel"
                    w.plate(q, e, g, (29, 7, 56), W.BLUE if i % 7 == 0 else BLOOD)
            if i % 3 == 0:
                w.part = "red"
                w.plate(p, W.unit(g + o * 0.4), o, (24, 12, 24), BLOOD)
            if i % 4 == 1 and ok(p - o * 64):                                # grains, dropped at the gates
                for q in W.fibonacci(5):
                    w.part = "grain"
                    w.plate(p - o * 64 + q * 13, q, W.tangent_pair(q)[0], (18, 9, 18), SEED_)


def store(w):
    """What is put by: long folded threads of it lying round the core, with grains sewn along them."""
    for k in range(7):
        ax = W.unit([math.sin(k * 2.1), math.cos(k * 1.3), math.sin(k * 0.9 + 1)])
        u, v = W.tangent_pair(ax)
        pts = []
        for t in np.linspace(0, 4.6, 56):
            d = W.unit(u * math.cos(t) + v * math.sin(t) + ax * 0.5 * math.sin(4 * t + k))
            pts.append(d * (482 + 12 * math.sin(9 * t)))
        w.part = "thread"
        w.rod(pts, 17, 13, 40, SEED_ if k % 2 else W.BLUE)


def gate(w):
    """The way in: the one cell that has stepped back, standing outside with its gate open."""
    u, v = W.tangent_pair(DOOR)
    for j in range(26):
        f = math.tau * j / 26
        d = W.unit(DOOR + (u * math.cos(f) + v * math.sin(f)) * math.tan(0.50))
        for r in (590, 676, 762):
            p = d * r
            if ok(p):
                w.part = "lip"
                w.plate(p, u * math.cos(f) + v * math.sin(f), d, (math.tau * r * math.sin(0.5) / 26 * 0.88, 14, 78), W.BLUE if r == 762 else CELL)


def build(w):
    gate(w)
    cells(w)
    store(w)
    vessels(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lip", "nucleus", "side", "finger", "drop", "thread", "red", "vessel", "grain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_s = W.unit(np.cross(UP, DOOR))
SHOTS = {
    "whole": eye(DOOR * 1120 + UP * 60, [0, 0, 0], 114),
    "wall": eye(DOOR * 620 + _s * 90, _s * 460 - DOOR * 60, 110),
    "vessels": eye(_s * 1110 + UP * 200, [0, 0, 0], 110),
    "behind": eye(-DOOR * 1060 + UP * 420, [0, 0, 0], 112),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Germs", "cytoplasm": ("Immunity", "globes"), "sky": "Colony"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 3), ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Crab", "Mass", 2))]
HIVES = []
