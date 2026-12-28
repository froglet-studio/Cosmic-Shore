"""It is a sword and it is as long as a bus and he is only borrowing it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "themeltingdoesnothurt"
SEED = 3042
NAME = "It Is Better If You Hit It a Lot"
DESCRIPTION = "It is a sword, and it was some sand. It was black sand, out of a river, and they put it in a big clay bath with some charcoal, and they did not go to bed for three days. And they break the bath! And there is a lump in the bottom, like something that a dragon did. And the old man looks at it and he says, this bit, and this bit. And he makes it hot, and he folds it over, like a letter. And there are two boys with big hammers, and he has got a little one, and he taps, and they hit where he tapped. And they fold it again. And again. It is only fourteen times. But every time it is twice as many, so there are sixteen thousand, in a thing that is as thin as my finger. And they are all still in there. You can see them, like the lines in wood. And then there is some mud. He paints it with mud, thick on the back and thin on the front, and it goes in the fire, and it goes in the water. And the front bit gets cold first, and it goes hard, and it wants to be bigger. So it pushes. And the sword bends! He did not bend it. It was straight when it went in. And he does that bit in the dark, so that he can see the colour. It has got to be the colour of the moon in February."
SUBJECT = "Japanese swordsmith folding tamahagane steel, tatara furnace, clay coating and quench giving the curve, hammer strikers"
ORIGIN = {
    "maker": "an old man with a very little hammer",
    "today": "it is the colour of the moon in February",
    "needs": "the mud to be thick on the back",
}
SWORD, SMITHS, FIRE = W.TEAMS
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
    T0 = W.unit(P(0, 0.16, 1))
    ex, ey = X, W.unit(P(0, 1, -0.16))
    def arc(g):
        return ex * math.cos(g) + ey * math.sin(g)
    a0, a1 = math.radians(-172), math.radians(62)                            # it was straight when it went in
    n = 96
    for i in range(n):
        u = (i + 0.5) / n
        g = a0 + (a1 - a0) * u
        o, t = arc(g), arc(g + math.pi / 2)
        tip = max(0, (u - 0.90) / 0.10)
        for j in range(9):                                                   # and the front bit gets cold first, and it goes hard
            v = (j + 0.5) / 9
            if v > 1 - tip ** 1.5 * 0.95:
                continue
            r = 545 + 290 * v
            wave = 0.60 + 0.10 * math.sin(i * 0.9) + 0.05 * math.sin(i * 0.37)
            col = W.BLUE if abs(v - wave) < 0.08 or j == 8 else (FIRE if v > wave else SWORD)
            half = 34 * (1 - v ** 2) + 6
            for e in (-1, 1):
                fill(w, o * r + T0 * half * e, T0 * e + o * 0.3, t, (26.5, 14, math.radians(234) * r / n * 0.92), col, "the sword", 424, 1172)
    for m in range(8):                                                       # they are all still in there. You can see them
        g = a0 - 0.018
        o, t = arc(g), arc(g + math.pi / 2)
        for j in range(8):
            q = o * (566 + 25 * j) + T0 * (0 if j > 5 else (-26 + 17 * (m % 4)))
        for j in range(8):
            fill(w, o * (556 + 36 * j) - t * (10 + 12 * m) + T0 * 5 * math.sin(m + j), t, T0, (10, 11, 70 - 6 * j), (W.BLUE, SWORD, FIRE, SWORD)[(j + m) % 4], "sixteen thousand", 424, 1172)
    for i in range(12):                                                      # the bit that you hold is not on it yet
        g = a0 - 0.13 - 0.028 * i
        o, t = arc(g), arc(g + math.pi / 2)
        for j in range(3):
            fill(w, o * (606 + 34 * j), T0, t, (31, 24, 17), W.BLUE if i in (4, 5) and j == 1 else SWORD, "the end of it", 424, 1172)
    G = -860.0
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 57 * i, 57 * j
            if math.hypot(x, z) > 830:
                continue
            fill(w, P(x, G - 12, z), UP, X, (54, 12, 54), W.BLUE if (i * 3 + j) % 7 == 0 else SMITHS, "floor", 424, 1172)
    av = P(60, G, -520)                                                      # he taps, and they hit where he tapped
    for j in range(5):
        wd = (150, 100, 90, 130, 180)[j]
        for i in range(4):
            for m in range(3):
                fill(w, av + P(-wd + (i + 0.5) * wd / 2, 24 + 42 * j, -54 + 54 * m), Z, UP, (wd / 2 * 0.92, 50, 39), SWORD if j < 4 else W.BLUE, "anvil", 424, 1172)
    for i in range(4):
        for m in range(3):
            fill(w, av + P(-70 + 46 * i, 226 + 17 * m, 0), UP, X, (74, 13, 43), FIRE if m != 1 else W.BLUE, "the lump", 424, 1172)
    man(w, av + P(-250, 0, 90), UP, W.unit(P(1, 0, -0.3)), SMITHS, 1.35, ((0.9, 0.3), (0.7, 0.7)), 0.3, part="the old man")
    for i in range(6):
        fill(w, av + P(-130 + 12 * i, 300 - 6 * i, 30), Z, X, (16, 16, 19), W.BLUE, "his little one", 424, 1172)
    for k, (dx, dz, up) in enumerate(((330, 60, 1.0), (180, 330, 0.75))):    # and there are two boys with big hammers
        c = av + P(dx, 0, dz)
        f = W.unit(P(-dx, 0, -dz))
        man(w, c, UP, f, SMITHS, 1.6, ((0.35, up), (0.35, up)), 0.45, part="two boys")
        a = c + (f * 20 + UP * 200) * 1.6
        d = W.unit(UP * 0.8 - f * 0.7) if k == 0 else W.unit(UP * 0.4 + f * 0.8)
        for i in range(11):
            fill(w, a + d * (24 * i - 30), np.cross(d, UP) + 0.01 * X, d, (18, 18, 23), W.BLUE, "big hammers", 424, 1172)
        hd = a + d * 250
        s = W.unit(np.cross(d, np.cross(UP, f)))
        for i in range(-2, 3):
            for e in (-1, 1):
                fill(w, hd + s * 38 * i + np.cross(d, s) * 21 * e, np.cross(d, s) * e, s, (62, 38, 36), SWORD if abs(i) < 2 else W.BLUE, "big hammers", 424, 1172)
    for k in range(130):                                                     # and he does that bit in the dark
        q = W.fibonacci(130)[k]
        if q[1] < -0.1:
            q = q * P(1, -1, 1)
        s = 90 + 620 * ((k * 0.7549) % 1) ** 0.8
        c = av + UP * 260 + q * s - UP * 0.0005 * s * s
        if c[1] < G + 10:
            continue
        fill(w, c, W.tangent_pair(q)[0], q - UP * 0.001 * s, (13, 13, 44 - 0.03 * s), FIRE if k % 4 else W.BLUE, "sparks", 424, 1172)
    fc = P(-640, -640, 520)                                                  # they did not go to bed for three days
    for k in range(5):
        for i in range(22):
            g = math.tau * i / 22
            r = 250 - 12 * k
            fill(w, fc + P(r * math.cos(g), -170 + 56 * k, r * math.sin(g)), P(math.cos(g), 0.2, math.sin(g)), UP, (math.tau * r / 22 * 0.9, 34, 52), SMITHS if (i + k) % 5 else W.BLUE, "a big clay bath", 424, 1172)
    for k in range(60):
        g = math.tau * ((k * 0.618) % 1)
        r = 200 * math.sqrt((k * 0.7549) % 1)
        hgt = (1 - r / 220) * 330
        for m in range(3):
            fill(w, fc + P(r * math.cos(g), 60 + hgt * (m + 0.4) / 3, r * math.sin(g)), P(math.cos(k), 0, math.sin(k)), UP + X * 0.2 * math.sin(k + m), (40 - 11 * m, 13, max(16, hgt / 3 * 0.85)), FIRE if m else W.BLUE, "the fire", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the lump", "his little one", "the old man", "two boys", "limb", "big hammers", "anvil", "sixteen thousand", "the sword", "the end of it", "a big clay bath", "the fire", "sparks", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 40, -1165], [0, 0, 0], 120),
    "anvil": eye([-420, -330, -1010], [60, -620, -300], 90),
    "end": eye([-1100, 60, -300], [-600, -100, 0], 92),
    "above": eye([260, 1060, -300], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Samurai", "membrane": "Skydragon", "cytoplasm": ("Threeatonce", "layers"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crayfish", "Charge", 2), ("Otter", "Mass", 2), ("Matamata", "Space", 4), ("Heron", "Time", 4), ("Carassius", "Space", 4))]
HIVES = []
