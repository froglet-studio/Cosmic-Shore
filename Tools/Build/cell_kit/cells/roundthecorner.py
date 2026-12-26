"""It is a flat piece of glass, and there is a room in it, and you can look round the corner.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "roundthecorner"
SEED = 2712
NAME = "There Is More of It If You Lean"
DESCRIPTION = "There is nothing on the plate but scratches, too fine to see, thousands of them to the width of a finger nail. Shine the right light on it and there is a chess board standing in the air behind, with the pieces on it, and if you lean to the left you can see what was hidden by the king. Drop it and break it. Now you have six small pieces of glass, and in every one of them there is the whole of the room, with a chess board and a king, seen through a smaller window."
SUBJECT = "A hologram, a picture in light on a flat plate that can be looked round, here a chess board."
ORIGIN = {
    "maker": "two beams of one light, meeting on a plate",
    "today": "in six pieces, and all of it in every piece",
    "needs": "the right light, from the right side",
}
SCRATCH, DARK, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
# Six pieces of one plate: where each hangs, how it is broken, and how far it is turned, which is where you are looking in from.
PIECES = (
    ((-690, 330, -180), ((-190, -150), (120, -190), (230, 10), (90, 200), (-170, 160)), 0.10),
    ((-40, 690, -60), ((-240, -130), (20, -170), (250, -90), (200, 130), (-60, 180), (-230, 90)), 1.1),
    ((680, 340, -160), ((-210, -40), (-60, -200), (180, -150), (220, 110), (0, 210)), 2.2),
    ((710, -330, -140), ((-200, -160), (170, -190), (230, 60), (20, 200), (-190, 120)), 3.3),
    ((30, -700, -70), ((-250, -90), (-20, -180), (230, -120), (240, 110), (10, 170), (-220, 110)), 4.4),
    ((-690, -350, -170), ((-170, -190), (180, -120), (200, 140), (-40, 200), (-230, 40)), 5.5),
)
MEN = ("king", 3, 4), ("queen", 1, 5), ("man", 5, 3), ("man", 2, 2), ("tower", 6, 6), ("man", 4, 5), ("horse", 0, 1)


def inside(x, y, shape):
    n = len(shape)
    return all((shape[(i + 1) % n][0] - a) * (y - b) - (shape[(i + 1) % n][1] - b) * (x - a) > 0 for i, (a, b) in enumerate(shape))


def man(w, foot, up, side, kind, dom):
    """One chess man, small."""
    fwd = np.cross(side, up)
    tall = {"king": 5, "queen": 5, "tower": 3, "man": 2, "horse": 3}[kind]
    w.part = "man"
    w.plate(foot + up * 7, up, side, (34, 12, 34), dom)
    for k in range(tall):
        s = 21 - 1.6 * k + (9 if k == tall - 1 else 0)
        w.plate(foot + up * (24 + 23 * k), fwd, up, (s, s, 21), dom)
    top = foot + up * (24 + 23 * tall)
    if kind == "king":
        w.plate(top + up * 9, fwd, up, (9, 9, 32), W.BLUE)
        w.plate(top + up * 11, fwd, side, (9, 9, 28), W.BLUE)
    elif kind == "queen":
        for s in (-1, 0, 1):
            w.plate(top + up * 4 + side * 9 * s, fwd, up, (6, 8, 15), W.BLUE)
    elif kind == "horse":
        w.plate(top - up * 5 + side * 12, fwd, side, (14, 13, 24), dom)
    elif kind == "man":
        w.plate(top - up * 3, fwd, up, (16, 16, 13), dom)


def piece(w, at, shape, turn, m):
    shape = [(1.32 * a, 1.32 * b) for a, b in shape]
    at = np.array(at, float)
    n = W.unit(np.array([0.0, 0.0, -1.0]) - 0.30 * W.unit(at * [1, 1, 0]))     # they all look at the way in
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    put = lambda a, b, c=0.0: at + x * a + y * b + n * c
    k = len(shape)
    for i, a in enumerate(np.array(shape, float)):                           # the broken edge
        b = np.array(shape[(i + 1) % k], float)
        span = np.linalg.norm(b - a)
        d = (b - a) / span
        for j in range(int(span / 38)):
            q = a + d * 38 * (j + 0.5) + d * (span % 38) / 2
            w.part = "edge"
            w.plate(put(*q, 30), n, x * d[0] + y * d[1], (12, 21, 35), W.BLUE)
    for j in range(-17, 18):                                                 # scratches: arcs about a middle that is not on the glass
        for i in range(-20, 21):
            a = 17.0 * i
            b = 17.0 * j + 0.0011 * a * a
            if j % 2 == 0 and inside(a * 1.09, b * 1.09, shape) and (abs(a) + abs(b) > 0) and (i + j) % 3:
                w.part = "scratch"
                w.plate(put(a, b, 34), n, W.unit(x + y * 0.0022 * a), (6, 9, 15), SCRATCH)
    up = W.unit(y * 0.80 + n * 0.60)                                         # the room behind it, the same room, from where this piece saw it
    f = np.cross(x, up)
    p, q = x * math.cos(turn) + f * math.sin(turn), -x * math.sin(turn) + f * math.cos(turn)
    c = put(0, -60, -150)
    s = 54.0
    for a in range(8):
        for b in range(8):
            w.part = "board"
            w.plate(c + p * s * (a - 3.5) + q * s * (b - 3.5), up, p, (s - 4, 9, s - 4), DARK if (a + b) % 2 else W.BLUE)
    for i in range(4):
        g = math.tau * i / 4
        o, t = p * math.cos(g) + q * math.sin(g), -p * math.sin(g) + q * math.cos(g)
        for e in range(6):
            w.part = "frame"
            w.plate(c + o * (4 * s + 10) + t * 75 * (e - 2.5), up, t, (17, 12, 71), DARK)
    for i, (kind, a, b) in enumerate(MEN):
        man(w, c + p * s * (a - 3.5) + q * s * (b - 3.5) + up * 6, up, W.unit(p + 0.4 * q), kind, LIGHT)


def beam(w):
    """The right light, from the right side: a little lamp a long way back, and what it does."""
    lamp = np.array([0.0, 60.0, 1010.0])
    for at, shape, _ in PIECES:
        at = np.array(at, float)
        d = at - lamp
        far = np.linalg.norm(d)
        d = d / far
        u, v = W.tangent_pair(d)
        for i in range(int((far - 330) / 44)):
            s = 60 + 44.0 * i
            for e in range(5):
                g = math.tau * e / 5 + 0.2 * i
                o = u * math.cos(g) + v * math.sin(g)
                p = lamp + d * s + o * (16 + 0.13 * s)
                if (i + e) % 2 and fits(p, 500, 1130):
                    w.part = "beam"
                    w.plate(p, o, d, (8, 8, 38), LIGHT)
    for q in W.fibonacci(40):
        w.part = "lamp"
        w.plate(lamp + q * 58, q, W.tangent_pair(q)[0], (24, 12, 24), LIGHT if q[2] < 0.3 else SCRATCH)


def dust(w):
    """And splinters, each with a very small king in it."""
    for i, d in enumerate(W.fibonacci(90)):
        p = d * (560 + 500 * ((0.7549 * i) % 1))
        if not fits(p, 520, 1110) or p[2] < -430 or min(np.linalg.norm(p - np.array(a, float) + [0, 0, 60 - 60]) for a, _, _ in PIECES) < 330:
            continue
        n = W.fibonacci(90)[(i * 37) % 90]
        a = W.tangent_pair(n)[0]
        w.part = "splinter"
        w.plate(p, n, a, (30, 8, 66), SCRATCH)
        w.plate(p + n * 11, n, a, (7, 9, 24), LIGHT if i % 2 else W.BLUE)


def build(w):
    for m, (at, shape, turn) in enumerate(PIECES):
        piece(w, at, shape, turn, m)
    beam(w)
    dust(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "frame", "board", "edge", "scratch", "lamp", "beam", "splinter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 30, -940], [0, 0, 60], 114),
    "one": eye([-330, 330, -640], [-740, 300, -80], 96),
    "lean": eye([380, 520, -520], [-60, 660, 60], 100),
    "behind": eye([260, 330, 1000], [-60, 0, -60], 108),
}
PARTS = {"nucleus": "Shattered", "membrane": "Constellation", "cytoplasm": ("Splinter", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 4), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
