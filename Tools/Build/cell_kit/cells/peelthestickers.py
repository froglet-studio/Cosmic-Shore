"""A puzzle cube in the middle of a turn, with the core inside it: twenty-six little cubes with their coloured faces, the top layer on its way round, and five of them already out, so that the works show.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "peelthestickers"
SEED = 2227
NAME = "You Can Peel the Stickers Off"
DESCRIPTION = "There are forty-three quintillion ways for it to be wrong, and you have found one. The core is in the middle, and it is the only part that never moves. The top is going round, it is half way, you can put a wing in the gap and see how it is done, there are little feet, holding on to each other underneath. One side was finished. It was so nearly finished. But to put this one right you have to take that one apart, and trust that it will come back, and it is a horrible feeling and it is most of what there is to learn. A girl in Seoul does it in four seconds with her mouth open. A boy on the stairs has been at it since the summer. He has got a knife, and there are five of them out already on the carpet. You can peel the stickers off, you know. Everybody has. You would know, though."
ORIGIN = {
    "maker": "a teacher of buildings, who then could not put it back for a month",
    "today": "the bottom two rows are right, and he has just had to break them",
    "needs": "a thing made of small things that can all go past each other and never come loose",
}
JADE, PURP, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Q = [W.unit([0.80, 0.30, -0.52]), None, None]                                # the cube stands on a corner, a little
Q[1] = W.unit(UP - Q[0] * float(UP @ Q[0]))
Q[2] = np.cross(Q[0], Q[1])
S = 412.0                                                                    # from the middle of one little cube to the next
H = 188.0                                                                    # half a little cube


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def spun(v, f):
    """The top layer's turn, about the cube's own upright."""
    c, s = math.cos(f), math.sin(f)
    return np.array([v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c])


def world(v):
    return Q[0] * v[0] + Q[1] * v[1] + Q[2] * v[2]


COLOURS = {(0, 1): JADE, (0, -1): PURP, (1, 1): GOLD, (1, -1): JADE, (2, 1): PURP, (2, -1): GOLD}


OUT = ((1, 0, 1), (0, 0, 1), (1, -1, 1), (-1, 0, 0), (0, -1, -1))                    # the ones that he has got out with the knife


def cube(w):
    rng = np.random.default_rng(SEED)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                me = (x, y, z)
                n = sum(map(abs, me))
                if n == 0 or me in OUT:
                    continue
                f = 0.52 if y == 1 else 0.0
                away = np.array(me, float) * (26 if me == (1, 1, 1) else 0)
                at = np.array(me, float) * S * 0.98 + away
                if y == 1:
                    at[1] += 16
                for ax in range(3):
                    for sg in (-1, 1):
                        nrm = np.zeros(3)
                        nrm[ax] = sg
                        out = me[ax] == sg
                        a, b = np.roll([1.0, 0, 0], ax + 1), np.roll([1.0, 0, 0], ax + 2)
                        true = COLOURS[(ax, sg)]
                        messy = COLOURS[(int(rng.integers(3)), int(rng.choice([-1, 1])))]
                        colour = true if y == -1 or n == 1 else messy
                        if out:                                              # a coloured face, four plates and a pale frame
                            for i in (-1, 1):
                                for j in (-1, 1):
                                    p = at + nrm * H + a * i * 66 + b * j * 66
                                    put(w, "face", p, nrm, a, (124, 18, 124), colour, f)
                            for i in range(-2, 3):
                                for e in (-1, 1):
                                    for u, v in ((a, b), (b, a)):
                                        if abs(i) == 2 and u is b:
                                            continue
                                        p = at + nrm * (H - 6) + u * i * 72 + v * e * 156
                                        put(w, "frame", p, nrm, u, (34, 26, 66), W.BLUE, f)
                        elif rng.random() < 0.65:                            # an inside wall, with a round foot on it
                            for h in range(6):
                                g = math.tau * h / 6
                                d = a * math.cos(g) + b * math.sin(g)
                                put(w, "foot", at + nrm * (H - 34) + d * 96, d, nrm, (84, 14, 42), W.BLUE if (x + y + z) % 2 else messy, f)


def put(w, part, v, nrm, along, size, colour, f):
    p, n, g = world(spun(v, f)), world(spun(nrm, f)), world(spun(along, f))
    if ok(p):
        w.part = part
        w.plate(p, n, g, size, colour)


def turning(w):
    """The way that the top is going, in four long commas of small pale chips, and a sticker that has come off."""
    for k in range(4):
        for i in range(17):
            f = math.tau * k / 4 + 0.06 * i
            r = 1000 + 3 * i
            v = np.array([math.cos(f) * r, 330 + 6 * i, math.sin(f) * r])
            p = world(v)
            if ok(p):
                w.part = "turn"
                w.plate(p, world([0, 1, 0]), world([-math.sin(f), 0, math.cos(f)]), (10 + 1.6 * i, 12, 50), W.BLUE)
    c = world([560, -930, 330])
    for i in (-1, 1):
        for j in (-1, 1):
            p = c + W.unit([1, 0.2, 0.3]) * i * 40 + W.unit(np.cross([1, 0.2, 0.3], [0.1, 1, 0.3])) * j * 40
            if ok(p):
                w.part = "sticker"
                w.plate(p, np.cross(W.unit(np.cross([1, 0.2, 0.3], [0.1, 1, 0.3])), [1, 0.2, 0.3]), [1, 0.2, 0.3], (74, 10, 74), GOLD)


def build(w):
    cube(w)
    turning(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "frame", "foot", "turn", "sticker")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(world([430, 60, 1040]), world([60, 20, 0]), 112),
    "gap": eye(world([1040, 230, 260]), world([0, 200, 0]), 104),
    "below": eye(world([560, -760, 640]), [0, 0, 0], 116),
    "corner": eye(world([-1090, 160, 200]), world([0, 60, 0]), 110),
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Nestingdolls", "cytoplasm": ("Playroom", "streams"), "sky": "Chessmen"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 3), ("Hedgehog", "Mass", 2), ("Moth", "Space", 4), ("Crab", "Charge", 3))]
HIVES = []
