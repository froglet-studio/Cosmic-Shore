"""He has gone right past his own front door, and it is not his fault.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "countinghissteps"
SEED = 2903
NAME = "Somebody Has Put Him on Stilts"
DESCRIPTION = "He lives in a hole, in a desert, and there is nothing else there at all. There is not a stone. And he goes out to look for his dinner, and he goes this way and he goes that way, all over the place, and then he finds something, and he turns round and he goes straight home. He goes straight to it, and it is only as big as a button. So how does he know. Somebody said that perhaps he is counting. And nobody could think how you would ask him. So they waited until he had found his dinner, and then they picked him up, and they glued a pig's bristle on the end of every one of his legs. And they put him down again. And off he went, with great big steps. And he counted, and he got to the number, and he stopped, and he began to look for his door. And he had gone miles past it. There was another one, and they had made his legs shorter, and he stopped half way and looked for it there. So he does count. The next day they let him start off from home on his stilts, and he got it exactly right, because he had counted them that way there as well."
SUBJECT = "Desert ants on stilts, Cataglyphis step counting pedometer, Wittlinger Wehner Wolf 2006, path integration"
ORIGIN = {
    "maker": "a desert, and somebody with a pot of glue",
    "today": "he has got to the number, and there is not a door",
    "needs": "to have it explained to him",
}
ANT, STILT, SAND = W.TEAMS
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


def blob(w, c, size, f, dom, part, n, every=0):
    """A round bit of him, longer along f."""
    f = W.unit(f)
    e1 = W.unit(np.cross(UP, f))
    e2 = np.cross(f, e1)
    side = 2.0 * math.sqrt(size[0] * size[1]) * math.sqrt(math.pi / n) * 0.92
    for i, q in enumerate(W.fibonacci(n)):
        p = c + f * q[0] * size[0] + e2 * q[1] * size[1] + e1 * q[2] * size[2]
        m = W.unit(f * q[0] / size[0] + e2 * q[1] / size[1] + e1 * q[2] / size[2])
        if fits(p, 430, 1172):
            w.part = part
            w.plate(p, m, f if abs(m @ f) < 0.95 else e1, (side, 12, side), dom if not every or i % every else W.BLUE)


def ant(w, gaster, f, k, floor, stilts, dom, core=False):
    """gaster is the big round bit at the back of him. When it is the core, then the core does for it."""
    f = W.unit(f)
    s = np.cross(UP, f)
    P = lambda x, y, z=0.0: gaster + (f * x + UP * y + s * z) * k
    if not core:
        blob(w, P(0, 0), (62 * k, 48 * k, 46 * k), f, dom, "ant", 40, 4)
    blob(w, P(92, -14), (17 * k, 22 * k, 17 * k), f, dom, "ant", 12)
    blob(w, P(146, 4), (44 * k, 27 * k, 25 * k), f, dom, "ant", 40 if k > 2 else 24, 5)
    blob(w, P(232, 30), (42 * k, 38 * k, 40 * k), f - UP * 0.3, dom, "head", 60 if k > 2 else 26, 6)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(P(244, 44, 45 * e), s, UP, (24 * k, 7 * k, 24 * k), STILT)
        for a, b, r in (((258, 58, 18 * e), (292, 112, 40 * e), 5), ((292, 112, 40 * e), (356, 88, 66 * e), 4.4), ((268, 8, 14 * e), (304, -6, 20 * e), 7), ((304, -6, 20 * e), (312, -10, 3 * e), 5)):
            T.limb(w, [P(*a), P(*b)], r * k, dom, 26 * k)
        for i, (x, reach) in enumerate(((172, 78), (146, 6), (122, -86))):
            hip, knee = P(x, -10, 22 * e), P(x + reach * 0.55, 62, (74 + 14 * (i == 1)) * e)
            foot = P(x + reach * 1.25, 0, (118 + 18 * (i == 1)) * e)
            foot[1] = floor(foot[0], foot[2]) + 6
            ankle = foot + UP * (foot[1] * 0 + max(20.0, (knee[1] - foot[1]) * (0.52 if stilts > 0 else 0.10)))
            if stilts < 0:
                ankle = foot
            w.part = "leg"
            T.limb(w, [hip, knee], 6.4 * k, dom, 26 * k)
            T.limb(w, [knee, ankle], 5.2 * k, dom, 26 * k)
            if stilts > 0:                                                   # a pig's bristle, on the end of every one of his legs
                w.part = "stilt"
                T.limb(w, [ankle, foot], 5.4 * k, STILT, 24 * k)
                w.plate(ankle, UP, f, (17 * k, 13 * k, 17 * k), STILT)


def ground(x, z):
    r2 = x * x + z * z
    return -905.0 + 30 * math.sin(x / 190.0 + 0.6) + 14 * math.sin(z / 120.0) - 0.00003 * r2 + 0.10 * abs(x) * (abs(x) > 500) * 0


def build(w):
    f = np.array([1.0, 0.0, -0.16])
    ant(w, np.array([0.0, 30.0, 0.0]), f, 3.1, ground, 1, ANT, True)
    ant(w, np.array([-640.0, -560.0, -420.0]), np.array([1.0, 0, 0.5]), 0.95, lambda x, z: -700.0, -1, ANT)       # and they had made his legs shorter
    ant(w, np.array([-840.0, 330.0, 330.0]), np.array([0.2, 0, 1.0]), 0.8, lambda x, z: 240.0, 1, ANT) if False else None
    for x in range(-3, 4):
        for z in range(-3, 4):
            p = np.array([-590.0 + 52 * x, -712.0 - 3.0 * (x * x + z * z), -400.0 + 52 * z])
            if fits(p, 450, 1165) and x * x + z * z < 12:
                w.part = "dune"
                w.plate(p, UP + 0.1 * np.array([x, 0, z]), X, (49, 15, 49), SAND if (x + z) % 3 == 0 else W.BLUE)
    for i in range(1000):                                                    # there is nothing else there at all
        g = i * W.GOLDEN
        r = 760 * math.sqrt((i + 0.5) / 1000)
        x, z = r * math.sin(g), -r * math.cos(g)
        p = np.array([x, ground(x, z), z])
        door = math.hypot(x - 90, z + 430)
        if door < 58 or not fits(p, 480, 1168):
            continue
        rip = math.sin(z / 24.0 + x / 130.0 + 1.2 * math.sin(x / 210.0))
        p = p + UP * (6 * rip + (34 * math.exp(-((door - 78) / 26) ** 2)))
        w.part = "sand"
        w.plate(p, UP + np.array([0, 0, -0.35 * math.cos(z / 24.0 + x / 130.0)]), X, (31, 12, 50), SAND if rip > 0.45 or door < 100 else W.BLUE)
    for i in range(21):                                                      # he counted, and he got to the number, and he stopped
        t = i / 20
        x = -640 + 1240 * t
        z = -470 + 70 * math.sin(7 * t)
        for e in (-1, 1):
            p = np.array([x + 15 * e, ground(x, z) + 27, z + 30 * e])
            if fits(p, 480, 1168):
                w.part = "step"
                w.plate(p, UP, X, (13, 9, 30), STILT)
    man(w, np.array([-330.0, ground(-330, -640) + 14, -640.0]), UP, np.array([1.0, 0, 0.2]), STILT, 1.3, ((0.9, 0.5), (0.8, 0.2)), hat=SAND, part="man")
    for q in W.fibonacci(90):                                                # and it is noon
        p = np.array([-560.0, 830.0, 260.0]) + q * 105
        if fits(p, 440, 1172):
            w.part = "sun"
            w.plate(p, q, W.tangent_pair(q)[0], (36, 12, 36), SAND)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "head", "ant", "leg", "stilt", "man", "step", "dune", "sand", "sun")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1175], [0, -60, 0], 122),
    "head": eye([460, 260, -980], [720, 120, -120], 88),
    "door": eye([-120, -500, -1010], [90, -900, -430], 92),
    "short": eye([-560, -300, -980], [-600, -600, -410], 80),
}
PARTS = {"nucleus": "Mindthestep", "membrane": "Spillikins", "cytoplasm": ("Shaving", "streams"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
