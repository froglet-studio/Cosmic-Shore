"""You are on the pavement, and so is everybody else, and it is moving.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonlywalking"
SEED = 2843
NAME = "Nobody Is Pushing and It Is Still Moving"
DESCRIPTION = "There is a bridge for walking on, very thin and very clever, and they opened it on a Saturday. A great many people came. They were only walking. And after a little while the bridge gave a tiny wobble to the left. So everybody put a foot out to the side to steady themselves, because you do. They all did it at once. And that gave it a push, and it went a bit more, and so they all put the other foot out. Nobody had said anything. There were two thousand people going along like a lot of ducks, left and right and left and right, and holding on to their hats. It was not a wind and it was not a tune. They had got in step because the bridge had, and it had because they had. They shut it on the Monday. It took them two years and thirty-seven big pots of something sticky, and it does not do it now, and people have been quite sorry."
SUBJECT = "The Millennium Bridge wobble, synchronous lateral excitation, London footbridge 2000, crowd synchronisation, resonance, dampers, pedestrians walking in step"
ORIGIN = {
    "maker": "a very thin bridge, and two thousand people who were only walking",
    "today": "it is the first Saturday",
    "needs": "thirty-seven pots of something sticky",
}
WALK, WIRE, RIVER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
AXIS = W.unit(np.array([0.10, 0.95, -0.30]))      # the bridge goes round, tipped a little so you can see along it
E1 = W.unit(np.cross(AXIS, Z))
E2 = np.cross(AXIS, E1)
WAVES = 9


def sway(g):
    """How far to the side it has gone. It is hardly anything at one end, and it is a great deal at the other."""
    return (18 + 86 * (0.5 - 0.5 * math.cos(g))) * math.sin(WAVES * g)


def deck(g):
    r = 770 + sway(g)
    o = E1 * math.cos(g) + E2 * math.sin(g)
    return o * r - AXIS * 130, o


def build(w):
    n = 168
    for i in range(n):
        g = math.tau * i / n
        p, o = deck(g)
        q = deck(g + 0.01)[0]
        t = W.unit(q - p)
        s = np.cross(AXIS, t)
        for j in range(-2, 3):
            w.part = "deck"
            w.plate(p + s * 27 * j, AXIS, t, (25, 12, 27), W.BLUE if abs(j) < 2 else WIRE)
        if i % 4 == 0:                                                       # an arm, out to a wire on either side
            for e in (-1, 1):
                for m in range(3):
                    w.part = "arm"
                    w.plate(p + s * e * (78 + 30 * m) + AXIS * (4 + 13 * m), t, s * e + AXIS * 0.43, (16, 13, 29), WIRE)
        for e in (-1, 1):
            for m in range(2):
                w.part = "wire"
                w.plate(p + s * e * (164 + 0 * m) + AXIS * (44 + 17 * m), s, t, (12, 12, 27), WIRE if m else W.BLUE)
    people = 40
    for i in range(people):                                                  # and all of them have put the same foot out
        g = math.tau * (i + 0.5) / people
        p, o = deck(g)
        t = W.unit(deck(g + 0.01)[0] - p)
        s = np.cross(AXIS, t)
        lean = sway(g) / 104
        up = W.unit(AXIS - o * 0.42 * lean)
        side = 26 if i % 2 else -26
        man(w, p + s * side + AXIS * 9, up, t, WALK, (1.0, 0.86, 1.08, 0.7)[i % 4], ((0.1 + 0.3 * lean, 0.55), (0.1 - 0.3 * lean, 0.55)), stride=0.9 if lean > 0 else -0.9,
            hat=RIVER if i % 5 == 0 else None, part="man")
    for g0 in (0.9, 0.9 + math.pi):                                          # what it stands on
        p, o = deck(g0)
        for m in range(8):
            c = p - AXIS * (36 + 46 * m)
            if fits(c, 455, 1150):
                w.part = "pier"
                w.plate(c, o, AXIS, (62 + 7 * m, 40, 42), RIVER if m % 2 else W.BLUE)
    for i in range(620):                                                     # the river
        r = 480 + 430 * math.sqrt((i * 0.7549) % 1)
        g = i * W.GOLDEN
        p = (E1 * math.cos(g) + E2 * math.sin(g)) * r - AXIS * (560 + 26 * math.sin(r / 52 + 3 * g))
        if fits(p, 470, 1140):
            w.part = "water"
            w.plate(p, AXIS, X, (15, 11, 74), RIVER if i % 2 else W.BLUE)
    for i in range(9):                                                       # some ducks, who do it all the time
        c = np.array([-330.0 + 84 * i, -700.0 + 14 * math.sin(i), -560.0 + 6 * (i - 4) ** 2])
        w.part = "duck"
        for q in W.fibonacci(12):
            w.plate(c + q * np.array([34, 19, 22]), q, W.tangent_pair(q)[0], (18, 9, 18), W.BLUE if i % 2 else WALK)
        for q in W.fibonacci(8):
            w.plate(c + X * 32 + UP * 33 + q * 13, q, W.tangent_pair(q)[0], (13, 8, 13), WALK)
        w.plate(c + X * 55 + UP * 31, UP, X, (13, 10, 18), WIRE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "deck", "wire", "arm", "duck", "pier", "water")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, -90, 0], 118),
    "along": eye([-760, 60, -790], [-260, -80, -760], 100),
    "side": eye([1140, 120, 60], [500, -80, 300], 104),
    "above": eye([0, 1140, -160], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Girders", "cytoplasm": ("Ring", "crown"), "sky": "Tube"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
