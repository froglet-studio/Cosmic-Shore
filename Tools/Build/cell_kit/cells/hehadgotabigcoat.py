"""It is a garden with a wall and it has only got winter in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotabigcoat"
SEED = 3184
NAME = "It Would Not Be Spring in There"
DESCRIPTION = "They used to go in after school. It had got soft grass, and it had got twelve peach trees, and he was not there, he was at his friend's, he had been there for seven years. And then he came back. And he said, what are you doing here, and they ran. And he built a wall all the way round and he put up a sign. And after that it did not get to be spring. It did everywhere else. But the snow liked it in there, and the frost did all the trees silver, and they asked the north wind to stay, and he wore furs and he knocked all the chimney pots off, and then they asked the hail. And he looked out of the window and he said, it is very late this year. And one morning he heard a bird. And there was a hole in the wall, a little one, and they had all got in, and there was one in every tree, and every tree was so pleased that it had gone pink. Only not the one in the corner. There was a little boy and he could not reach. And he went out in his big boots and he picked him up and he put him in it. And then he got a big axe and he knocked the wall down. My friend's got a gate and it has got a number on it. I know what the number is."
SUBJECT = "The Selfish Giant, Oscar Wilde, walled garden stuck in winter, children in the blossom trees"
ORIGIN = {
    "maker": "seven years round at a friend's",
    "today": "it is spring everywhere but the corner",
    "needs": "a hole in the wall, only a little one",
}
GIANT, WALL, BLOSSOM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def tree(b, tp, r, boughs, dm, bare=False):                              # there was one in every tree
        tube(w, [b, (b + tp) / 2 + P(20, 0, 0), tp], [r * 1.25, r, r * 0.8], WALL if bare else W.BLUE, "every tree was so pleased", 9, 50, lambda t, g: (WALL if g % 3 else W.BLUE) if bare else (GIANT if g % 4 == 0 else W.BLUE))
        for q in boughs:
            q = P(*q)
            tube(w, [tp, (tp + q) / 2 + UP * 40, q], [r * 0.7, r * 0.5, r * 0.32], WALL if bare else W.BLUE, "every tree was so pleased", 7, 46, lambda t, g: WALL if bare and g % 3 else W.BLUE)
            if not bare:
                for i, v in enumerate(W.fibonacci(46)):
                    p = q + v * 118 * (0.9 + 0.14 * math.sin(5 * i))
                    if 480 < np.linalg.norm(p) < 1112:
                        fill(w, p, v + 0.3 * P(math.sin(i), math.cos(2 * i), 0), W.tangent_pair(v)[i % 2], (54, 14, 54), W.BLUE if i % 7 == 0 else dm, "it had gone pink", 446, 1130)
    big = [(math.cos(a) * 610, 90 + 560 * math.sin(a), 130 - 160 * math.cos(2 * a)) for a in (-0.15, 0.35, 0.85, 1.35, 1.85, 2.35, 2.85, 3.3)]
    big += [(math.cos(a) * 470, 500 + 60 * math.sin(3 * a), 470 * math.sin(a)) for a in (0.7, 1.6, 2.5)] + [(180, 700, -330), (-220, 690, -330)]
    tree(P(60, -880, 470), P(0, -430, 510), 100, big, BLOSSOM)
    c = P(-500, -880, -420); f = W.unit(P(0.75, 0, -0.62)); s = np.cross(UP, f)                   # he went out in his big boots
    man(w, c, UP, f, GIANT, 4.0, ((0.75, 0.9), (0.75, 0.9)), 0.12, part="he had got a big coat")
    for m in range(9):
        r = 118 + 13 * m
        for i in range(17):
            a = math.tau * (i + 0.5 * (m % 2)) / 17
            v = f * math.cos(a) + s * math.sin(a)
            if v @ f > 0.93 and m > 2:
                continue
            q = c + UP * (590 - 56 * m) + v * r
            if 470 < np.linalg.norm(q) < 1112:
                fill(w, q, v, UP, (math.tau * r / 17 * 0.92, 18, 52), W.BLUE if m == 8 or m == 3 else GIANT, "he had got a big coat", 446, 1130)
    hd = c + UP * 4.0 * 186
    for i in range(-3, 4):
        for m in range(4 - abs(i) // 2):
            fill(w, hd + f * (118 - 5 * i * i) + s * 34 * i - UP * (52 + 40 * m), f + s * 0.25 * i, UP, (31, 20, 38), W.BLUE if (i + m) % 3 else GIANT, "he had got a big coat", 446, 1130)
    for e in (-1, 1):
        for i in range(3):
            fill(w, hd + f * 122 + s * e * (26 + 20 * i) + UP * (46 + 6 * i), f, s, (17, 22, 19), WALL, "he had got a big coat", 446, 1130)
        fill(w, hd + f * 126 + s * e * 42 + UP * 14, f, UP, (24, 24, 26), WALL, "he had got a big coat", 446, 1130)
    for m in range(5):
        for i in range(15):
            a = math.tau * i / 15; v = f * math.cos(a) + s * math.sin(a); r = 150 if m == 0 else 116 - 9 * m
            q = hd + UP * (92 + 40 * m) + v * r
            if np.linalg.norm(q) < 1112:
                fill(w, q, v + UP * (3 if m == 0 else 0), v if m == 0 else UP, (math.tau * r / 15 * 0.92, 18, 60 if m == 0 else 38), W.BLUE if m == 1 else GIANT, "he had got a big coat", 446, 1130)
    b = c + UP * 4.0 * 190 + f * 330 - UP * 60                               # and he picked him up and he put him in it
    man(w, b, UP, W.unit(-f + UP * 0), BLOSSOM, 1.25, ((0.7, 1.1), (0.6, 1.3)), 0.4, part="he could not reach")
    for i in range(46):                                                      # he built a wall all of the way round
        a = -2.55 + 1.35 * math.pi * i / 45 + 0.35
        for m in range(6):
            aa = a + 0.045 * (m % 2)
            q = P(math.cos(aa) * 830, -850 + 58 * m, math.sin(aa) * 830) * 0.95
            hole = math.hypot((aa - 5.5 + math.tau) * 830 if aa < 0 else 999, 0)
            if abs(aa + 0.72) < 0.17 and 0 <= m < 3 + (abs(aa + 0.72) < 0.1):
                continue
            if np.linalg.norm(q) < 1116:
                fill(w, q, P(math.cos(aa), 0, math.sin(aa)), UP, (72, 48, 54), W.BLUE if (3 * i + 5 * m) % 11 == 0 else WALL, "he built a wall all the way round", 446, 1130)
    def kid(c, f, k, arms, dm):
        man(w, c, UP, f, dm, k, arms, 0.45, part="they had all got in")
    kid(P(540, -900, -400), P(-0.9, 0, 0.1), 1.05, ((0.8, 0.6), (0.7, 0.9)), BLOSSOM)
    kid(P(330, -900, -470), P(-0.8, 0, -0.4), 1.1, ((0.4, 1.4), (0.3, 1.5)), GIANT)
    kid(P(130, -900, -640), P(-0.3, 0, -1), 1.05, ((0.3, 1.5), (0.5, 1.2)), BLOSSOM)
    kid(P(690, -870, -300), P(-0.9, 0, 0.4), 0.95, ((0.9, 0.4), (0.9, 0.2)), GIANT)
    for q, ff in ((P(560, 330, -160), P(-0.4, 0, -1)), (P(20, 660, -390), P(0, 0, -1))):          # one in every tree
        sit(w, q, ff, GIANT, 1.1, ((0.4, 1.4), (0.5, 0.4)), "there was one in every tree")
    tree(P(640, -860, 200) * 0.97, P(800, -480, 60), 62, [(960, -170, -90), (720, -120, 160), (930, -330, -230), (850, -100, 60)], WALL, True)   # only not the one in the corner
    for i in range(20):                                                      # the snow liked it in there
        g = i * W.GOLDEN; r = 30 * math.sqrt(i)
        q = P(800 + r * math.cos(g), -90 + 12 * math.sin(i) - 0.5 * r, r * math.sin(g)) * 0.98
        fill(w, q, UP + 0.3 * P(math.cos(g), 0, math.sin(g)), X, (54, 26, 54), W.BLUE if i % 3 else WALL, "the snow liked it in there", 446, 1130)
        if i % 2:
            fill(w, q - UP * 60, X, UP, (15, 15, 66), W.BLUE, "the snow liked it in there", 446, 1130)
    for i in range(-15, 16):                                                 # it had got soft grass
        for k in range(-14, 14):
            q = P(62 * i, 0, 62 * k)
            q[1] = -925 + 14 * math.sin(q[0] / 100) * math.cos(q[2] / 90)
            if np.linalg.norm(q) < 1112 and math.hypot(q[0], q[2]) < 800:
                snow = q[0] > 330 + 60 * math.sin(k)
                fill(w, q, UP, X, (58, 15, 58), (W.BLUE if (i + k) % 3 else WALL) if snow else (W.BLUE if (i * 3 + k) % 7 == 0 else BLOSSOM), "it had got soft grass", 446, 1130)
    sg = P(-60, -760, -780)                                                  # and he put up a sign
    rod(sg - UP * 130, sg + UP * 40, 26, GIANT, "he put up a sign", 44)
    for i in range(-3, 4):
        for m in range(3):
            fill(w, sg + P(38 * i, 60 + 38 * m, 0), -Z, UP, (36, 22, 36), W.BLUE if m == 1 and abs(i) < 3 else GIANT, "he put up a sign", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could not reach", "there was one in every tree", "they had all got in", "limb", "he put up a sign", "he had got a big coat", "every tree was so pleased", "it had gone pink", "the snow liked it in there", "he built a wall all the way round", "it had got soft grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-140, -160, -1290], [-300, -200, -300], 90),
    "hole": eye([500, -420, -1220], [420, -640, -300], 86),
    "corner": eye([1060, 60, -760], [560, -300, 0], 96),
}
PARTS = {"nucleus": "Gargoyle", "membrane": "Onetallgentleman", "cytoplasm": ("Greenfingers", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Charge", 4), ("Wasp", "Time", 4), ("Dynastes", "Mass", 4), ("Equus", "Space", 2), ("Panorpa", "Mass", 4))]
HIVES = []
