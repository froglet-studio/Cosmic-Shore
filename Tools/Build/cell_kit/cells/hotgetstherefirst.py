"""It is hotter, so it must be behind, and it is not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hotgetstherefirst"
SEED = 2866
NAME = "The Hot One Froze First"
DESCRIPTION = "There was a boy at school in Africa, and they were making ice cream. You had to boil the milk, and you had to wait until it had gone cold, and then you could put it in the freezer. But there was only a little room left, and the others were all pushing. So he put his in hot. And his was done first. He asked the teacher why, and the teacher said that he had got muddled. He asked again when he was older, and they all laughed, and they said, that is not physics, that is your physics. Whenever he got anything wrong after that they said that it was his. And then a real professor came to give a talk, and he put his hand up in front of everybody. They groaned. The professor went home, and he had the boy's name on a bit of paper, and he told somebody to try it. And they came back and said, it is the hot one, but we will keep on until we get it right. It might be the steam. It might be the frost underneath. They are still having a row about it, and some of them say that it does not happen. He got to put his name on it."
SUBJECT = "The Mpemba effect, Erasto Mpemba, hot water freezing faster than cold, ice cream, Tanzania 1963, Denis Osborne, evaporation, convection, supercooling, freezer"
ORIGIN = {
    "maker": "a boy in a hurry, and a freezer with not much room in it",
    "today": "they have opened the door to have a look",
    "needs": "a real professor, and somebody to put up his hand",
}
HOT, COLD, BOYS = W.TEAMS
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


def tub(w, c, dom, r0=150.0, r1=205.0, tall=11):
    for m in range(tall):
        r = r0 + (r1 - r0) * m / (tall - 1)
        for i in range(24):
            g = math.tau * i / 24
            o = np.array([math.cos(g), 0, math.sin(g)])
            if o[2] < -0.55 and 2 <= m <= 8:
                continue                                                     # so that you can see in
            w.part = "tub"
            w.plate(c + o * r + UP * 38 * m, o, UP, (math.tau * r / 24 * 0.93, 12, 36), dom if m in (0, tall - 1) or i % 6 == 0 else W.BLUE)
    for i in range(24):
        g = math.tau * i / 24
        o = np.array([math.cos(g), 0, math.sin(g)])
        w.part = "tub"
        w.plate(c + o * (r1 + 10) + UP * (38 * tall - 14), UP, np.cross(UP, o), (37, 21, math.tau * r1 / 24 * 0.95), dom)


def build(w):
    a, b = np.array([-585.0, -420.0, -270.0]), np.array([585.0, -420.0, -270.0])
    tub(w, a, HOT)
    tub(w, b, COLD)
    for i in range(80):                                                      # his. It is ice, all the way through, with spikes on
        g = i * W.GOLDEN
        r = 132 * math.sqrt(((i * 0.7549) % 1))
        y = 24 + 350 * ((i * 0.5698) % 1)
        q = W.fibonacci(80)[i]
        w.part = "ice"
        w.plate(a + np.array([r * math.cos(g), y, r * math.sin(g)]), W.tangent_pair(q)[0], q, (25, 17, 74), HOT if i % 3 == 0 else W.BLUE)
    for i in range(26):
        g = i * W.GOLDEN
        r = 160 * math.sqrt((i + 0.5) / 26)
        d = W.unit(np.array([0.5 * math.cos(g), 1.0, 0.5 * math.sin(g)]))
        for m in range(3):
            w.part = "spike"
            w.plate(a + np.array([r * math.cos(g), 400.0, r * math.sin(g)]) + d * 38 * m, np.cross(d, Z), d, (29 - 9 * m, 19 - 5 * m, 37), HOT if m else W.BLUE)
    for i in range(3):                                                       # the steam, that has not gone yet
        for m in range(13):
            g = 0.62 * m + 2.1 * i
            p = a + np.array([(i - 1) * 85 + 34 * math.sin(g), 560 + 38 * m, 30 * math.cos(g)])
            if fits(p, 470, 1160):
                w.part = "steam"
                w.plate(p, Z, UP + X * 0.8 * math.cos(g), (24 - m, 12, 41), HOT if m % 3 == 0 else W.BLUE)
    for m in range(4):                                                       # and the other one, which was cold to begin with. You could still drink it
        n = 34
        for i in range(n):
            g = i * W.GOLDEN
            r = (138 + 8 * m) * math.sqrt((i + 0.5) / n)
            w.part = "milk"
            w.plate(b + np.array([r * math.cos(g), 50 + 90 * m + 7 * math.sin(r / 16), r * math.sin(g)]), UP, [math.sin(g), 0, -math.cos(g)], (24, 11, 45), COLD if (i + m) % 2 else W.BLUE)
    low = -800.0
    man(w, np.array([-330.0, low + 30, -720.0]), UP, np.array([-0.55, 0, 0.25]), HOT, 1.35, ((0.8, 0.75), (0.8, 0.6)), part="boy")
    for i in range(3):                                                       # the ones who were pushing
        man(w, np.array([110.0 + 165 * i, low + 20 + 14 * i, -770.0 + 62 * i]), UP, np.array([0.8, 0, 0.35]), BOYS, (1.15, 1.25, 1.1)[i], ((0.9, 0.1), (0.9, 0.2)), stride=0.8, part="boy")
    for r, g0, g1, n in ((700.0, 1.30, math.tau - 1.30, 11), (900.0, 1.45, math.tau - 1.45, 13)):      # and the ones who groaned
        for i in range(n):
            g = g0 + (g1 - g0) * (i + 0.5) / n
            o = np.array([math.sin(g), 0, -math.cos(g)])
            t = np.cross(UP, o)
            c = o * r + UP * (low + (r - 700) * 0.55)
            up = i == 5 and r < 800
            man(w, c, UP, -o, HOT if up else BOYS, 1.0 if r > 800 else 1.1, ((0.1, 1.2), (0.2, -0.4)) if up else ((0.5, 0.25), (0.6, 0.4)), part="boy")
            for x in (-1, 0, 1):
                w.part = "desk"
                w.plate(c - o * 78 + t * 41 * x + UP * 92, UP, t, (60, 13, 38), W.BLUE if x else COLD)
                if x:
                    for m in range(2):
                        w.plate(c - o * 78 + t * 46 * x + UP * (64 - 44 * m), o, UP, (14, 14, 40), W.BLUE)
    for i in range(38):                                                      # the freezer. That is all the room there is
        t = (i % 19 + 0.5) / 19 * 2 - 1
        e = 1 if i < 19 else -1
        for k, (p, d) in enumerate(((np.array([t * 820, 560.0 - 0 * e, 90.0 + 95 * e]), X),)):
            if fits(p, 470, 1160):
                w.part = "freezer"
                w.plate(p, UP, d, (90, 16, 80), COLD if i % 3 == 0 else W.BLUE)
        q = np.array([t * 300, 610.0, -150.0 + 0 * e])
    for i in range(44):                                                      # icicles
        x = -800 + 1600 * (i + 0.5) / 44
        for m in range(1 + int(3.4 * ((i * 0.7549) % 1))):
            p = np.array([x, 530.0 - 36 * m, -55.0 + 22 * math.sin(i * 2.0)])
            if fits(p, 440, 1160):
                w.part = "icicle"
                w.plate(p, Z, UP, (25 - 6 * m, 19 - 4 * m, 35), COLD if m else W.BLUE)
    for i in range(330):
        g = i * W.GOLDEN
        r = 860 * math.sqrt((i + 0.5) / 330)
        p = np.array([r * math.sin(g), low - 14 + max(0, r - 700) * 0.5, -r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "floor"
            w.plate(p, UP, X, (58, 11, 44), W.BLUE if i % 5 else BOYS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spike", "ice", "milk", "tub", "steam", "boy", "desk", "icicle", "freezer", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 80, -1168], [0, -90, 0], 120),
    "his": eye([-420, 60, -1080], [-580, -220, -270], 92),
    "groan": eye([300, -120, 1120], [0, -500, 300], 108),
    "above": eye([-200, 1060, -440], [0, -160, -60], 108),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Steam", "cytoplasm": ("Snowflake", "even"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
