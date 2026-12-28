"""It is a coat and it is made of tins and he can do a cartwheel.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fourhundredstrapsandahelper"
SEED = 3045
NAME = "He Can Do a Cartwheel in It"
DESCRIPTION = "Everybody says that they could not get up again. That is not true at all, he said, and he lay down on the floor and he got up. And he did a cartwheel! It is a suit, and it is made of steel, and it is his size, and it is nobody else's. If he had too much dinner he would not get in it. And it is all in little slices, like a prawn. There are about two hundred bits, and they all slide over each other. And his elbow has got a sort of a shell on it, and there is no gap, not anywhere, not even when he bends it. And it does not weigh very much. It does, but it is all spread out, it is on all of him, so that none of him has to carry it. It weighs the same as my cousin. And there has to be a boy. The boy does him up. It is all string and buckles and it takes a quarter of an hour, and he starts at the feet. And under it all he has got a sort of a padded pyjama. And he can not hear, and he can only see a slot. It is like looking at the world out of a letter box. And he was very hot. That is what got them, he said, it was not the swords. It was that there is no window. And he had an itch on his nose, and I got it with a straw."
SUBJECT = "a suit of plate armour, articulated lames, a squire arming a knight, padded doublet, visor slot"
ORIGIN = {
    "maker": "a man with two hundred bits, and a boy to do them up",
    "today": "everybody said that he could not",
    "needs": "a straw, for his nose",
}
ARMOUR, PLUME, FIELD = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 5.5, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    U = W.unit(P(0.50, -0.86, 0))                                            # and he did a cartwheel. That is the way that his head goes
    S = P(-U[1], U[0], 0)
    h = lambda a, b, c=0.0: S * a + U * b + Z * c
    prof = [(-430, 420), (-330, 400), (-200, 440), (0, 505), (180, 520), (330, 440), (430, 300)]
    rad = lambda s: float(np.interp(s, [a for a, _ in prof], [b for _, b in prof]))
    for i in range(18):                                                      # it is his size, and it is nobody else's
        s = -425 + 50 * i
        r = rad(s)
        n = round(math.tau * r / 54)
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = S * math.cos(g) - Z * math.sin(g)
            if -215 < s < 330 and math.sin(g) > 0.42:                        # that is where you can see in
                continue
            fill(w, U * s + o * P(1, 1, 0.94) * r, o, U + o * 0.10, (math.tau * r / n * 0.92, 5, 47), W.BLUE if i in (0, 5, 17) or k % 13 == 0 else ARMOUR, "two hundred bits", 424, 1172)
    hd = h(0, 640)
    for q in W.fibonacci(210):                                               # he can only see a slot
        loc = q @ U
        f = q @ -Z
        if abs(loc - 0.12) < 0.10 and f > 0.45:
            continue
        beak = 1 + 0.34 * max(0, f) ** 6
        fill(w, hd + q * 158 * beak, q, W.tangent_pair(q)[0], (41, 5.5, 41), W.BLUE if abs(loc - 0.12) < 0.2 and f > 0.2 else ARMOUR, "a letter box", 424, 1172)
    for k in range(4):
        ring(w, h(0, 470 + 22 * k), U, 176 - 10 * k, 22, (17, 24), W.BLUE if k == 1 else ARMOUR, "a letter box")
    for j in range(7):                                                       # and a feather
        for i in range(15):
            v = i / 14
            q = hd + U * (170 + 40 * math.sin(2.6 * v)) + S * (60 + 400 * v) * 1.0 + Z * (j - 3) * 24 * math.sin(math.pi * min(1, v + 0.25)) + UP * 160 * v * v
            fill(w, q, Z * 0.2 * (j - 3) + U, S + UP * 0.8 * v, (30, 13, 34), PLUME if (i + j) % 4 else W.BLUE, "a feather", 424, 1172)
    def lames(pts, radii, part, every):                                      # it is all in little slices, like a prawn
        tube(w, pts, radii, ARMOUR, part, 15, 36, lambda u, g: PLUME if int(u * every) % 5 == 4 else ARMOUR)
    for e in (-1, 1):
        sh = h(500 * e, 330)
        el = h(640 * e, 560 + 20 * e, -20)
        ha = P(-30 + 0 + 760 * (1 if e < 0 else 0) - 230 * (1 if e > 0 else 0), -880, -60) if False else h(560 * e, 850)
        lames([sh, el, h(610 * e, 830)], [128, 96, 74], "his arms", 5)
        for k in range(4):
            for i in range(13):
                g = -1.5 + 3.0 * i / 12
                o = W.unit(S * e * math.cos(g) + Z * math.sin(g))
                fill(w, sh + o * (150 - 6 * k) + U * (-70 + 40 * k), o, U, (36, 16, 44), ARMOUR if k % 3 else W.BLUE, "his shoulders", 424, 1172)
        for i in range(12):                                                  # and his elbow has got a sort of a shell on it
            g = math.tau * i / 12
            fill(w, el + S * e * 104 + (U * math.cos(g) + Z * math.sin(g)) * 52, S * e, U * math.cos(g) + Z * math.sin(g), (26, 15, 70), W.BLUE if i % 3 == 0 else ARMOUR, "a sort of a shell", 424, 1172)
        for k in range(5):                                                   # fingers
            a = h(610 * e, 850) + S * 26 * (k - 2)
            for i in range(3):
                fill(w, a + U * 28 * i + S * 7 * (k - 2) * i, Z, U, (22, 26, 25), ARMOUR if i < 2 else W.BLUE, "gauntlets", 424, 1172)
        hip = h(230 * e, -420)
        kn = h(500 * e, -640, -30)
        ft = h(740 * e, -800 + 10 * e)
        lames([hip, kn, ft], [172, 116, 82], "his legs", 5)
        d = W.unit(ft - kn)
        for i in range(12):
            g = math.tau * i / 12
            v = np.cross(d, Z)
            fill(w, kn - Z * 122 + (d * math.cos(g) + v * math.sin(g)) * 54, -Z, d * math.cos(g) + v * math.sin(g), (28, 15, 74), W.BLUE if i % 3 == 0 else ARMOUR, "a sort of a shell", 424, 1172)
        for i in range(7):
            fill(w, ft + d * 60 + v * (-60 + 34 * i) * (1 if e > 0 else -1), d, v, (84 - 8 * i, 40, 31), ARMOUR if i % 3 else W.BLUE, "his feet", 424, 1172)
    G = -935.0                                                               # there was a field
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 56 * i, 56 * j
            y = G + 12 * math.sin(i * 1.3) * math.cos(j * 1.1)
            fill(w, P(x, y, z), UP, X, (53, 8, 53), W.BLUE if (i * 5 + j * 3) % 11 == 0 else FIELD, "a field", 424, 1172)
    boy = P(-560, G + 20, -520)                                              # and there has to be a boy
    man(w, boy, UP, W.unit(P(0.8, 0, 0.3)), PLUME, 1.45, ((0.95, 1.0), (0.4, 0.2)), 0.2, part="a boy")
    for k, (x, z, ht) in enumerate(((-820, 330, 9), (-560, 700, 10), (0, 860, 11), (560, 700, 10), (830, 330, 9))):       # with tents
        c = P(x, G + 30, z)
        for j in range(ht):
            r = 170 * (1 - j / ht) + 16 if j > 3 else 150
            n = 12
            for i in range(n):
                g = math.tau * i / n
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c + o * r + UP * (24 + 48 * j), o + UP * (0.5 if j > 3 else 0), UP - o * (0.5 if j > 3 else 0), (math.tau * r / n * 0.92, 18, 46), (PLUME if k % 2 else FIELD) if i % 2 else W.BLUE, "tents", 424, 1172)
        for i in range(4):
            fill(w, c + UP * (48 * ht + 60) + X * (22 + 34 * i), Z, X, (46 - 11 * i, 10, 31), PLUME, "tents", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a letter box", "a feather", "a sort of a shell", "his shoulders", "gauntlets", "his feet", "two hundred bits", "his arms", "his legs", "a boy", "limb", "tents", "a field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 40, -1165], [0, 0, 0], 122),
    "slot": eye([560, -420, -900], [320, -560, 0], 88),
    "feet": eye([-420, 900, -640], [-200, 600, 0], 104),
    "behind": eye([200, 200, 1080], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Pinwheels", "cytoplasm": ("Hemming", "whorl"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
