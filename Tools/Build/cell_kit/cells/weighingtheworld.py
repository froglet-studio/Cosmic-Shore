"""He would not go in, because he weighed too much himself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "weighingtheworld"
SEED = 2849
NAME = "He Weighed the World in a Shed"
DESCRIPTION = "There was a very shy man, and he wanted to know how heavy the world was, all of it, with us on. You cannot put it on anything. So he shut himself out of a shed. In the shed there was a long stick, hanging by a wire, with a little ball on each end. And there were two great big balls of lead, as big as a pig. He had them brought up beside the little ones, ever so slowly, by a rope that came out through the wall. And the little ones went over to have a look. They went about as far as the thickness of a match. It was only because the big ones were big, because everything pulls at everything, if you are quiet enough to notice. So he did not go in. He looked through a hole with a telescope, by the light of a candle. If you know how hard a pig pulls then you can say how much world there must be, and he did, and he was out by one part in a hundred. He used to leave notes for the cook, so that he would not have to meet her."
SUBJECT = "The Cavendish experiment, Henry Cavendish, torsion balance, density of the Earth, gravitational constant, lead spheres, John Michell, weighing the Earth 1798"
ORIGIN = {
    "maker": "a very shy man, and two balls of lead as big as pigs",
    "today": "the little ones have started to go over and have a look",
    "needs": "nobody at all to come in",
}
STICK, LEAD, SHED = W.TEAMS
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

HANG = np.array([0.0, -150.0, -560.0])           # where the wire holds the stick
TURN = 0.17                                      # how far it has gone round. It was really about a match
S = np.array([math.cos(TURN), 0.0, math.sin(TURN)])


def ball(w, c, r, n, dom, part, pale):
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 3.05 / math.sqrt(n), 17, r * 3.05 / math.sqrt(n)), W.BLUE if pale(q) else dom)


def build(w):
    for m in range(-15, 16):                                                 # the stick, with a brace so that it does not bend
        p = HANG + S * 36 * m
        w.part = "stick"
        w.plate(p, UP, S, (42, 34, 34), STICK if m % 4 else W.BLUE)
        if abs(m) > 1:
            q = HANG + S * 36 * m + UP * (205 * (1 - abs(m) / 15.5))
            w.plate(q, np.cross(S, UP), S * math.copysign(1, m) * 36 - UP * 13.2, (15, 13, 37), STICK)
    for m in range(24):                                                      # the wire
        p = HANG + UP * (30 + 38 * m)
        if fits(p, 440, 1150):
            w.part = "wire"
            w.plate(p, Z, UP, (15, 15, 36), W.BLUE if m % 3 else STICK)
    for e in (-1, 1):
        c = HANG + S * 590 * e - UP * 100
        for m in range(3):
            w.part = "wire"
            w.plate(HANG + S * 545 * e - UP * (22 + 13 * m) + S * 14 * m * e, S, UP, (14, 14, 14), STICK)
        ball(w, c, 66, 40, STICK, "small", lambda q: q[1] > 0.72)
        big = c + np.array([26.0 * e, 0, 262.0 * e]) if e < 0 else c + np.array([-40.0, 0, 268.0])
        side = 1 if e > 0 else -1
        big = c + np.cross(UP, S) * 268 * (-side if side > 0 else -side)     # one in front of it and one behind
        big = big * min(1.0, 985 / np.linalg.norm(big))
        ball(w, big, 158, 130, LEAD, "lead", lambda q: abs(q[1]) < 0.10 or q[1] > 0.93)
        for m in range(12):                                                  # and the rope that brings it up
            p = big + UP * (180 + 42 * m)
            if fits(p, 440, 1165):
                w.part = "rope"
                w.plate(p, Z, UP, (18, 18, 38), LEAD if m % 2 else W.BLUE)
    FLOOR = -520.0                                                           # the shed. The front of it has been left off, for you
    for i in range(27):
        g = 1.15 + (math.tau - 2.30) * i / 26
        o = np.array([math.sin(g), 0, -math.cos(g)])
        hole = i in (6, 7)
        for m in range(17):
            y = FLOOR + 24 + 49 * m
            if y > 290 - 0:
                break
            if hole and 6 <= m <= 8:
                continue
            w.part = "wall"
            w.plate(o * 930 + UP * y, o, UP, (172, 9, 46), SHED if m % 6 == 0 else W.BLUE)
    for i in range(13):                                                      # the rafters
        g = 1.15 + (math.tau - 2.30) * i / 12
        o = np.array([math.sin(g), 0, -math.cos(g)])
        a, b = o * 930 + UP * 320, o * 170 + UP * 1000
        for m in range(18):
            p = a + (b - a) * (m + 0.5) / 18
            w.part = "roof"
            w.plate(p, np.cross(o, UP), b - a, (24, 24, 52), SHED if m % 3 == 0 else W.BLUE)
            if m % 4 == 1:
                t = np.cross(UP, o)
                r = math.hypot(p[0], p[2])
                for k in range(-1, 2):
                    w.plate(p + t * r * 0.11 * k + W.unit(b - a) * 4, W.unit(o * 0.7 + UP * 0.7), t, (26, 13, r * 0.105), W.BLUE)
    g = 1.15 + (math.tau - 2.30) * 6.5 / 26                                  # he is outside, looking in at the hole
    o = np.array([math.sin(g), 0, -math.cos(g)])
    t = np.cross(UP, o)
    c = o * 1052 + UP * (FLOOR + 130)
    man(w, c, UP, -o, SHED, 1.25, ((0.8, 0.45), (0.5, -0.4)), hat=SHED, part="man")
    for m in range(5):
        w.part = "glass"
        w.plate(c + UP * 228 - o * (54 + 31 * m), t, o, (34 + 3 * m, 34 + 3 * m, 28), STICK if m % 2 else W.BLUE)
    for m in range(6):                                                       # a candle, so that he can see the marks
        q = HANG + np.array([0.0, -190.0 - 34 * m, -60.0])
        w.part = "candle"
        w.plate(q, Z, UP, (46 if m == 5 else 27, 46 if m == 5 else 27, 31), W.BLUE if m else LEAD)
    for i in range(330):                                                     # the floor
        g = i * W.GOLDEN
        r = 900 * math.sqrt((i + 0.5) / 330)
        p = np.array([r * math.cos(g), FLOOR - 12, r * math.sin(g)])
        if fits(p, 480, 1140):
            w.part = "floor"
            w.plate(p, UP, X, (48, 12, 68), LEAD if i % 5 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "small", "lead", "stick", "wire", "rope", "man", "glass", "candle", "wall", "roof", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 100, -1165], [0, -60, 0], 118),
    "left": eye([-300, 40, -1110], [-600, -240, -300], 92),
    "hole": eye([-1080, 60, 160], [-200, -160, -400], 100),
    "above": eye([200, 1050, -420], [0, -200, -200], 108),
}
PARTS = {"nucleus": "Upholder", "membrane": "Bothends", "cytoplasm": ("Shaving", "even"), "sky": "Dontreaditout"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
