"""It is pink and it is as long as the kitchen and it is still hot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "pullitforty"
SEED = 3030
NAME = "It Was Brown and They Pulled It Until It Was White"
DESCRIPTION = "It is sugar. It is only sugar, and it was in a pan, and it was brown, and you could see through it, and it was hotter than a chip. And he pours it out, and he picks it up! With his hands. And he hangs it on a hook, on the wall. And he pulls it. It comes down and down, like a sleeve, and just when it is going to touch the floor he chucks it over the hook again and he pulls it. And he does it again. And it goes gold. And it goes white. And I said, what have you put in it? And he said, nothing. It is only air. Every time he folds it, he gets a bit of the outside in, and then he makes it twice as thin, and it is twice as many. And if you do that twenty times then there are a million. He has only folded it twenty times and there is a million of them in there. They are all little pipes, as long as the sweet, and thin as a spider. So the light can not get through any more. That is all that white is. It is the light getting lost. And then he pulls it out thin, and there is an old lady with scissors, and she turns it, and she cuts, and she turns it. And they are all the shape of a little cushion."
SUBJECT = "sugar pulling on a hook, taffy or humbugs, folding doubles layers and traps air, aeration turns toffee white"
ORIGIN = {
    "maker": "a man with very hard hands, and a hook",
    "today": "he has folded it twenty times, and there are a million in there",
    "needs": "an old lady with some scissors",
}
SUGAR, STRIPE, SHOP = W.TEAMS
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
    top, end = P(0, 985, 0), P(0, -700, -330)
    n = 15
    for e in (-1, 1):                                                        # it comes down and down, like a sleeve
        for k in range(n):
            a = -1.25 + 1.72 * k / (n - 1)
            for i in range(52):
                u = (i + 0.5) / 52
                wide = math.sin(math.pi * u ** 0.86) ** 0.62
                r = 60 + 455 * wide
                mid = top + (end - top) * u
                tw = a + 0.8 * math.sin(math.pi * u) * (0.35 if e > 0 else -0.35)
                f = lambda v: top + (end - top) * v + P(e * math.cos(tw), 0, -math.sin(tw)) * (60 + 455 * math.sin(math.pi * min(0.999, max(0.001, v)) ** 0.86) ** 0.62)
                q = f(u)
                t = f(min(1, u + 0.01)) - f(max(0, u - 0.01))
                o = P(e * math.cos(tw), 0, -math.sin(tw))
                L = np.linalg.norm(t) / 0.02 / 52
                fat = 22 + 0.092 * r
                fill(w, q, o, t, (fat, 24, L * 0.9), STRIPE if k % 5 == 2 else (W.BLUE if k % 5 == 4 else SUGAR), "sugar", 424, 1172)
    for i in range(15):                                                      # and he hangs it on a hook, on the wall
        g = math.pi * (-0.15 + 1.25 * i / 14)
        fill(w, P(0, 1030, 30) + P(0, -82 * math.sin(g), -82 * math.cos(g)), P(0, -math.sin(g), -math.cos(g)), P(0, -math.cos(g), math.sin(g)), (44, 30, 24), W.BLUE, "hook", 424, 1172)
    for i in range(-5, 6):
        for j in range(3):
            fill(w, P(58 * i, 900 + 58 * j, 330), Z, UP, (54, 26, 54), SHOP if (i + j) % 2 else W.BLUE, "wall", 424, 1172)
    G = -860.0
    c = P(0, G, -470)                                                        # and he pulls it
    man(w, c + P(-250, 0, 60), W.unit(P(-0.34, 1, 0)), W.unit(P(1, 0, 0.12)), SHOP, 1.9, ((0.9, 0.95), (0.9, 0.8)), 0.55, hat=True, part="he pulls it")
    lady = P(520, G, -330)                                                   # there is an old lady with scissors, and she turns it, and she cuts
    man(w, lady, UP, W.unit(P(-0.6, 0, -0.8)), STRIPE, 1.35, ((0.8, 0.5), (0.8, 0.5)), 0.2, part="the old lady")
    bun = lady + UP * 266
    for q in W.fibonacci(18):
        fill(w, bun + q * 25, q, W.tangent_pair(q)[0], (18, 11, 18), W.BLUE, "the old lady", 424, 1172)
    s0 = P(330, -560, -560)
    for e in (-1, 1):                                                        # big ones
        d = W.unit(P(-0.86, 0.42 * e, -0.12))
        for i in range(9):
            fill(w, s0 + d * (24 * i + 8), Z, d, (30 - 2.6 * i, 14, 23), W.BLUE, "scissors", 424, 1172)
        ring(w, s0 - d * 74 + P(0, 0, 0), Z, 40, 10, (13, 20), SHOP, "scissors")
    rope = [P(60, -720, -430), P(180, -640, -540), P(330, -566, -590)]
    tube(w, rope, [40, 30, 24], SUGAR, "the thin end", 8, 30, lambda u, g: STRIPE if int((g + 3 * u) / math.tau * 4) % 2 else SUGAR)
    for k in range(86):                                                      # and they are all the shape of a little cushion
        t = (k * 0.7549) % 1
        g = math.tau * ((k * 0.618) % 1)
        r = 180 + 640 * t
        q = P(120 + r * math.cos(g) * 0.9, G + 62 + 34 * ((k * 0.5698) % 1), -60 + r * math.sin(g) * 0.9)
        a = W.unit(P(math.cos(k), 0.25 * math.sin(k * 1.7), math.sin(k)))
        nn = W.unit(np.cross(a, P(math.sin(k), 0.3, -math.cos(k))))
        for m in (-1, 0, 1):
            fill(w, q + a * 22 * m, nn, a, (46 if m == 0 else 40, 38 if m == 0 else 24, 20), STRIPE if m == 0 else (SUGAR if k % 3 else W.BLUE), "humbugs", 424, 1172)
    for i in range(-14, 15):                                                 # a marble table
        for j in range(-14, 15):
            x, z = 60 * i, 60 * j
            if math.hypot(x, z) > 850:
                continue
            fill(w, P(x, G - 8, z), UP, X, (56, 10, 56), SHOP if (i + j) % 2 else W.BLUE, "floor", 424, 1172)
    for k in range(64):                                                      # it is only air
        q = W.fibonacci(64)[k]
        rr = 700 + 330 * ((k * 0.7549) % 1)
        c1 = q * rr
        if c1[1] < -560 or abs(c1[0]) < 200 and c1[2] < 0:
            continue
        for v in W.fibonacci(6):
            fill(w, c1 + v * 17, v, W.tangent_pair(v)[0], (17, 9, 17), W.BLUE if k % 2 else SUGAR, "air", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "scissors", "the thin end", "he pulls it", "the old lady", "limb", "hook", "sugar", "humbugs", "wall", "floor", "air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1165], [0, 0, 0], 118),
    "pull": eye([-420, -420, -1000], [60, -560, -300], 92),
    "side": eye([1000, 260, -440], [0, 0, 0], 108),
    "under": eye([240, -760, 640], [0, 160, 0], 108),
}
PARTS = {"nucleus": "Strongman", "membrane": "Longspoon", "cytoplasm": ("Balloon", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lycosa", "Time", 4), ("Porcupine", "Charge", 2), ("Sidewinder", "Time", 3), ("Chlamyphorus", "Mass", 4), ("Bactrianus", "Space", 2))]
HIVES = []
