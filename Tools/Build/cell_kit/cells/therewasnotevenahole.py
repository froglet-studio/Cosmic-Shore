"""It knocked down eighty million trees, and there was nothing there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasnotevenahole"
SEED = 2883
NAME = "Whatever It Was, It Had Gone"
DESCRIPTION = "He was having his breakfast on the porch, and the sky came in two. That is what he said. It was forty miles away, and it was so hot that he thought his shirt was on fire, and then it threw him off the chair. All of the trees went over. There were eighty million of them. A long way off the ground shook, and in London you could read your newspaper outdoors at midnight, and nobody knew why. And nobody went to look. It was in a bog, and there were a great many mosquitoes. It was nineteen years. Then a man went, with a horse, and he climbed up a hill, and as far as you could see they were all lying down, and they were all pointing at him. He walked in to where they were pointing from. He was going to find the most enormous hole. And there was not one. There were trees, in the middle, and they were standing up. They had got no branches on, they were like poles, because it had come from right on top of them. It had never landed. It was a lump of something as big as a street, and it had burst, up in the air. He looked for bits of it until he was old."
SUBJECT = "Tunguska event 1908, airburst of an asteroid, flattened Siberian forest in a radial pattern, butterfly shape, Leonid Kulik expedition 1927, standing telegraph pole trees, no crater"
ORIGIN = {
    "maker": "something as big as a street, that never landed",
    "today": "somebody has climbed up a hill to look, after nineteen years",
    "needs": "a hole, and there is not one",
}
FIRE, TREE, LOOKING = W.TEAMS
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
LOW = -640.0


def ground(x, z):
    return LOW + 26 * math.sin(x / 170.0 + 1) * math.cos(z / 200.0) + 150 * math.exp(-((x + 560) ** 2 + (z + 560) ** 2) / 170.0 ** 2)


def build(w):
    n = 0
    for i in range(520):                                                     # eighty million trees, and they were all lying down
        g = i * W.GOLDEN
        r = 250 + 800 * math.sqrt((i + 0.5) / 520)
        o = np.array([math.sin(g), 0, -math.cos(g)])
        wing = 0.80 + 0.26 * abs(math.sin(g - 0.35))                         # they lay in the shape of a butterfly
        if r > 1040 * wing:
            continue
        x, z = o[0] * r, o[2] * r
        if math.hypot(x + 560, z + 560) < 170:
            continue
        a = W.unit(o + 0.16 * np.cross(UP, o) * math.sin(5.3 * i))
        long = 118 + 46 * ((i * 0.7549) % 1)
        base = np.array([x, ground(x, z) + 24, z]) - a * long * 0.5
        d = W.unit(a + UP * (0.10 + 0.10 * math.sin(3 * i)))
        s = np.cross(d, UP)
        k = 4
        for m in range(k):
            p = base + d * long * (m + 0.5) / k
            if fits(p, 440, 1165):
                w.part = "trunk"
                w.plate(p, UP, d, (21 - 4 * m, 19 - 3 * m, long / k * 0.93), TREE if (i % 3 == 0) or m == 0 else W.BLUE)
        for m in range(3):                                                   # with what was left of the branches
            for e in (-1, 1):
                p = base + d * long * (0.50 + 0.17 * m) + s * e * (24 - 5 * m) + UP * 8
                if fits(p, 440, 1165) and (i + m) % 2:
                    w.part = "branch"
                    w.plate(p, UP, d * 0.8 + s * e, (9, 8, 34 - 7 * m), TREE if i % 2 else W.BLUE)
        if i % 4 == 0:                                                       # and its roots in the air
            for j in range(5):
                q = math.tau * j / 5
                v = s * math.cos(q) + np.cross(s, d) * math.sin(q)
                p = base - d * 8 + v * 24
                if fits(p, 440, 1165):
                    w.part = "root"
                    w.plate(p, d, v, (12, 10, 34), LOOKING if i % 8 == 0 else W.BLUE)
    for i in range(46):                                                      # but in the middle they were standing up, like poles
        g = i * W.GOLDEN
        r = 225 * math.sqrt((i + 0.5) / 46)
        x, z = r * math.sin(g), -r * math.cos(g)
        lean = np.array([0.10 * math.sin(3 * i), 1, 0.10 * math.cos(2 * i)])
        for m in range(5):
            p = np.array([x, LOW - 30, z]) + W.unit(lean) * (20 + 41 * m)
            if fits(p, 440, 1165):
                w.part = "pole"
                w.plate(p, Z, lean, (17 - 2 * m, 17 - 2 * m, 38), TREE if m % 2 else W.BLUE)
    for i in range(760):                                                     # the ground. It is only a bog
        g = i * W.GOLDEN
        r = 1000 * math.sqrt((i + 0.5) / 760)
        x, z = r * math.sin(g), -r * math.cos(g)
        p = np.array([x, ground(x, z) - 17, z])
        if fits(p, 440, 1150):
            w.part = "ground"
            w.plate(p, UP + 0.2 * np.array([math.sin(i), 0, math.cos(i)]), [math.cos(g), 0, math.sin(g)], (54, 11, 44), W.BLUE)
    for i, q in enumerate(W.fibonacci(420)):                                 # and the sky came in two
        crack = abs(q[0] * 0.92 - q[1] * 0.25 + 0.12 * math.sin(9 * q[1]) + 0.08 * math.sin(23 * q[1]))
        if q[1] < -0.12:
            continue
        r = 520 + 520 * ((i * 0.7549) % 1) ** 1.3
        near = 1 - (r - 520) / 520
        if crack > 0.16 + 0.24 * near:
            continue
        p = q * r
        if fits(p, 440, 1165):
            w.part = "fire"
            w.plate(p, W.tangent_pair(q)[0], q, (21 + 14 * near, 13, 62 + 40 * near), FIRE)
    for i in range(210):                                                     # it burst, up in the air
        q = W.fibonacci(210)[i]
        for m in range(2):
            p = q * (470 + 62 * m + 60 * ((i * 0.5698) % 1))
            if fits(p, 440, 1165) and q[1] > -0.75 and (i + m) % 3:
                w.part = "burst"
                w.plate(p, W.tangent_pair(q)[0], q, (24 - 8 * m, 13, 48), FIRE if m == 0 and i % 2 else W.BLUE)
    hill = np.array([-560.0, ground(-560, -560) + 8, -560.0])                # somebody has climbed up a hill to look
    man(w, hill, UP, np.array([0.7, 0, 0.7]), LOOKING, 1.3, ((0.5, 0.9), (0.3, -0.5)), hat=LOOKING, part="man")
    h = hill + np.array([-128.0, -34, 90])
    beast(w, h, UP, np.array([0.8, 0, 0.6]), LOOKING, 0.9, legs=88, neck=(70, 70), ears=22, nose=44, tail=((-20, -8), (-14, -46)), part="horse", head_turn=0.0)
    c = np.array([700.0, ground(700, -330) + 6, -330.0])                     # he was having his breakfast on the porch
    for x in range(-2, 3):
        for z in range(-2, 3):
            w.part = "hut"
            w.plate(c + np.array([44.0 * x, 14, 44.0 * z]), UP, X, (41, 13, 41), W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            for z in range(-2, 3):
                w.part = "hut"
                w.plate(c + np.array([108.0 * e, 38 + 32 * m, 44.0 * z]), X, Z, (29, 17, 42), LOOKING if m % 2 else W.BLUE)
        for m in range(4):
            for z in range(-3, 4):
                w.part = "roof"
                w.plate(c + np.array([(112.0 - 31 * m) * e, 168 + 27 * m, 40.0 * z]), UP + X * e * 0.87, Z, (39, 11, 37), LOOKING if m == 3 or z % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "horse", "hut", "roof", "pole", "fire", "burst", "trunk", "root", "branch", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1168], [0, -130, 0], 120),
    "hill": eye([-860, -260, -760], [0, -560, 0], 100),
    "above": eye([120, 1120, -240], [0, -240, 0], 108),
    "middle": eye([620, -330, 760], [0, -520, 0], 100),
}
PARTS = {"nucleus": "Mindtheback", "membrane": "Lightning", "cytoplasm": ("Meteors", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
