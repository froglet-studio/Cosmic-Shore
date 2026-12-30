"""It is a round boat and it has got a donkey in it, and it only goes one way.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thedonkeygetstheridehome"
SEED = 3041
NAME = "It Can Not Go Home So They Sell It"
DESCRIPTION = "It is a boat, and it is as round as a bowl, and it is made of sticks with some skins stretched on, and they put it in at the top of the river. And it is full of wine. And there is a man on each side with a stick, and one of them pulls and the other one pushes, and it goes round and round, and it does not matter, it is a river, it knows where to go. And there is a donkey in it. He is standing up in the middle, with the jars. And he looks quite pleased. And I said, what is he for? And it goes all the way down to a great big city, for weeks and weeks. And they sell the wine. And then they sell the boat! They sell all of the sticks, and the straw. Because you can not go back up. It is a very strong river, and it is a round boat. There is not a front to it. So they take the skins off, and they fold them up, and they put them on the donkey. And they walk home. And the donkey carries the boat. So he had a ride, and then the boat has a ride. And a man came from Greece, and he saw that, and he had seen everything, and he said that after the city itself, it was the best thing in it."
SUBJECT = "Herodotus on the round skin boats of the Euphrates carrying wine and a donkey to Babylon, quffa, hides carried home"
ORIGIN = {
    "maker": "some sticks, and some skins, and a man at the top of the river",
    "today": "the donkey is having his ride",
    "needs": "somebody to buy the sticks",
}
BOAT, RIVER, WINE = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    prof = [(-640, 130), (-620, 330), (-560, 520), (-450, 670), (-310, 760), (-170, 790)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    arc = [P(b, a, 0) for a, b in prof]
    L = [0.0]
    for a, b in zip(arc, arc[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    for j in range(15):                                                      # it is as round as a bowl, and it is made of sticks
        s = L[-1] * (j + 0.5) / 15
        q0 = P(*[np.interp(s, L, [a[i] for a in arc]) for i in range(3)])
        q1 = P(*[np.interp(s + 6, L, [a[i] for a in arc]) for i in range(3)])
        r, y = q0[0], q0[1]
        n = round(math.tau * r / 56)
        sl = W.unit(q1 - q0) if j < 14 else P(0.1, 1, 0)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            t = o * sl[0] + UP * sl[1]
            rib = (i * 16 // n) != ((i - 1) * 16 // n)
            fill(w, o * r + UP * y, np.cross(t, np.cross(UP, o)), t, (math.tau * r / n * 0.92, 18, L[-1] / 15 * 0.92), W.BLUE if rib or j == 5 else BOAT, "the boat", 424, 1172)
    for m in range(2):
        ring(w, P(0, -140 + 34 * m, 0), UP, 800 - 6 * m, 84, (46, 32), BOAT if m else W.BLUE, "the rim")
    bs = P(-610, -420, -90)                                                 # and there is a donkey in it
    for i in range(6):
        for j in range(5):
            fill(w, P(-760 + 52 * i, -432, -260 + 58 * j), UP, X, (49, 16, 54), BOAT, "a floor for him", 424, 1172)
    beast(w, bs, UP, W.unit(P(0.45, 0, -0.9)), WINE, 2.6, legs=74, neck=(44, 72), ears=70, nose=44, tail=((-14, -40), (-16, -84)), part="the donkey", head_turn=0.35)
    def jar(c, k, dom, part):                                                # and it is full of wine
        pr = [(0, 12), (22, 38), (62, 60), (104, 56), (132, 28), (150, 20), (166, 30)]
        for a, b in zip(pr, pr[1:]):
            r = (a[1] + b[1]) / 2 * k
            n = max(6, round(math.tau * r / 40))
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + o * r + UP * (a[0] + b[0]) / 2 * k, o * (b[0] - a[0]) - UP * (b[1] - a[1]), UP * (b[0] - a[0]) + o * (b[1] - a[1]), (math.tau * r / n * 0.9, 13, math.hypot(b[0] - a[0], b[1] - a[1]) * k * 0.9), W.BLUE if a[0] == 104 else dom, part, 424, 1172)
    for i in range(9):
        g = -1.15 + 0.36 * i
        jar(P(640 * math.cos(g), -400, 640 * math.sin(g)), 1.35, WINE, "jars")
    for i in range(6):
        g = -0.85 + 0.42 * i
        jar(P(590 * math.cos(g), -190, 590 * math.sin(g)), 1.05, WINE, "jars")
    for e, g in ((-1, -2.45 + 0.75), (1, 2.35)):                             # and one of them pulls and the other one pushes
        o = P(math.cos(g), 0, math.sin(g))
        c = o * 735 + UP * -330
        f = W.unit(o + P(-o[2], 0, o[0]) * 0.6 * e)
        man(w, c, UP, f, RIVER, 1.75, ((0.95, 0.35), (0.95, 0.2)), 0.3, hat=True, part="with a stick")
        a = c + UP * 350 + f * 60
        b = c + f * 330 - UP * 420
        for i in range(20):
            q = a + (b - a) * (i + 0.5) / 20
            fill(w, q, np.cross(b - a, UP), b - a, (22 + (44 if i > 15 else 0), 18, np.linalg.norm(b - a) / 20 * 0.92), W.BLUE, "his stick", 424, 1172)
    for r in range(15):                                                      # it goes round and round, and it does not matter
        rr = 150 + 58 * r
        n = round(math.tau * rr / 62)
        for i in range(n):
            g = math.tau * i / n + 0.11 * r
            y = (-690 if rr < 560 else -690 + min(1, (rr - 560) / 260) * 270) + 15 * math.sin(5 * g + r)
            if rr > 640 and rr < 830:
                continue
            if 560 <= rr <= 640:
                y = -640
            q = P(rr * math.cos(g), y, rr * math.sin(g))
            o = P(math.cos(g), 0, math.sin(g))
            sw = (g * 5 / math.tau + r * 0.12) % 1 < 0.2
            fill(w, q, UP, o - P(-o[2], 0, o[0]) * 0.5, (52, 12, 52), W.BLUE if sw else RIVER, "the river", 424, 1172)
    for k, g in enumerate((0.35, 0.85, 1.35, 1.9, 2.5, 3.0)):                # and there is a great big city
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        big = k == 2
        for m in range(6 if big else 4):
            wd = (6 if big else 4) - m
            for i in range(-wd, wd + 1):
                q = o * 1000 + t * 40 * i + UP * (-330 + 62 * m)
                fill(w, q, o, UP, (37, 34, 56), BOAT if (i + m) % 4 else W.BLUE, "the city", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the donkey", "limb", "with a stick", "his stick", "jars", "the rim", "the boat", "a floor for him", "the river", "the city")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 300, -1130], [0, -40, 0], 120),
    "him": eye([-420, 240, -1000], [-560, -160, 0], 90),
    "above": eye([360, 1040, -330], [0, -100, 0], 108),
    "city": eye([-100, 200, -760], [0, 40, 900], 116),
}
PARTS = {"nucleus": "Pancakeday", "membrane": "Bulrushes", "cytoplasm": ("Grain", "streams"), "sky": "Nightfishers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
