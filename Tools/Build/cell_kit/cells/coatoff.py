"""The potassium channel: a gate in the skin of a nerve made by four long proteins leaning together like a wigwam upside down, the core for the one that is going through, rings of small hands that take the water off it above and give it back below, others waiting their turn at each end, while a sodium ion that is smaller cannot get in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "coatoff"
SEED = 2622
NAME = "Take Your Coat Off First"
DESCRIPTION = "It lets the big ones through and keeps the small ones out, and for fifty years nobody could think how. A sieve does it the other way round. It is the coats. Everything in here goes about in a big wet coat of water, and the way through is too narrow for a coat. So there are hands, ring after ring of them, just far enough apart, and they take your coat, and hold you, and pass you on to the next, and give you a coat again at the bottom. If you are the right size it feels exactly like still having it on. If you are too small the hands do not reach you. You would have to stand there cold. So you do not go."
ORIGIN = {
    "maker": "something very small that needed to know what was going on at its other end",
    "today": "a hundred million of them through this one door since you read the title",
    "needs": "four pieces that lean on each other, and hands in the right places",
}
COAT, GATE, ION = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def around(f, r, y):
    return np.array([r * math.cos(f), y, r * math.sin(f)])


def limb(w, pts, r, dom, name):
    """One long protein: a ribbon wound into a coil, as they are."""
    P = np.array(pts, float)
    long = [0.0]
    for a, b in zip(P, P[1:]):
        long.append(long[-1] + np.linalg.norm(b - a))
    out, side = [], None
    for s in np.arange(0, long[-1], 21.0):
        c = np.array([np.interp(s, long, P[:, k]) for k in range(3)])
        e = np.array([np.interp(min(s + 9, long[-1]), long, P[:, k]) - np.interp(max(s - 9, 0), long, P[:, k]) for k in range(3)])
        d = W.unit(e)
        side = W.unit(np.cross(d, [0.31, 0.2, 0.93])) if side is None else W.unit(side - d * (side @ d))
        f = s / 27.0
        out.append(c + (side * math.cos(f) + np.cross(d, side) * math.sin(f)) * r)
    out = [p for p in out if 436 < np.linalg.norm(p) < 1140]
    w.part = name
    w.rod(out, 50, 13, 40, dom)


def gate(w):
    """Four of them round the core, leaning together towards the bottom, and the hands that each holds out."""
    for k in range(4):
        f = math.tau * k / 4 + math.pi / 4
        limb(w, [around(f + 0.55 * t, 640 + 250 * (1 - t) ** 1.5 - 60 * t, 760 - 1560 * t) for t in np.linspace(0, 1, 12)], 56, GATE, "gate")
        limb(w, [around(f + 0.40 + 0.30 * t, 960 - 90 * math.sin(math.pi * t), 560 - 1080 * t) for t in np.linspace(0, 1, 10)], 46, GATE, "gate")
        w.part = "loops"
        w.rod([around(f + 0.40 * t, 800 + 100 * t, 690 - 150 * t + 60 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], 30, 20, 44, GATE)
        for j, y in enumerate((330, 175, 20, -135, -290)):                   # the hands: five rings of four, reaching for the core
            r = 492 if abs(y) < 200 else 470
            r = math.sqrt(max(300 ** 2, r ** 2 - y ** 2 * 0.9))
            g = f + 0.55 * (760 - y) / 1560
            wrist, palm = around(g, 610, y + 34), around(g, r + 40, y)
            w.part = "hands"
            w.rod([wrist, (wrist + palm) / 2 + UP * 12, palm], 34, 20, 40, ION if j % 2 == 0 else W.BLUE, normal=UP)
            for e in (-0.27, -0.09, 0.09, 0.27):
                w.rod([palm, around(g + e * 0.8, r + 14, y + 8 - 40 * abs(e)), around(g + e * 1.2, r + 4, y - 4)], 15, 13, 40, ION, normal=UP)


def ion(w, c, r, dom):
    for i, q in enumerate(W.fibonacci(26)):
        w.part = "ions"
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 0.62, 12, r * 0.62), W.BLUE if i % 7 == 0 else dom)


def coat_piece(w, p, q):
    """One water: a bent thing with two ears."""
    if not 450 < np.linalg.norm(p) < 1135:
        return
    a, b = W.tangent_pair(q)
    w.part = "coats"
    w.plate(p, q, a, (44, 18, 44), COAT)
    for e in (-1, 1):
        w.plate(p + q * 20 + a * e * 32, q + a * e * 0.7, b, (22, 15, 28), W.BLUE)


def coat(w, c, r, n):
    for q in W.fibonacci(n):
        coat_piece(w, c + q * r, q)


def skin(w):
    """The nerve's skin: two sheets of round heads with their tails in between, cut open at the front."""
    r = 1045
    m = 62
    for i in range(m):
        f = math.tau * i / m
        if abs((f - 1.5 * math.pi + math.pi) % math.tau - math.pi) < 0.85:
            continue
        for e in (-1, 1):
            p = around(f, r, e * 200 + 10 * math.sin(i * 1.7))
            for k in range(5):
                t = math.tau * k / 5
                w.part = "skin"
                w.plate(p + (around(f, 1, 0) * math.cos(t) + UP * math.sin(t)) * 30, around(f, math.cos(t), math.sin(t)), around(f + math.pi / 2, 1, 0), (40, 13, 66), COAT)
            for s in (-1, 1):
                w.part = "tails"
                w.rod([p - UP * e * 40 + around(f + math.pi / 2, 16 * s, 0), p - UP * e * 100 + around(f + math.pi / 2, 24 * s, 0), p - UP * e * 178 + around(f + math.pi / 2, (24 + 10 * math.sin(i)) * s, 0)], 14, 11, 70, W.BLUE)


def build(w):
    gate(w)
    skin(w)
    for i, q in enumerate(W.fibonacci(34)):                                  # the coat of the one in the middle: taken off above it, handed back below
        if abs(q[1]) < 0.50:
            continue
        up = q[1] > 0
        coat_piece(w, q * (560 + (150 * ((i * 0.7549) % 1) if up else 40)), q)
    for i, (x, y, z) in enumerate(((0, 905, 0), (-40, -930, -60), (-560, 830, -330), (430, 850, -420), (300, -930, 330))):
        c = np.array([x, y, z], float)
        small = i in (2,)                                                    # the one that is too small keeps its coat on
        ion(w, c, 44 if small else 74, W.BLUE if small else ION)
        coat(w, c, 104 if small else 134, 9)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1120), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hands", "ions", "gate", "coats", "loops", "skin", "tails")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 170, -1165], [0, 30, 0], 106),
    "hands": eye([-560, 230, -590], [-100, 60, -420], 92),
    "above": eye([190, 1090, -330], [0, 420, 20], 104),
    "under": eye([-300, -960, -520], [0, -300, 0], 102),
}
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Hehasnotsaid", "cytoplasm": ("Solution", "layers"), "sky": "Gullet"}
FLORA = [
    {"species": "Mistletoe", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 4), ("Koi", "Space", 4), ("Firefly", "Charge", 4), ("Gecko", "Time", 3))]
HIVES = []
