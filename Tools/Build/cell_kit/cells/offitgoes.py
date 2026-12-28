"""It is a man with a big stone, and it is nearly at the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "offitgoes"
SEED = 3089
NAME = "And Then It Goes Down"
DESCRIPTION = "He has got to get it to the top. And he pushes it, and he has got his shoulder on it and his face, and it is nearly there. And then it goes down. It goes all the way down to the bottom. And he walks after it. And he has got to do it for ever, because he tricked somebody. He tied up death, and nobody could die, not even if you chopped them up, and it was a big muddle. And my dad says that he does that. He does the washing up and then there is some more washing up. And there is a man who wrote a book about it, and he said to look at him when he is going down. Nobody looks at that bit. He is not pushing. He has got his hands in his pockets and he can see all of the view. And it is his stone, he knows every bit of it. And there is a beetle that does it. It has got a ball that is bigger than it is, and it pushes it with its back feet, and if it rolls away then it goes and gets it. And nobody thinks that it is sad. So it might be that you only have to not mind about the top. My dad was singing. He was doing the pans."
SUBJECT = "Sisyphus rolling a boulder up a hill for ever, Albert Camus, dung beetle, futility"
ORIGIN = {
    "maker": "somebody he tricked",
    "today": "it is nearly at the top",
    "needs": "nothing, he has got his stone",
}
HILL, STONE, HIM = W.TEAMS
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
    r2 = np.random.default_rng(12)
    up = W.unit(P(0.50, 0.87, 0))                                            # he has got to get it to the top
    al = W.unit(P(-0.87, 0.50, 0))
    for j in range(23):                                                      # it is a big stone
        el = -1.45 + 0.132 * j
        n = max(5, round(math.tau * 545 * math.cos(el) / 74))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            lump = 545 + 26 * math.sin(3 * g + 2 * el) + 18 * math.sin(5 * el + g)
            if q[2] < -0.42 and (q[0] / 0.80) ** 2 + (q[1] / 0.74) ** 2 < 1:
                continue
            crack = abs(math.sin(2.2 * g + 3 * el)) < 0.13
            fill(w, q * lump, q + 0.12 * r2.normal(size=3), UP - q * q[1], (69, 6.2, 65), W.BLUE if crack or (i + j) % 7 == 0 else STONE, "a big stone", 446, 1130)
    for i in range(-20, 21):
        for j in range(-14, 11):
            s, z = 52 * i, 60 * j
            rut = abs(z) < 90
            h = -622 - (34 if rut else 0) + 12 * math.sin(s / 70 + z / 90)
            q = up * h + al * s + Z * z
            if np.linalg.norm(q) > 1095 or s > 800:
                continue
            fill(w, q, up, al, (57, 9, 49), W.BLUE if rut else (HILL if (i + 2 * j) % 4 else W.BLUE), "a hill", 446, 1130)
            if not rut and (i * 5 + j * 3) % 8 == 0:
                for e in (-1, 0, 1):
                    fill(w, q + up * 26 + Z * 12 * e, al, UP + Z * 0.3 * e, (10, 10, 36), HILL, "a hill", 446, 1130)
    for k in range(30):                                                      # there is a way he goes down
        q = up * -650 + al * (-1000 + 62 * k) + Z * (-430 - 60 * math.sin(k * 0.9))
        fill(w, q + up * 30, up, al, (38, 20, 30), HIM, "his feet have been here", 446, 1130)
    c = up * -600 - al * 500 + Z * -560                                      # and he has got his shoulder on it and his face
    lean = W.unit(up * 0.80 + al * 0.58 + Z * 0.12)
    k = 2.9
    f = W.unit(al - lean * (al @ lean))
    hip = c + lean * 60 * k
    s = np.cross(lean, f)
    T.limb(w, [hip, hip + lean * 40 * k, hip + lean * 78 * k], 29 * k, HIM, 21 * k)
    hd = hip + lean * 116 * k + f * 10 * k
    w.part = "limb"
    for q in W.fibonacci(46):
        fill(w, hd + q * 30 * k, q, W.tangent_pair(q)[0], (40, 14, 40), W.BLUE if q @ f > 0.1 else HIM, "his head", 446, 1130)
    for e in (-1, 1):
        T.limb(w, [hip + s * 12 * k * e, hip + (s * 13 * e + (al * (34 if e < 0 else -26) - up * 18)) * k, hip + (s * 13 * e + al * (14 if e < 0 else -70) - up * (52 if e < 0 else 40)) * k], 13 * k, W.BLUE, 19 * k)
        T.limb(w, [hip + (lean * 74 + s * 30 * e) * k, hip + (lean * 78 + s * 40 * e + al * 34) * k, hip + (lean * (96 + 14 * e) + s * 34 * e + al * 66) * k], 11 * k, HIM, 18 * k)
    for m in range(3):
        for i in range(9):
            g = math.tau * i / 9
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, hip + lean * (8 - 34 * m) + v * (92 + 12 * m), v, lean, (62, 12, 33), W.BLUE if m == 2 else HIM, "a cloth", 446, 1130)
    b = up * -596 - al * 960 + Z * 300                                       # and there is a beetle that does it
    b = up * -560 - al * 700 + Z * 420
    for q in W.fibonacci(60):
        fill(w, b + q * 74, q, W.tangent_pair(q)[0], (30, 13, 30), STONE, "a beetle", 446, 1130)
    b2 = b - al * 150 + up * 6
    for q in W.fibonacci(60):
        fill(w, b2 + al * q[0] * 84 + up * q[1] * 46 + Z * q[2] * 60, al * q[0] / 84 + up * q[1] / 46 + Z * q[2] / 60, al, (28, 13, 28), W.BLUE if abs(q[2]) < 0.1 else HILL, "a beetle", 446, 1130)
    for e in (-1, 1):
        for i in range(3):
            for h in range(2):
                fill(w, b2 + al * (50 - 50 * i) + Z * e * (70 + 26 * h) - up * (6 + 26 * h), up, Z * e - up * 0.6, (12, 12, 34), HILL, "a beetle", 446, 1130)
    for i in range(12):                                                      # and he can see all of the view
        q = al * 760 + up * (-600 + 44 * i) + Z * -60
        fill(w, q, Z, up, (17, 17, 41), W.BLUE, "the top", 446, 1130)
    for i in range(6):
        for m in range(3):
            fill(w, al * 760 + up * (-90 - 34 * m) + X * (34 + 40 * i) + Z * (-60 + 14 * math.sin(i)), Z, X, (30, 11, 38), HIM if (i + m) % 2 else W.BLUE, "the top", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his head", "limb", "a cloth", "a beetle", "the top", "his feet have been here", "a big stone", "a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([560, -120, -1040], [260, -420, -330], 90),
    "up": eye([-760, 700, -560], [0, -60, 0], 108),
    "back": eye([700, 300, 880], [100, -200, 100], 104),
}
PARTS = {"nucleus": "Pumice", "membrane": "Nextplease", "cytoplasm": ("Sherd", "even"), "sky": "Lookout"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Swift", "Space", 4), ("Ant", "Mass", 3))]
HIVES = []
