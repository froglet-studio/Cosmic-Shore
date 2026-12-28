"""It is very nearly going round by itself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "italmostgoes"
SEED = 2816
NAME = "It Will Go When He Has Got This Bit Right"
DESCRIPTION = "There are weights on arms, and when an arm comes over the top it flops out, and it is farther from the middle, so it is heavier. So that side goes down. That brings the next one over. So it will go for ever, and you could have it grind the corn. You can see that it would. He has been in the shed since he was twenty-six. It goes round very nicely if you push it, and then it goes a bit slower, and it thinks about it, and it stops. It only wants a drop of oil. It is that there are fewer on the side where they stick out, and more on the side where they don't, and it comes to the same thing, and it always will. People have been making it for nine hundred years. There is an office in London that will not even open the letter. He has got a new idea about magnets."
SUBJECT = "A perpetual motion machine, overbalanced wheel with hinged weights, Bhaskara's wheel, Villard de Honnecourt, friction, conservation of energy, patent office refuses"
ORIGIN = {
    "maker": "a man in a shed, since he was twenty-six",
    "today": "it is slowing down, and he has gone to get the oil",
    "needs": "to be let off just one law",
}
RIM, WEIGHT, FRAME = W.TEAMS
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
ARMS = 14
R = 720.0


def turn(g):
    return np.array([math.cos(g), math.sin(g), 0.0]), np.array([-math.sin(g), math.cos(g), 0.0])


def wheel(w):
    for r, wide, deep, n in ((R, 40, 74, 84), (R - 74, 26, 46, 72), (508, 38, 82, 60)):
        for k in range(n):
            o, t = turn(math.tau * k / n)
            for z in ((-62, 62) if r != R - 74 else (0,)):
                w.part = "rim"
                w.plate(o * r + np.array([0, 0, z]), o, t, (deep, 12.5, math.tau * r / n * 0.93), W.BLUE if k % 6 == 0 or r == R - 74 else RIM)
    for k in range(ARMS):                                                    # spokes, two and two
        o, t = turn(math.tau * (k + 0.5) / ARMS)
        for z in (-62, 62):
            for m in range(4):
                w.part = "spoke"
                w.plate(o * (540 + 41 * m) + np.array([0, 0, z]), [0, 0, -1], o, (30, 22, 38), RIM if m % 2 else W.BLUE)


def arms(w):
    """On the way down they stick out, and on the way up they lie flat. That is the whole idea."""
    for k in range(ARMS):
        g = math.tau * k / ARMS + 0.16
        o, t = turn(g)
        hinge = o * (R + 34)
        down = -t                                                            # it goes round with the clock
        right = o[0] > -0.12 and not o[1] > 0.97
        lie = W.unit(o + 0.12 * down) if right and o[1] > -0.55 else W.unit(t + 0.20 * o)
        if right and o[1] <= -0.55:
            lie = W.unit(np.array([0.25, -1.0, 0]))
        long = 250 if right else 232
        s = np.cross(lie, [0, 0, -1.0])
        for q in W.fibonacci(14):
            w.part = "hinge"
            w.plate(hinge + q * 26, q, W.tangent_pair(q)[0], (20, 11, 20), FRAME)
        for m in range(int(long / 40)):
            for z in (-17, 17):
                p = hinge + lie * (46 + 40 * m) + np.array([0, 0, z])
                if fits(p, 455, 1165):
                    w.part = "arm"
                    w.plate(p, s, lie, (25, 20, 37), W.BLUE if m % 3 == 1 else WEIGHT)
        c = hinge + lie * long
        c = c * min(1.0, 1092 / np.linalg.norm(c))
        for q in W.fibonacci(46):                                            # the weight
            if fits(c + q * 62, 455, 1168):
                w.part = "weight"
                w.plate(c + q * 62, q, W.tangent_pair(q)[0], (32, 13, 32), WEIGHT if abs(q[2]) < 0.75 else W.BLUE)


def stand(w):
    """What holds it up, and it is quite well made."""
    for z in (-330, 330):
        for e in (-1, 1):
            a, b = np.array([60.0 * e, 505.0 * 0 - 0, z * 1.0]), np.array([560.0 * e, -930.0, z * 1.05])
            a = np.array([250.0 * e, -350.0, z * 1.0])
            d = b - a
            n = int(np.linalg.norm(d) / 58)
            for k in range(n):
                p = a + d * (k + 0.5) / n
                if fits(p, 470, 1160):
                    w.part = "stand"
                    w.plate(p, [0, 0, -1], d, (52, 40, 54), FRAME if k % 4 else W.BLUE)
        for i in range(-7, 8):
            p = np.array([62.0 * i, -700.0, z * 1.02])
            if fits(p, 470, 1160):
                w.part = "stand"
                w.plate(p, UP, [1, 0, 0], (44, 34, 58), W.BLUE if i % 2 else FRAME)


def inventor(w):
    """Him, with the oil. It has not been the oil for some time."""
    c = np.array([-560.0, -690.0, -520.0])
    f = W.unit(np.array([0.75, 0.0, -0.35]))
    man(w, c, UP, f, FRAME, 1.9, ((1.0, 0.7), (0.5, -0.5)), stride=0.5, part="inventor")
    s = np.cross(UP, f)
    p = c + (f * 74 + UP * 180 - s * 44) * 1.9
    for m in range(3):                                                       # the can, and its long spout
        for k in range(8):
            g = math.tau * k / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "can"
            w.plate(p + UP * (28 * m - 20) + o * (36 - 9 * m), o, UP, (25 - 6 * m, 11, 26), WEIGHT if m != 1 else W.BLUE)
    for m in range(7):
        w.part = "can"
        w.plate(p + f * (34 + 22 * m) + UP * (30 + 17 * m - 1.6 * m * m), UP, f, (12, 12, 25), WEIGHT)
    for i, (x, y, z, lean) in enumerate(((520, -560, -640, 0.4), (690, -330, -560, -0.5), (300, -760, -620, 1.0), (-860, 230, -430, 0.7), (760, 560, -430, -0.8))):
        q = np.array([x, y, z], float)                                       # letters, that have come back unopened
        a = np.array([math.cos(lean), math.sin(lean), 0.0])
        n = W.unit(np.array([0.2 * math.sin(i), 0.3, -1.0]))
        a = W.unit(a - n * (a @ n))
        b = np.cross(n, a)
        for j in (-1.5, -0.5, 0.5, 1.5):
            for m in (-1, 0, 1):
                e = q + a * 41 * j + b * 38 * m
                if fits(e, 455, 1160):
                    w.part = "letter"
                    w.plate(e, n, a, (35, 11, 38), RIM if m == 1 or (m == 0 and abs(j) < 1) else W.BLUE)


def build(w):
    inventor(w)
    arms(w)
    wheel(w)
    stand(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "inventor", "can", "letter", "weight", "hinge", "arm", "rim", "spoke", "stand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1174], [0, 0, 0], 118),
    "shed": eye([-200, -260, -1130], [-380, -300, -300], 92),
    "side": eye([-1000, 380, -460], [0, 0, 0], 108),
    "arms": eye([760, 620, -620], [560, 300, 0], 96),
}
PARTS = {"nucleus": "Barrelorgan", "membrane": "Spillikins", "cytoplasm": ("Shaving", "streams"), "sky": "Blueprint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
