"""It went right through and out of the top, and he sat up and said good afternoon.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hewasnothimselfafterwards"
SEED = 2872
NAME = "He Was Never Late Before That"
DESCRIPTION = "He was in charge of the men who were making a railway. He was a very nice man, everybody said. You would put some powder down a hole in the rock, and then sand, and then you would tap it down with an iron bar. And he looked round, because somebody had said something. And there had not been any sand. The bar went in under his cheek and came out of the top of his head, and it came down a good way off, with a ting. It was longer than your leg. And he sat up. He rode into the town in a cart, writing in his book. He said to the doctor, here is business enough for you. And he got better. But he was rude. He had never been rude. He would make a plan and then he would not do it, and he would not wait, and his friends said that it was not him any more. So that was how they found out that there is a place for being nice in, and it is just behind your forehead. They always leave out the end. He went and drove a coach, with six horses, in Chile, for years, and you cannot do that unless you are very patient. He had the bar with him."
SUBJECT = "Phineas Gage 1848, tamping iron through the frontal lobe, prefrontal cortex and personality, Cavendish Vermont railroad blasting, John Harlow, stagecoach driver in Chile"
ORIGIN = {
    "maker": "an iron bar, and somebody who did not put the sand in",
    "today": "he has sat up, and he is asking what the time is",
    "needs": "a doctor, and there is one on his way with his hat on",
}
IRON, NICE, ROCK = W.TEAMS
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


def build(w):
    a = np.array([-330.0, -560.0, -700.0])                                   # it came down a good way off, with a ting
    d = W.unit(np.array([0.60, 0.98, 0.06]))
    e1, e2 = W.tangent_pair(d)
    up = np.array([-760.0, 90.0, -420.0])                                    # there it goes. It was longer than your leg
    for m in range(24):
        r = 40 if m < 17 else 40 - 5 * (m - 16)
        for i in range(8):
            g = math.tau * i / 8
            o = e1 * math.cos(g) + e2 * math.sin(g)
            p = up + d * 38 * m + o * r
            if fits(p, 440, 1168):
                w.part = "bar"
                w.plate(p, o, d, (math.tau * r / 8 * 0.9, 13, 35), IRON if m % 3 else W.BLUE)
    for m in range(13):                                                      # and the way that it went
        for i in range(6):
            g = math.tau * i / 6 + m
            o = e1 * math.cos(g) + e2 * math.sin(g)
            p = up - d * (50 + 36 * m) + o * (58 + 5 * m)
            if fits(p, 440, 1165) and p[1] > LOW + 20:
                w.part = "trail"
                w.plate(p, o, d, (10, 10, 27), IRON if m % 2 else W.BLUE)
    c = np.array([-130.0, LOW, -690.0])                                      # and he sat up and said good afternoon
    f = W.unit(np.array([0.45, 0, -0.9]))
    s = np.cross(UP, f)
    k = 2.6
    man(w, c - UP * 62 * k, UP, f, NICE, k, ((0.6, 1.0), (0.5, -0.3)), part="man")
    for i in range(10):                                                      # with a bandage
        g = math.tau * i / 10
        o = s * math.cos(g) + f * math.sin(g)
        w.part = "bandage"
        w.plate(c + UP * 135 * k + o * 33 * k, o, np.cross(UP, o), (24, 13, 50), W.BLUE)
    t = np.array([1.0, 0, 0.0])                                              # the railway that they were making. That is as far as it had got
    for i in range(-15, 5):
        z = -330 - 0.00022 * (62 * i) ** 2
        p = np.array([62.0 * i + 300, LOW - 6, 330.0 + 0.0002 * (62 * i) ** 2])
        if fits(p, 480, 1160):
            w.part = "sleeper"
            w.plate(p, UP, Z, (36, 22, 230), ROCK if i % 3 == 0 else W.BLUE)
            for e in (-1, 1):
                w.part = "rail"
                w.plate(p + Z * 66 * e + UP * 26, UP, X, (20, 24, 58), IRON)
    for x in range(-15, 16):                                                 # the rock, and they had cut a way through it
        for z in range(-13, 14):
            px, pz = 70.0 * x, 70.0 * z
            r = math.hypot(px, pz)
            wall = 0.0
            if pz > 420:
                wall = min(5, (pz - 420) / 70 + 1 + 1.2 * math.sin(px / 130.0))
            p0 = np.array([px, LOW - 40 + 34 * math.sin(px / 105.0 + pz / 170.0) * math.cos(pz / 90.0) * (abs(pz - 330) > 150), pz])
            if r > 1010:
                continue
            for m in range(int(1 + max(0, wall))):
                p = p0 + UP * 62 * m
                if fits(p, 480, 1165):
                    w.part = "rock"
                    n = UP + 0.34 * np.array([math.sin(3 * x + z), 0, math.cos(2 * z + x)]) if m == int(max(0, wall)) else -Z + 0.2 * X * math.sin(x * 2 + m)
                    w.plate(p, n, X, (68, 44, 60), ROCK if (x * 3 + z * 5 + m) % 7 == 0 else W.BLUE)
    for i in range(60):                                                      # bits of it, on their way up
        q = i * W.GOLDEN
        h = ((i * 0.7549) % 1)
        p = np.array([-470.0, LOW + 30, -640.0]) + UP * 330 * h + np.array([math.cos(q), 0, math.sin(q)]) * (30 + 190 * h) * ((i * 0.5698) % 1) ** 0.5
        if fits(p, 440, 1165):
            w.part = "bits"
            w.plate(p, [math.sin(i), 1, math.cos(2 * i)], [math.cos(i), 0.3, math.sin(i)], (31, 24, 38), ROCK)
    for j in range(3):                                                       # and then he drove a coach with six horses, in Chile, and you cannot do that unless you are patient
        for e in (-1, 1):
            c = np.array([270.0 + 215 * j, LOW + 4, -500.0 + 50 * j + 78 * e])
            if fits(c + UP * 40, 470, 1165):
                beast(w, c, UP, np.array([1.0, 0, 0.18]), IRON if (j + (e > 0)) % 2 else NICE, 1.12, legs=88, neck=(70, 70), ears=22, nose=44, tail=((-20, -8), (-14, -46)), part="horse", head_turn=0.0)
    c = np.array([20.0, LOW, 700.0])
    o = np.array([0.0, 0, -1.0])
    for i in range(6):                                                       # everybody else. Somebody had said something
        g = 2.2 + 0.36 * i
        q = np.array([math.sin(g), 0, -math.cos(g)])
        p = q * 560 + UP * (LOW + 8)
        man(w, p, UP, -q, NICE if i % 2 else IRON, 1.3, ((0.7, 1.0), (0.7, 0.9)) if i % 2 else ((0.5, 0.4), (0.2, -0.8)), hat=NICE, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bar", "bandage", "man", "horse", "rail", "sleeper", "trail", "bits", "rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -170, 0], 120),
    "him": eye([60, -330, -1110], [-150, -470, -640], 84),
    "bar": eye([-960, 380, -500], [-460, 260, -300], 104),
    "horses": eye([880, -200, -740], [360, -560, -380], 92),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "Rails", "cytoplasm": ("Sherd", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
