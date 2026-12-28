"""He folded it in half, and that was only the first time.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyfortytwotimes"
SEED = 2822
NAME = "If You Could Only Fold It Again"
DESCRIPTION = "It is a piece of paper. Fold it in half. Now it is twice as thick, and that is not very much. Fold it in half again. After seven it is as thick as an exercise book, and you will have to sit on it. That is where most people stop. But if you could go on, if you only could, then ten would be as thick as your hand, and at fourteen it is taller than you are, and it is getting very narrow. At twenty-three you could stand on the top and you would want a coat. At thirty it is out in space. And at forty-two folds it is on the moon. It is one piece of paper. A girl at school was told that nobody could do more than eight, and she got a roll of lavatory paper three quarters of a mile long, and she took it to a shopping centre, and she did it twelve times. She had crumbs on her knees."
SUBJECT = "Folding paper in half forty-two times to reach the moon, exponential doubling, Britney Gallivan twelve folds, thickness of paper, geometric growth, powers of two"
ORIGIN = {
    "maker": "a girl who had been told that nobody could",
    "today": "ten folds in, and it is already taller than she is",
    "needs": "thirty-two more, and somewhere to stand",
}
PAPER, GIRL, MOON = W.TEAMS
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
FOLDS = 9
FLOOR = -560.0


def stack(w, i):
    """The same piece of paper after i folds. Half as big, and twice as thick; it is drawn rather gentler than that."""
    g = math.radians(196 - 26.5 * i)
    o = np.array([math.cos(g), 0, math.sin(g)])
    s = np.cross(UP, o)
    if i == FOLDS - 1:
        o = W.unit(np.array([0.84, 0, -0.54]))
        s = np.cross(UP, o)
    long, wide = 330 * 0.80 ** i, 300 * 0.84 ** i
    tall = 17 * 1.62 ** i
    c = o * 800 + UP * FLOOR
    layers = max(1, round(tall / 27))
    a, b = max(1, round(long / 56)), max(1, round(wide / 56))
    for m in range(layers):
        for x in range(a):
            for y in range(b):
                edge = x in (0, a - 1) or y in (0, b - 1)
                if not edge and m not in (0, layers - 1):                    # it is only paper, and nobody can see the inside
                    continue
                p = c + UP * tall * (m + 0.5) / layers + s * long * ((x + 0.5) / a - 0.5) + o * wide * ((y + 0.5) / b - 0.5)
                if fits(p, 455, 1165):
                    w.part = "paper"
                    w.plate(p, UP, s, (wide / b * 0.94, min(21, tall / layers * 0.8), long / a * 0.94), W.BLUE if m % 3 == 1 else PAPER)
    for m in range(0, layers - 1, 2):                                        # the round edge, where it is folded
        for y in range(b):
            p = c + UP * tall * (m + 1.0) / layers + s * (long * 0.5 + 9) + o * wide * ((y + 0.5) / b - 0.5)
            if fits(p, 455, 1165):
                w.part = "edge"
                w.plate(p, s, o, (min(44, tall / layers * 1.5), 12, wide / b * 0.9), MOON)
    return c, tall, o


def moon(w, c, r):
    rng = np.random.default_rng(6)
    pits = [W.unit(rng.normal(size=3)) for _ in range(9)]
    for q in W.fibonacci(170):
        near = min(math.acos(np.clip(q @ p, -1, 1)) / (0.22 + 0.03 * i) for i, p in enumerate(pits))
        k = r - (13 if near < 0.8 else -7 if near < 1.1 else 0)
        if fits(c + q * k, 455, 1168):
            w.part = "moon"
            w.plate(c + q * k, q, W.tangent_pair(q)[0], (r * 0.262, 13, r * 0.262), W.BLUE if near < 0.8 else MOON)


def roll(w):
    """Three quarters of a mile of it."""
    c = np.array([-150.0, FLOOR + 120, -690.0])
    a = W.unit(np.array([0.35, 0, 0.94]))
    s = np.cross(UP, a)
    for r, n in ((102, 18), (74, 13), (38, 8)):
        for m in range(-2, 3):
            for k in range(n):
                if r == 74 and abs(m) < 2:
                    continue
                g = math.tau * k / n
                o = s * math.cos(g) + UP * math.sin(g)
                w.part = "roll"
                w.plate(c + a * 37 * m + o * r, o if r != 74 else a, a if r != 74 else np.cross(a, o), (math.tau * r / n * 0.92, 11, 35) if r != 74 else (44, 12, 30), W.BLUE if r != 38 else GIRL)
    for k in range(24):                                                      # and what has come off it, along the floor and up into her hands
        t = k / 23
        p = c + s * (102 + 21 * k) * (1 if s[0] > 0 else -1) + UP * (-104 + 250 * max(0, t - 0.55) ** 1.5 * 1.9 + 9 * math.sin(k * 1.1))
        for m in (-1, 0, 1):
            if fits(p + a * 55 * m, 455, 1160):
                w.part = "roll"
                w.plate(p + a * 55 * m, UP, s, (51, 9, 20), W.BLUE if k % 4 else GIRL)


def build(w):
    last = None
    for i in range(FOLDS):
        last = stack(w, i)
    c, tall, o = last
    moon(w, np.array([500.0, 690.0, -330.0]), 215)
    for m in range(40):                                                      # where it is going, if she could only fold it again
        a = c + UP * (tall + 18)
        b = np.array([500.0, 455.0, -330.0])
        p = a + (b - a) * (m + 0.5) / 40
        if np.linalg.norm(b - a) * (m + 0.5) / 40 % 58 < 34 and fits(p, 455, 1160):
            w.part = "way"
            w.plate(p, o, b - a, (15, 15, np.linalg.norm(b - a) / 40 * 0.9), MOON)
    man(w, np.array([260.0, FLOOR + 8, -720.0]), UP, np.array([-0.75, 0, -0.6]), GIRL, 1.75, ((0.9, 0.3), (0.9, 0.5)), part="girl")
    h = np.array([260.0, FLOOR + 8 + 182 * 1.75, -720.0])
    f = W.unit(np.array([-0.75, 0, -0.6]))
    s = np.cross(UP, f)
    for e in (-1, 1):
        for m in range(4):
            w.part = "girl"
            w.plate(h - f * 26 + s * e * (56 + 8 * m) + UP * (8 - 31 * m), s, UP, (30 - 4 * m, 20, 29), GIRL if m != 1 else MOON)
    roll(w)
    man(w, np.array([-560.0, FLOOR + 8, -560.0]), UP, np.array([0.9, 0, -0.3]), MOON, 1.7, ((0.5, -0.4), (0.9, 0.9)), part="teacher")
    for i, q in enumerate(W.fibonacci(1500)):                                # the shopping centre
        if q[1] > -0.56 or q[1] < -0.985:
            continue
        p = q * (FLOOR - 13) / q[1]
        if np.hypot(p[0], p[2]) < 985:
            w.part = "floor"
            w.plate(p, UP, [1, 0, 0], (44, 9, 44), GIRL if (int(p[0] // 120) + int(p[2] // 120)) % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "girl", "teacher", "roll", "moon", "way", "edge", "paper", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 80, -1170], [0, 0, 0], 118),
    "girl": eye([-60, -160, -1140], [140, -330, -500], 92),
    "side": eye([-1000, 280, -420], [0, -100, 0], 108),
    "moon": eye([-100, 760, -820], [330, 420, -200], 100),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Spillikins", "cytoplasm": ("Dart", "layers"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
