"""They wanted to know if you could breathe up there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ladiesandgentlemenasheep"
SEED = 2837
NAME = "A Sheep, a Duck and a Cockerel"
DESCRIPTION = "Two brothers who made paper had noticed what smoke does. So they made a great big bag, blue and gold, and lit a fire under it with straw and old shoes, because they thought that it was the smell. Nobody knew what it was like up there. There might not be any air. You could not very well send a person. So they sent a sheep, because a sheep is something like us, and a duck, because it was used to it, and a cockerel, because he had got wings and never went anywhere. The king was watching with a telescope. They were up for eight minutes, and they went two miles, and they came down in a wood. The sheep was eating. The duck did not see what the fuss was about. The cockerel had hurt his wing, and they were very worried, and had a meeting about it, and it turned out that the sheep had kicked him before they left. The king gave the sheep a place in his zoo."
SUBJECT = "The Montgolfier brothers' hot air balloon, first passengers a sheep, a duck and a rooster, Versailles 1783, Louis XVI, Joseph and Etienne Montgolfier, wicker basket"
ORIGIN = {
    "maker": "two brothers who made paper",
    "today": "eight minutes up, and nobody has told the duck",
    "needs": "straw, old shoes and a fire underneath",
}
BLUE, GOLD, BEASTS = W.TEAMS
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


def bird(w, c, f, k, dom, comb):
    """The duck, or the cockerel. The cockerel has more on top and behind."""
    f = W.unit(f)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "bird"
    for q in W.fibonacci(34):
        w.plate(h(52 * q[0], 52 + 36 * q[1], 34 * q[2]), W.unit(f * q[0] / 52 + UP * q[1] / 36 + s * q[2] / 34), f, (22 * k, 10 * k, 22 * k), dom)
    T.limb(w, [h(34, 66), h(50, 92), h(52, 112 + 14 * comb)], 14 * k, dom, 15 * k)
    o = h(56, 130 + 14 * comb)
    for q in W.fibonacci(14):
        w.plate(o + q * 20 * k, q, W.tangent_pair(q)[0], (16 * k, 9 * k, 16 * k), dom)
    for m in range(1 if comb else 2):
        w.plate(o + (f * (28 + 16 * m) - UP * 4) * k, UP, f, ((14 if comb else 24) * k, 9 * k, 18 * k), GOLD)
    for e in (-1, 1):
        w.plate(o + (f * 11 + s * 19 * e + UP * 5) * k, s, UP, (8 * k, 9 * k, 9 * k), W.BLUE)
        for m in range(3):
            w.plate(h(-4 - 22 * m, 56 + 3 * m, 38 * e), s, f - UP * 0.2, ((30 - 6 * m) * k, 9 * k, 26 * k), W.BLUE if m == 1 else dom)
        w.plate(h(6, 9, 14 * e), s, UP, (8 * k, 9 * k, 24 * k), GOLD)
        w.plate(h(12, -4, 14 * e), UP, f, (18 * k, 8 * k, 26 * k), GOLD)
    if not comb:
        for m in range(2):
            w.plate(h(-54 - 18 * m, 62 + 10 * m), UP + f * 0.4, f, ((30 - 9 * m) * k, 9 * k, 24 * k), dom)
        return
    for m in range(4):
        w.plate(o + (UP * (25 - abs(m - 1.5) * 3) + f * (15 - 11 * m)) * k, s, UP, (9 * k, 9 * k, 17 * k), BLUE)
    w.plate(o + (f * 22 - UP * 22) * k, s, UP, (10 * k, 9 * k, 18 * k), BLUE)
    for i in range(5):
        for m in range(3):
            b = 0.5 + 0.42 * m
            p = h(-46 - 38 * math.sin(b) * (1 + 0.1 * i) - 12 * m, 74 + 15 * i + 30 * m * math.cos(b * 0.8), 4 * (i - 2) * m)
            w.plate(p, s, -f * math.sin(b) + UP * math.cos(b), (13 * k, 8 * k, 27 * k), BLUE if i % 2 else GOLD)


def shape(a):
    """How wide the bag is, and how high up, a of the way round from its middle."""
    return 800 * math.cos(a), 60 + 850 * math.sin(a) * (1 if a > 0 else 0.92)


def bag(w):
    """A great big paper bag. The core is what is keeping it up."""
    rows = 27
    for m in range(rows):
        a = -0.98 + 2.44 * m / (rows - 1)                                    # from the neck up to the crown
        r, y = shape(a)
        n = max(5, int(math.tau * r / 63))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            front = abs((g + math.pi / 2 + math.pi) % math.tau - math.pi)
            if front < 0.70 * (1 - 0.35 * abs(a)) and a < 0.92:              # it is open at the front, so that you can see in
                continue
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r + UP * y
            if not fits(p, 470, 1165):
                continue
            band = m in (4, 5, 17, 18)
            stripe = int(g / math.tau * 24) % 2
            sun = m % 4 == 3 and i % 3 == 0
            w.part = "bag"
            w.plate(p, W.unit(o * math.cos(a) + UP * math.sin(a)), np.cross(o, UP), (54, 6, 57 if r > 100 else 40),
                    GOLD if (band and (i + m) % 2) or sun else BLUE if (stripe and m % 3) or band else W.BLUE)
    for i in range(34):                                                      # the frill round the opening
        a = -0.95 + 1.87 * (i + 0.5) / 34
        r, y = shape(a)
        for e in (-1, 1):
            g = -math.pi / 2 + e * 0.68 * (1 - 0.35 * abs(a))
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(o * r + UP * y, 470, 1165):
                w.part = "frill"
                w.plate(o * r + UP * y, o, UP * math.cos(a) - o * math.sin(a), (27, 22, 45), GOLD)


def build(w):
    c = np.array([0.0, -850.0, -600.0])                                      # the basket, out in front, so that you can see who is in it
    for m in range(5):
        n = 30
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g) * 1.25, 0, math.sin(g) * 0.62])
            p = c + UP * (28 * m - 20) + o * (205 + 5 * m)
            if fits(p, 455, 1168):
                w.part = "basket"
                w.plate(p, W.unit(np.array([math.cos(g) * 0.62, 0, math.sin(g) * 1.25])), [-math.sin(g) * 1.25, 0, math.cos(g) * 0.62], (25, 13, 41), GOLD if (i + m) % 2 else W.BLUE)
    for i in range(-5, 6):
        for j in range(-2, 3):
            p = c + np.array([44.0 * i, -36, 44.0 * j])
            if (i / 5.8) ** 2 + (j / 2.7) ** 2 < 1 and fits(p, 455, 1168):
                w.part = "basket"
                w.plate(p, UP, X, (41, 10, 41), GOLD)
    for i in range(10):                                                      # the ropes
        g = math.tau * (i + 0.5) / 10
        a = c + np.array([math.cos(g) * 1.25, 0, math.sin(g) * 0.62]) * 222 + UP * 120
        b = np.array([math.cos(g) * 430, -600.0, math.sin(g) * 430])
        for m in range(9):
            p = a + (b - a) * (m + 0.5) / 9
            if fits(p, 470, 1165):
                w.part = "rope"
                w.plate(p, X if abs((b - a)[0]) < abs((b - a)[2]) else Z, b - a, (11, 11, np.linalg.norm(b - a) / 9 * 0.9), W.BLUE)
    s = c + np.array([20.0, 24, 0])
    k = 1.55
    u = W.unit(np.array([-0.95, 0, -0.35]))
    v = np.cross(UP, u)
    beast(w, s, UP, u, BEASTS, k, legs=52, neck=(30, 52), ears=20, nose=20, tail=((-14, -8), (-20, -26)), part="sheep", head_turn=0.8)
    for q in W.fibonacci(58):                                                # wool
        w.part = "wool"
        w.plate(s + (UP * (92 + 52 * q[1]) + u * (96 * q[0] - 6) + v * 54 * q[2]) * k, W.unit(u * q[0] / 96 + UP * q[1] / 52 + v * q[2] / 54), u, (33 * k, 22 * k, 33 * k), W.BLUE if (q[0] * 7 + q[1] * 5) % 1 < 0.82 else BEASTS)
    bird(w, c + np.array([-262.0, 124, -40]), np.array([-0.7, 0, -0.7]), 1.35, BEASTS, 0)
    bird(w, c + np.array([268.0, 124, -40]), np.array([0.75, 0, -0.65]), 1.4, BEASTS, 1)
    bag(w)
    d = np.array([-770.0, -330.0, -640.0])                                   # and the king, with a telescope, on a hill
    f = W.unit(np.array([0.75, 0, -0.35]))
    man(w, d, UP, f, GOLD, 1.35, ((0.9, 0.7), (0.9, 0.7)), hat=GOLD, part="king")
    for m in range(6):
        w.part = "king"
        w.plate(d + UP * 250 + f * (54 + 29 * m) - UP * 9 * m, UP, f - UP * 0.31, (20 + 4 * (m // 2), 20 + 4 * (m // 2), 27), BLUE if m % 2 else GOLD)
    for i in range(-3, 4):
        for j in (-1, 0, 1):
            p = d + np.array([44.0 * i, -14 - 2.2 * i * i, 44.0 * j])
            if fits(p, 455, 1168):
                w.part = "hill"
                w.plate(p, UP + X * 0.1 * i, X, (41, 13, 41), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bird", "sheep", "king", "wool", "basket", "frill", "bag", "rope", "hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -120, -1172], [0, -60, 0], 118),
    "who": eye([60, -560, -1030], [0, -760, -560], 104),
    "bag": eye([-900, 500, -560], [0, 100, 0], 108),
    "behind": eye([420, 300, 1080], [0, 40, 0], 110),
}
PARTS = {"nucleus": "Barrelorgan", "membrane": "Butterflies", "cytoplasm": ("Feather", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
