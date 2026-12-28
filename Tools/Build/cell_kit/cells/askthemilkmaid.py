"""She has never had it, and she says that she never will.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "askthemilkmaid"
SEED = 2850
NAME = "She Got It off the Cow"
DESCRIPTION = "There was a dreadful thing going about, and it left you with holes all over your face if it left you at all. But the girls who did the milking had lovely faces. They said, oh, I cannot get that, I have had it off the cow. It was only a sore finger. Everybody in the village knew, and nobody had thought to tell a doctor. So one doctor went and asked. There was a girl with a bad hand, and a cow called Blossom. He took a very little on the end of a pin, and he scratched the gardener's boy with it. The boy was eight. He had a headache, and then he was perfectly well. And then the doctor did something that you would not be let do now. And nothing happened. Nothing went on happening. They drew pictures of people with cows growing out of their arms. It went all the way round the world, and it took a hundred and eighty years, and there is none of it left, not anywhere, but for two little bottles. Blossom's skin is on the wall at the hospital."
SUBJECT = "Edward Jenner, cowpox and smallpox, first vaccination 1796, Sarah Nelmes milkmaid, James Phipps, Blossom the cow, eradication, lancet"
ORIGIN = {
    "maker": "a cow called Blossom, and a girl with a sore finger",
    "today": "the doctor has just thought of asking",
    "needs": "the gardener's boy, who is eight",
}
COW, PEOPLE, FIELD = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


def cow(w, c, f, k, dom, part, turn=0.0, bell=True):
    beast(w, c, UP, f, dom, k, legs=62, neck=(42, 34), ears=20, nose=36, tail=((-14, -14), (-16, -78)), horns=FIELD, part=part, head_turn=turn)
    f = W.unit(f)
    s = np.cross(UP, f)
    for q in W.fibonacci(14):                                                # where the milk is
        if q[1] < 0.5:
            w.part = part
            w.plate(c + (-f * 52 + UP * 58) * k + q * 20 * k, q, W.tangent_pair(q)[0], (17 * k, 10 * k, 17 * k), W.BLUE)
    for i, (x, y) in enumerate(((-60, 12), (-22, 24), (14, 8), (48, 20), (-40, -8), (30, -10))):     # and her spots
        for e in (-1, 1):
            w.plate(c + (f * x + UP * (98 + y) + s * 47 * e) * k, s, f, (24 * k, 9 * k, 29 * k), W.BLUE)


def build(w):
    low = -790.0
    cow(w, np.array([60.0, low + 40, -640.0]), np.array([1.0, 0, -0.22]), 2.35, COW, "blossom", -0.6)
    c = np.array([-190.0, low + 14, -830.0])                                 # the milkmaid, holding out her hand
    man(w, c, UP, np.array([-0.75, 0, -0.45]), PEOPLE, 1.35, ((0.95, 0.15), (0.2, -0.6)), hat=PEOPLE, part="maid")
    d = np.array([-385.0, low + 30, -800.0])                                 # and the doctor, and the boy, who is eight
    man(w, d, UP, np.array([0.8, 0, -0.35]), FIELD, 1.5, ((0.9, 0.1), (0.7, 0.3)), hat=FIELD, part="doctor")
    man(w, np.array([-520.0, low + 60, -650.0]), UP, np.array([0.7, 0, -0.6]), PEOPLE, 0.92, ((0.6, 0.1), (0.2, -0.6)), part="boy")
    for i in range(9):                                                       # a pail
        g = math.tau * i / 9
        o = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(2):
            w.part = "pail"
            w.plate(np.array([-30.0, low + 40 + 38 * m, -850.0]) + o * (36 + 5 * m), o, UP, (27, 11, 35), W.BLUE if m else FIELD)
    for i in range(11):                                                      # the others, all the way round, and nobody has a mark on her
        g = 0.98 + (math.tau - 1.96) * (i + 0.5) / 11
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.cross(UP, o)
        c = o * 800 + UP * (low + 60 + 40 * math.sin(3 * g))
        if i % 2:
            cow(w, c, t * (1 if i % 4 == 1 else -1), 1.45, COW, "cow", 0.5)
        else:
            man(w, c, UP, -t if i % 4 else t, PEOPLE, 1.35, ((0.3, -0.55), (0.3, -0.55)), hat=PEOPLE, part="maid")
            for e in (-1, 1):
                for j in range(6):
                    b = math.tau * j / 6
                    q = np.array([math.cos(b), 0, math.sin(b)])
                    w.part = "pail"
                    w.plate(c + (t * 0 + o * 62 * e + UP * 44) * 1.35 + q * 25, q, UP, (24, 10, 41), W.BLUE if j % 2 else FIELD)
    for i in range(1200):                                                    # a hill, in tufts
        q = W.fibonacci(2600)[i] if False else None
        g = i * W.GOLDEN
        r = 940 * math.sqrt((i + 0.5) / 1200)
        y = low + 60 * math.sin(3 * math.atan2(math.cos(g), math.sin(g))) * (r / 900) ** 2
        p = np.array([r * math.sin(g), y - 24, -r * math.cos(g)])
        if fits(p, 480, 1150):
            w.part = "grass"
            w.plate(p, [math.sin(5 * g), 0.25, math.cos(5 * g)], UP + 0.4 * np.array([math.sin(i), 0, math.cos(i)]), (13, 10, 40), FIELD if i % 3 else W.BLUE)
    for k, x in enumerate((-300.0, 300.0)):                                  # and there are two little bottles left
        c = np.array([x, 760.0, -430.0])
        for m in range(8):
            r = (54, 58, 58, 58, 50, 24, 24, 31)[m]
            for i in range(9):
                g = math.tau * i / 9
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "bottle"
                w.plate(c + o * r + UP * (31 * m - 100), o, UP, (r * 0.68, 11, 28), PEOPLE if m == 7 else COW if m < 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blossom", "maid", "doctor", "boy", "pail", "cow", "bottle", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1165], [0, -160, 0], 118),
    "ask": eye([-360, -480, -1040], [-190, -590, -700], 100),
    "field": eye([1060, -240, 240], [380, -560, 460], 100),
    "above": eye([0, 1000, -540], [0, -200, -60], 108),
}
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Shutthedoorplease", "cytoplasm": ("Meadow", "even"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
