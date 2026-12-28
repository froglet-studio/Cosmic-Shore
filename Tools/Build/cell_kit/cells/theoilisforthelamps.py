"""It is a rock and it has got a door in it, if you know what to say.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theoilisforthelamps"
SEED = 3104
NAME = "He Said Every Other Kind of Seed"
DESCRIPTION = "It is a rock, and you say the word to it, and it opens. There were forty of them on horses, and he was up a tree. And he heard it. So he went in, and it was all gold, and he took a bit of it on his donkey and nobody would ever have known. And his brother found out and he went in as well. And the door shut. And there was so much gold that he forgot the word! He knew that it was a seed. He said barley, and he said beans, and he said all of the ones he could think of, and they came home. And then the man brought some jars to the house, and he said they are full of oil, can they stay in your yard. And there was one jar with oil. And there was a girl who worked there and the lamp had gone out, and she went to get some, and the jar said, is it time yet. And she said, not yet. She did not even jump. She went to all of them and she said it, not yet, not yet. And she did the whole thing on her own after that, twice. And it is called after him! He was up a tree. It was in none of the old books, either. There was a man from Aleppo who told it to somebody in Paris, and that one wrote it down and he did not say who had told him. It was in his diary that nobody read. So they did find out. It only took them about two hundred years and somebody looking for something else."
SUBJECT = "Ali Baba and the Forty Thieves, open sesame, Morgiana and the oil jars, cave of treasure, Hanna Diyab and Galland"
ORIGIN = {
    "maker": "forty people who did not want to carry it",
    "today": "she has done eleven of them and she is not tired",
    "needs": "oil, for the lamp",
}
ROCK, JAR, GOLD = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    r2 = np.random.default_rng(7)
    for i, q in enumerate(W.fibonacci(420)):                                 # it is a rock
        o = q * P(1.0, 0.92, 1.0)
        if q[2] < -0.42 and q[1] > -0.75 or q[1] < -0.72:
            continue
        r = 640 + 70 * math.sin(3 * q[0] + 2 * q[1]) + 50 * math.sin(5 * q[1] + 4 * q[2])
        fill(w, o * r, q + 0.22 * r2.normal(size=3), W.tangent_pair(q)[0], (96, 8, 92), W.BLUE if i % 4 == 0 else ROCK, "it is a rock", 446, 1130)
    for i in range(34):                                                      # and it opens
        a = -0.22 * math.pi + 1.44 * math.pi * i / 33
        o = P(math.cos(a), math.sin(a), 0)
        for h in range(2):
            fill(w, o * (560 + 74 * h) - Z * (330 - 60 * h), o - Z * 0.5, np.cross(Z, o), (74, 26, 62), W.BLUE if (i + h) % 4 == 0 else ROCK, "the way in", 446, 1130)
    dn, da = W.unit(P(0.80, 0, -0.60)), W.unit(P(-0.60, 0, -0.80))           # that is the door
    for i in range(-4, 5):
        for j in range(-6, 7):
            if (i / 4.6) ** 2 + (max(j, 0) / 6.6) ** 2 > 1:
                continue
            fill(w, P(-760, 40, -480) + da * 56 * i + UP * 62 * j, dn, UP, (53, 36, 58), JAR if abs(i) < 2 and abs(j) < 3 else (W.BLUE if (i + j) % 3 == 0 else ROCK), "that is the door", 446, 1130)
    for i in range(330):                                                     # and there was so much that he forgot the word
        g = i * W.GOLDEN
        r = 640 * ((i * 0.7549) % 1) ** 0.5
        x, z = r * math.cos(g), -120 + r * 0.95 * math.sin(g)
        h = 150 * math.exp(-((x - 60) ** 2 + (z + 250) ** 2) / 160 ** 2 / 2)
        fill(w, P(x, -520 + h - 0.12 * abs(x), z), UP + 0.5 * r2.normal(size=3), X + 0.3 * r2.normal(size=3), (46, 12, 46), W.BLUE if i % 4 == 0 else GOLD, "all gold", 446, 1130)
    for k, (x, z) in enumerate(((-560, -560), (-400, -700), (-215, -790), (-20, -830), (180, -800), (375, -720), (560, -590))):     # and there was one with oil
        c = P(x, -600, z)
        for m in range(8):
            rr = (46, 74, 92, 98, 94, 78, 54, 62)[m]
            n = 12
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, c + UP * 32 * m + v * rr, v, UP, (math.tau * rr / n * 0.9, 13, 30), W.BLUE if m == 5 else JAR, "some jars", 446, 1130)
        up = 74 if k in (1, 4) else 16
        for i in range(-1, 2):
            fill(w, c + UP * (244 + up), UP + X * 0.25 * (up > 20), X, (92, 13, 32), GOLD, "some jars", 446, 1130) if i == 0 else fill(w, c + UP * (244 + up) + Z * 31 * i, UP + X * 0.25 * (up > 20), X, (70, 13, 27), GOLD, "some jars", 446, 1130)
        if up > 20:                                                          # is it time yet
            for e in (-1, 1):
                fill(w, c + P(19 * e, 268, -30), -Z, UP, (20, 12, 26), W.BLUE, "is it time yet", 446, 1130)
            for q in W.fibonacci(24):
                if q[1] > -0.2:
                    fill(w, c + UP * 252 + q * 44, q, W.tangent_pair(q)[0], (24, 11, 24), ROCK, "is it time yet", 446, 1130)
    c = P(170, -560, -560)                                                   # not yet, she said
    f = W.unit(P(-0.35, 0, -0.94))
    man(w, c + UP * 90, UP, f, GOLD, 2.0, ((0.95, 0.15), (0.8, 0.75)), 0.4, part="not yet")
    s = np.cross(UP, f)
    for m in range(6):
        rr = 46 + 9 * m
        for i in range(10):
            a = math.tau * i / 10
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (250 - 34 * m) + v * rr, v, UP, (math.tau * rr / 10 * 0.9, 10, 33), JAR if m % 3 else W.BLUE, "not yet", 446, 1130)
    lp = c + UP * 90 + (f * 66 * 0.8 + UP * 200 + s * 44) * 2.0
    for q in W.fibonacci(22):
        fill(w, lp + q * P(46, 24, 46), q, UP + X * 0.01, (24, 11, 24), W.BLUE, "the lamp", 446, 1130)
    for i in range(4):
        fill(w, lp + UP * (44 + 24 * i), Z, UP, (28 - 7 * i, 24 - 6 * i, 25), GOLD, "the lamp", 446, 1130)
    t0 = P(800, -560, -240)                                                  # and he was up a tree
    for i in range(16):
        fill(w, t0 + UP * 50 * i - X * 3.4 * i * i * 0.6, Z, UP - X * 0.05 * i, (58 - 2 * i, 58 - 2 * i, 47), W.BLUE if i % 3 == 0 else ROCK, "a tree", 446, 1130)
    for (dx, dy, dz) in ((-170, 640, -60), (40, 700, 40), (-60, 800, -40), (-250, 760, 60)):
        for q in W.fibonacci(46):
            fill(w, t0 + P(dx, dy, dz) * P(1, 1, 1) + q * P(118, 84, 118), q, W.tangent_pair(q)[0], (44, 12, 44), W.BLUE if q[1] < -0.3 else ROCK, "a tree", 446, 1130)
    sit(w, t0 + P(-200, 500, -110), P(-0.7, 0, -0.7), GOLD, 1.35, ((0.7, 0.5), (0.7, 0.2)), "he was up a tree")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "is it time yet", "he was up a tree", "limb", "the lamp", "not yet", "some jars", "that is the door", "all gold", "the way in", "a tree", "it is a rock")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jars": eye([-120, -260, -1130], [-60, -470, -640], 90),
    "tree": eye([560, 160, -1040], [600, 120, -300], 88),
    "above": eye([-300, 1040, -380], [0, -220, -100], 104),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Keys", "cytoplasm": ("Guidinglight", "even"), "sky": "Askmein"}
FLORA = [
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Time", 3), ("Badger", "Mass", 4), ("Fox", "Time", 2), ("Ichneumon", "Charge", 4), ("Rootvole", "Time", 3))]
HIVES = []
