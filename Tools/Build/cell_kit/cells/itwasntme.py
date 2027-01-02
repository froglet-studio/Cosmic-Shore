"""It is a boy made of wood and he is telling a fib.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasntme"
SEED = 3099
NAME = "It Got Stuck in the Door"
DESCRIPTION = "He is a puppet and there are not any strings. And he was a log first, and it said ow when the man hit it. And the man made him, and before he had even done his feet he got kicked. And he has got a nose, and when he says a thing that is not true then it goes. And he said that he had lost his money, and it was in his pocket. And he said that he had lost it in the wood. And then he said that he had swallowed it, and he could not turn round in the room. And the fairy laughed so much. And then she got a thousand woodpeckers and they did it for her. And my dad says, what if he says my nose is going to grow now? And if it does then it was true, so it should not. And if it does not, then he fibbed. And I had to go and lie down. And there is a thing that is real. If you fib then your nose gets a bit cold, they did it with a camera that sees hot. Or it gets warm. They keep saying different. And babies do it when they are two, and it is a good sign! It means that they have worked out that you have got a head, and it has not got the same things in it as theirs. So it was not when he was good that he was a real boy. It was when he did the first fib."
SUBJECT = "Pinocchio's growing nose, Geppetto, woodpeckers, liar paradox, theory of mind in children"
ORIGIN = {
    "maker": "a man who had got a log",
    "today": "he has just said that he had swallowed it",
    "needs": "a thousand woodpeckers",
}
HAT, WOOD, BIRD = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    R = P(560, 585, 520)                                                     # he is made of wood
    for j in range(25):
        el = -1.40 + 0.117 * j
        n = max(6, round(math.tau * 550 * math.cos(el) / 70))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            o = q * R
            if o[2] < -90 and ((o[0] + 95) / 335) ** 2 + ((o[1] + 20) / 355) ** 2 < 1:           # you can see right in
                continue
            hair = o[1] > 120 and o[0] < 40
            grain = abs(math.sin(o[1] / 46 + 0.8 * math.sin(o[0] / 170))) < 0.24
            fill(w, o, W.unit(q / R), UP - q * q[1], (67, 4, 54), W.BLUE if grain else (HAT if hair else WOOD), "a boy made of wood", 446, 1130)
    for m in range(9):                                                       # with a pointed hat
        r = 330 - 36 * m
        n = max(5, round(math.tau * r / 66))
        c = P(-60 - 16 * m - 2.2 * m * m, 500 + 62 * m, 0)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, c + o * r, o + UP * 0.45, UP - o * 0.45, (math.tau * r / n * 0.92, 8, 62), W.BLUE if m == 0 else HAT, "his hat", 446, 1130)
    for i in range(7):
        fill(w, P(-250 - 50 * i, 640 + 58 * i - 5 * i * i, -190), Z, X * -0.65 + UP * (0.9 - 0.13 * i), (44 - 3 * i, 12, 60), BIRD if i % 2 else W.BLUE, "his hat", 446, 1130)
    ec = P(330, 150, -430)                                                   # and he is not looking at you
    en = W.unit(P(0.55, 0.12, -0.82))
    x, y = W.tangent_pair(en)
    for m in range(5):
        r = 12 + 23 * m
        n = max(4, round(math.tau * r / 28))
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, ec + en * 40 + o * r + (X * 22 + UP * 10 if m < 2 else 0 * X), en, o, (math.tau * r / n * 0.92, 18 + 12 * (m < 2), 22), HAT if m < 2 or m == 4 else W.BLUE, "his eye", 446, 1130)
    for i in range(6):
        fill(w, ec + P(-110 + 44 * i, 165 - 5 * (i - 3) ** 2 + 10 * i, 16 - 6 * i), en, X * 0.8 + UP * 0.3, (30, 18, 45), HAT, "his eye", 446, 1130)
    for i in range(9):                                                       # his mouth has got a hinge
        a = -0.7 + 0.16 * i
        fill(w, P(395 + 36 * math.cos(a) - 14 * i, -230 - 8 * i, -330 - 12 * i), W.unit(P(0.6, -0.1, -0.8)), P(-0.7, -0.35, -0.5), (30, 20, 40), HAT, "his mouth", 446, 1130)
    nz = [P(560, 0, -180), P(720, 26, -330), P(830, 10, -470), P(860, 70, -600)]            # and then it goes
    nz = [P(545, 20, -180), P(740, 0, -360), P(690, -150, -600), P(420, -340, -740), P(60, -430, -790), P(-320, -400, -790), P(-650, -270, -660), P(-850, -40, -430)]
    tube(w, nz, [84, 70, 58, 52, 46, 40, 34, 24], WOOD, "his nose", 11, 46, lambda t, g: W.BLUE if int(t * 3) % 5 else WOOD)
    L = len(nz) - 1
    def at(t):
        i = min(L - 1, int(t))
        return nz[i] + (nz[i + 1] - nz[i]) * (t - i)
    for k in range(9):                                                       # and it has got leaves on
        t = 1.8 + 0.55 * k
        a = at(t)
        sg = 1 if k % 2 else -1
        d = W.unit(P(0.2 * math.sin(k * 2), 0.8 * sg, -0.2 + 0.3 * math.cos(k)) + W.unit(at(t + 0.3 if t < 6.6 else t) - at(t - 0.3)) * 0.6)
        for i in range(3):
            fill(w, a + d * (58 + 34 * i), Z, d, (10, 10, 31), WOOD, "some twigs", 446, 1130)
        for h in (-1, 1):
            v = W.unit(d + UP * 0.2 + X * 0.9 * h)
            for i in range(3):
                fill(w, a + d * 150 + v * (22 + 28 * i), Z, v, ((26, 40, 22)[i], 11, 27), HAT if i != 1 else W.BLUE, "some twigs", 446, 1130)
    for k, t in enumerate((1.4, 2.4, 3.2, 4.1, 5.0, 5.8, 6.5)):            # and she got a thousand woodpeckers
        a = at(t)
        tg = W.unit(at(min(t + 0.2, 6.95)) - at(t - 0.2))
        sd = 1 if k % 3 else -1
        c = a + UP * sd * 118 - Z * 18
        up2 = UP * sd
        f = -up2 * 0.45 + tg * (0.9 if k % 2 else -0.9)
        f = W.unit(f)
        b = W.unit(up2 - f * (up2 @ f))
        s = np.cross(b, f)
        for q in W.fibonacci(34):
            fill(w, c + f * q[0] * 62 + b * q[1] * 36 + s * q[2] * 36, f * q[0] / 62 + b * q[1] / 36 + s * q[2] / 36, f, (22, 15, 26), W.BLUE if q[1] < -0.4 else BIRD, "some woodpeckers", 446, 1130)
        h = c + f * 74 + b * 26
        for q in W.fibonacci(16):
            fill(w, h + q * 27, q, W.tangent_pair(q)[0], (20, 10, 20), HAT if q @ b > 0.3 else BIRD, "some woodpeckers", 446, 1130)
        for i in range(3):
            fill(w, h + W.unit(f - up2 * 0.5) * (36 + 21 * i), b, W.unit(f - up2 * 0.5), (15 - 4 * i, 13 - 3 * i, 20), W.BLUE, "some woodpeckers", 446, 1130)
        for i in range(3):
            fill(w, c - f * (68 + 26 * i) - up2 * 0.2 * i * 20, b, f, (30 - 4 * i, 15, 25), BIRD, "some woodpeckers", 446, 1130)
    c = P(-520, -800, -360)                                                  # and the man made him
    f = W.unit(P(0.55, 0, -0.55))
    man(w, c, UP, f, BIRD, 1.75, ((0.8, 0.95), (0.75, 1.0)), 0.3, part="the man who made him")
    hd = c + UP * 1.75 * 184
    s = np.cross(UP, f)
    for i in range(-2, 3):
        for m in range(3 - abs(i)):
            fill(w, hd + f * 58 + s * 15 * i - UP * (30 + 19 * m), f, UP, (14, 11, 18), W.BLUE, "the man who made him", 446, 1130)
    for i in range(-2, 3):
        for m in range(4):
            fill(w, c + f * (56 + 3 * m) + s * 24 * i + UP * (222 - 38 * m), f, UP, (22, 11, 35), W.BLUE if m == 1 else HAT, "the man who made him", 446, 1130)
    tb = P(260, -790, -500)                                                  # that is his bench
    for i in range(-4, 5):
        for j in range(-1, 2):
            fill(w, tb + P(52 * i, 190, 52 * j), UP, X, (49, 10, 49), W.BLUE if (i + j) % 4 else WOOD, "a bench", 446, 1130)
    for i in (-4, 4):
        for j in (-1, 1):
            for m in range(4):
                fill(w, tb + P(48 * i, 20 + 42 * m, 48 * j), Z, UP, (20, 20, 39), W.BLUE, "a bench", 446, 1130)
    for i in range(7):                                                       # and a saw
        fill(w, tb + P(-60 + 34 * i, 232 + 3 * i, -30), Z, X, (40 - 3 * i, 9, 32), W.BLUE, "a saw", 446, 1130)
    for i in range(6):
        g = math.tau * i / 6
        fill(w, tb + P(-104 + 32 * math.cos(g), 236 + 32 * math.sin(g), -30), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (15, 22, 31), HAT, "a saw", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "some woodpeckers", "his nose", "some twigs", "his eye", "his mouth", "the man who made him", "limb", "a saw", "a bench", "his hat", "a boy made of wood")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nose": eye([-420, -120, -1090], [-160, -340, -760], 96),
    "face": eye([860, 220, -760], [240, 40, -240], 98),
    "bench": eye([60, -420, -1080], [-80, -660, -480], 96),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Mobiles", "cytoplasm": ("Shaving", "even"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Time", 1), ("VelvetWorm", "Mass", 4), ("Olm", "Space", 4), ("Cordylus", "Charge", 4), ("Myrmeleon", "Space", 4))]
HIVES = []
