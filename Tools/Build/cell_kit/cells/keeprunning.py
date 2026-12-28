"""It is quite all right as long as you don't think about it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keeprunning"
SEED = 2806
NAME = "You Can Walk on It if You Run"
DESCRIPTION = "It is only cornflour and water, and there is a whole paddling pool of it. If you put your hand in gently then it goes in, and it is wet, and it drips. Now hit it. It is as hard as the road. It is full of tiny grains with a bit of water between them, and if you go slowly they have got time to get out of each other's way, and if you go fast they all jam. So she is running across. Every time that she puts a foot down there is a floor there, just for that foot, and as soon as she has gone it is soup again. She is nearly over. Her brother was doing very well too. He got to the middle, and somebody shouted his name, and he stopped to see who it was."
SUBJECT = "Oobleck, cornflour and water, cornstarch, non-Newtonian fluid, shear thickening, dilatant, running across a pool of custard, jammed grains solid underfoot, suspension"
ORIGIN = {
    "maker": "a great deal of cornflour, a hose, and two children",
    "today": "she is nearly over, and he has stopped to see who it was",
    "needs": "not to be thought about",
}
POOL, FLOORING, GIRL = W.TEAMS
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
TOP = -470.0
FRONT = -640.0                                  # the pool is cut here, so that you can see what is going on in it
STEPS = [(-690, 120), (-560, -150), (-330, -260), (-130, -440), (120, -430), (330, -560)]


def wave(x, z):
    """How high the top of it is. It dents where somebody has just been."""
    y = TOP + 9 * math.sin(x / 90 + z / 140)
    for i, (a, b) in enumerate(STEPS[:-1]):
        r = math.hypot(x - a, z - b)
        y += (4 + 4 * i) * math.cos(r / 26) * math.exp(-(r / 170) ** 2)
    return y


def grain(w, p, size, dom, rng):
    n = W.unit(rng.normal(size=3))
    w.part = "grain"
    w.plate(p, n, W.tangent_pair(n)[0], (size, size, size), dom)


def pool(w):
    rng = np.random.default_rng(8)
    for i in range(1500):
        r, g = 24.5 * math.sqrt(i + 0.5), i * W.GOLDEN
        x, z = r * math.cos(g), r * math.sin(g) + 30
        if z < FRONT or any(math.hypot(x - a, z - b) < 122 for a, b in STEPS) or math.hypot(x + 330, z + 545) < 108:
            continue
        p = np.array([x, wave(x, z), z])
        if fits(p, 455, 1130):
            n = W.unit(np.array([-(wave(x + 8, z) - wave(x - 8, z)) / 16, 1.0, -(wave(x, z + 8) - wave(x, z - 8)) / 16]))
            w.part = "soup"
            w.plate(p, n, [math.cos(g), 0, math.sin(g)], (39, 6, 39), POOL if int(r / 60 + 0.9 * math.sin(3 * g)) % 2 else W.BLUE)
    for m, dom in enumerate((POOL, W.BLUE, FLOORING)):                           # its three fat rings
        for k in range(76):
            g = math.tau * k / 76
            d = np.array([math.cos(g), 0, math.sin(g)])
            c = d * 940 + np.array([0, TOP + 34 - 66 * m, 30])
            if c[2] < FRONT + 20:
                continue
            for a in (-0.7, 0.35, 1.4):
                o = d * math.cos(a) + UP * math.sin(a)
                if fits(c + o * 31, 455, 1168):
                    w.part = "ring"
                    w.plate(c + o * 31, o, np.cross(UP, d), (34, 13, 72), dom)
    for i in range(420):                                                     # inside: they have got room, and they swim about
        x, y = rng.uniform(-760, 760), rng.uniform(-790, TOP - 40)
        z = FRONT + 26 + rng.uniform(0, 110)
        if min(math.hypot((x - a) / (0.6 + (TOP - y) / 420), 0) for a in (330, 120)) < 88 or not fits(np.array([x, y, z]), 470, 1140):
            continue
        grain(w, np.array([x, y, z]), rng.uniform(17, 27), W.BLUE if i % 3 else POOL, rng)
    for a, b in STEPS[-2:]:                                                  # and under her foot they have jammed, right down to the bottom
        for m in range(10):
            wide = 40 + 17 * m
            y = TOP - 30 - 30 * m
            for i in range(-6, 7):
                x = a + 30 * i + 15 * (m % 2)
                if abs(x - a) < wide:
                    for z in (FRONT + 40, FRONT + 71):
                        p = np.array([x, y, z])
                        if fits(p, 455, 1160):
                            w.part = "jam"
                            w.plate(p, UP + 0.12 * rng.normal(size=3), [1, 0, 0.2 * (m % 3 - 1)], (24, 22, 24), FLOORING)


def footings(w):
    """A floor, just for that foot. The old ones are going back to soup."""
    for i, (a, b) in enumerate(STEPS):
        y = TOP + 4 + 3 * i
        n = 1 + 6 + 12
        for k in range(n):
            ring = 0 if k == 0 else 1 if k < 7 else 2
            g = 0 if k == 0 else math.tau * (k - 1) / 6 if ring == 1 else math.tau * (k - 7) / 12
            r = (0, 46, 90)[ring] * (1 + 0.055 * (5 - i))
            w.part = "footing"
            w.plate(np.array([a + r * math.cos(g), y - 2 * ring * (5 - i), b + r * math.sin(g)]), [0.05 * (5 - i) * math.cos(g), 1, 0.05 * (5 - i) * math.sin(g)], [math.cos(g), 0, math.sin(g)], (43 - 3 * (5 - i), 24, 43 - 3 * (5 - i)), FLOORING if ring < 2 or i > 1 else W.BLUE)


def children(w):
    a, b = STEPS[-1]
    go = np.array([0.86, 0, -0.5])
    c = np.array([a - 42.0, TOP + 34, b + 24])
    man(w, c, W.unit(UP + go * 0.16), go, GIRL, 2.6, ((1.0, 0.45), (-1.0, 0.3)), stride=1.5, part="girl")
    h = c + W.unit(UP + go * 0.16) * 182 * 2.6
    for e in (-1, 1):                                                        # her plaits, which are going the other way
        for m in range(4):
            w.part = "girl"
            w.plate(h - go * (80 + 38 * m) + np.cross(UP, go) * 42 * e + UP * (14 - 5 * m * (m - 2)), UP, go, (30 - 5 * m, 28 - 5 * m, 34), GIRL if m != 2 else W.BLUE)
    c = np.array([-330.0, TOP - 190, -535.0])                                # her brother
    man(w, c, UP, np.array([-0.55, 0, -0.85]), POOL, 2.4, ((0.35, 1.25), (0.5, 1.2)), part="boy")
    for r in (116, 146):
        for k in range(int(r / 8)):
            g = math.tau * k / int(r / 8)
            d = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "boy"
            w.plate(np.array([-330.0, TOP + 9, -545.0]) + d * r, UP, np.cross(UP, d), (18, 13, 42), W.BLUE if r > 130 else POOL)


def packet(w):
    """The packet it came in, and there were a good many of these."""
    for c, lean in ((np.array([-640.0, 60.0, 330.0]), 0.3), (np.array([650.0, 90.0, 420.0]), -0.5), (np.array([60.0, 640.0, 420.0]), 1.1)):
        u = np.array([math.sin(lean), math.cos(lean), 0.1])
        u = W.unit(u)
        f = W.unit(np.cross(u, np.cross(np.array([0, 0, -1.0]), u)))
        w.part = "packet"
        T.box(w, c, np.cross(u, f), u, f, (170, 260, 90), GIRL)
        s = np.cross(u, f)
        for m in range(14):                                                  # what is left in it, coming out
            p = c + u * (160 + 20 * m) + s * 5 * m * math.sin(m) - UP * 1.5 * m * m
            if fits(p, 455, 1160):
                w.part = "packet"
                w.plate(p, u, s, (24 - m, 13, 24 - m), W.BLUE)


def build(w):
    children(w)
    footings(w)
    packet(w)
    pool(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "girl", "boy", "footing", "jam", "packet", "grain", "ring", "soup")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1168], [0, -60, 0], 118),
    "run": eye([-160, 60, -1100], [220, -340, -480], 92),
    "under": eye([-240, -640, -940], [220, -560, -500], 100),
    "above": eye([-240, 980, -560], [0, -300, 0], 100),
}
PARTS = {"nucleus": "Rollerskate", "membrane": "Rainclouds", "cytoplasm": ("Drop", "even"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
