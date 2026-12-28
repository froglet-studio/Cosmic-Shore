"""Two bubbles have met, and there is a wall between them that is not quite flat.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thewallbetween"
SEED = 2741
NAME = "The Small One Pushes Harder"
DESCRIPTION = "Blow one and it is round, because that is the least there can be of it. Let two of them touch and they will not stay two. They share a wall, and all three walls meet at the same angle, always, and no one has to tell them. If they are the same size then the wall is flat. If one is smaller it pushes harder, which you would not think, and the wall bulges into the big one. A man in Belgium worked it all out after he had gone blind. He had his son and his wife's brothers to look, and tell him what it was like."
SUBJECT = "A double soap bubble, two bubbles of soap film joined by one curved wall, Plateau's laws."
ORIGIN = {
    "maker": "somebody with a bent wire and some washing-up liquid",
    "today": "now, and not for long",
    "needs": "nobody to touch it",
}
BIG, SMALL, WALL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
# The two of them, and a third no bigger than an apple. The wall between two bubbles is part of a ball as well:
# one over its radius is one over the small one's, less one over the big one's.
A, RA = np.array([-190.0, 10.0, 130.0]), 860.0
RB = 505.0
RW = 1 / (1 / RB - 1 / RA)
# Where they meet, every wall stands at a third of a turn to the next, so the middles are this far apart.
D = math.sqrt(RA * RA + RB * RB - RA * RB)
AXIS = W.unit([0.93, 0.20, -0.30])
B = A + AXIS * D


def colour(p, base, k):
    """The colours go round it in bands, and slide down."""
    t = p[1] / 95.0 + 1.1 * math.sin(p[0] / 260.0) + 0.8 * math.cos(p[2] / 310.0)
    return base if math.sin(t) > -0.15 else W.BLUE


def skin(w, c, r, keep, base, part, count):
    for i, q in enumerate(W.fibonacci(count)):
        p = c + q * r
        if not keep(p) or not fits(p, 455, 1130):
            continue
        if q[2] < -0.86 and abs(q[1]) < 0.5 and part == "big":               # a way in
            continue
        size = r * math.sqrt(4 * math.pi / count) * 0.86
        dom = colour(p, base, i)
        w.part = part
        w.plate(p, q, W.tangent_pair(q)[0], (size, 7, size), dom)


def bubbles(w):
    skin(w, A, RA, lambda p: np.linalg.norm(p - B) > RB, BIG, "big", 1500)
    skin(w, B, RB, lambda p: np.linalg.norm(p - A) > RA, SMALL, "small", 700)
    mid = A + AXIS * ((D * D + RA * RA - RB * RB) / (2 * D))                 # the ring where all three walls meet
    rr = math.sqrt(max(1, RA * RA - ((D * D + RA * RA - RB * RB) / (2 * D)) ** 2))
    u, v = W.tangent_pair(AXIS)
    for m in range(8):                                                       # and the wall between, bulging into the big one
        r = rr * (m + 0.5) / 8
        n = max(5, int(math.tau * r / 60))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            back = math.sqrt(max(1, RW * RW - r * r)) - math.sqrt(max(1, RW * RW - rr * rr))
            p = mid + o * r - AXIS * back
            if fits(p, 455, 1130):
                w.part = "wall"
                w.plate(p, W.unit(-AXIS + o * r / RW), o, (math.tau * r / n - 5, 12, rr / 8 - 5), WALL if (m + (i // 2)) % 3 else W.BLUE)
    n = int(math.tau * rr / 44)
    for i in range(n):
        f = math.tau * i / n
        o = u * math.cos(f) + v * math.sin(f)
        p = mid + o * rr
        if fits(p, 440, 1140):
            w.part = "seam"
            w.plate(p, o, np.cross(AXIS, o), (30, 30, 41), WALL)


def push(w):
    """The air in the small one, pushing harder."""
    for i, q in enumerate(W.fibonacci(46)):
        side = q @ -AXIS
        if side < 0.30:
            continue
        for k in range(4):
            p = B + q * (190 + 54 * k)
            if fits(p, 470, 1120) and np.linalg.norm(p - A) > 0:
                w.part = "push"
                w.plate(p, W.tangent_pair(q)[0], q, (13 + (15 if k == 3 else 0), 13, 45 if k < 3 else 18), SMALL)


def kin(w):
    """His son, looking, and telling him what it is like. He is sitting down. He has got his hand up, to feel how it goes."""
    for c, look, sit, dom in (([-240.0, -800.0, -560.0], [0.9, 0, 0.2], True, WALL), ([-20.0, -830.0, -620.0], [-0.9, 0, -0.1], False, BIG)):
        c = np.array(c)
        f = W.unit(look)
        s = np.cross(UP, f)
        low = 90 if sit else 118
        w.part = "man"
        T.limb(w, [c + UP * low, c + UP * (low + 130)], 40, dom, 28)
        T.ball(w, c + UP * (low + 192), 41, UP, lambda o: dom, 22, 10)
        for e in (-1, 1):
            if sit:
                T.limb(w, [c + UP * low + s * 22 * e, c + UP * low + f * 92 + s * 24 * e, c + f * 100 + s * 24 * e], 17, dom, 26)
            else:
                T.limb(w, [c + UP * low + s * 20 * e, c + s * 24 * e], 18, dom, 26)
            up = e > 0
            T.limb(w, [c + UP * (low + 118) + s * 44 * e, c + UP * (low + (130 if up else 50)) + s * 62 * e + f * 40, c + UP * (low + (190 if up else 44)) + s * 40 * e + f * 98], 12, dom, 24)
    for i in range(-6, 7):
        for j in range(-3, 4):
            p = np.array([-130.0 + 58 * i, -850 - 0.0004 * (58 * i) ** 2, -580.0 + 58 * j])
            if fits(p, far=1140):
                w.part = "step"
                w.plate(p, UP, [0, 0, 1], (53, 18, 53), W.BLUE if (i + j) % 2 else SMALL)


def wire(w):
    """The bent wire, up on the left, with the next one in it."""
    c = np.array([-640.0, 640.0, -470.0])
    n = W.unit([0.4, -0.3, -0.85])
    u, v = W.tangent_pair(n)
    for i in range(26):
        f = math.tau * i / 26
        o = u * math.cos(f) + v * math.sin(f)
        if fits(c + o * 150, far=1150):
            w.part = "wire"
            w.plate(c + o * 150, o, np.cross(n, o), (20, 20, 32), W.BLUE)
    for m in range(4):
        for i in range(max(5, 7 * m + 4)):
            f = math.tau * i / max(5, 7 * m + 4)
            r = 18 + 32 * m
            o = u * math.cos(f) + v * math.sin(f)
            w.part = "film"
            p = c + o * r + n * 60 * (1 - (r / 150) ** 2)
            if fits(p, far=1150):
                w.plate(p, W.unit(n + o * 0.9 * r / 150), o, (math.tau * r / max(5, 7 * m + 4) - 3, 8, 28), SMALL if m % 2 else BIG)


def build(w):
    kin(w)
    wire(w)
    push(w)
    bubbles(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "step", "wire", "film", "seam", "wall", "push", "small", "big")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 160, -1140], [0, 0, 0], 112),
    "wall": eye([-60, 560, -760], [420, 40, -40], 104),
    "small": eye([1040, 260, -560], [420, 60, 0], 104),
    "kin": eye([-60, -560, -1090], [-130, -720, -560], 90),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Popped", "cytoplasm": ("Bubbles", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
