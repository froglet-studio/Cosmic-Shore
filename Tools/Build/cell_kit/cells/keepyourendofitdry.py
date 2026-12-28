"""It is a kite and it has got a key on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "keepyourendofitdry"
SEED = 3144
NAME = "He Kept His End of It Dry"
DESCRIPTION = "He wanted to know if it was the same stuff. Because if you rub a glass thing with a cloth then it goes snap, and it is blue, and it stings. And lightning goes snap. But nobody had ever got any down to look. So he made a kite out of a hanky, a silk one, so that it would not go soggy. And he put a wire on the top. And he put a key on the string, and he tied a bit of ribbon on the end for holding, and he stood in a shed, because the ribbon had to be dry. That was the whole thing. If it got wet it would be him. And he took his son, and in the pictures he is a little boy, but he was twenty-one. And they waited, and a good cloud went over and nothing happened. And then all of the little hairs on the string stood up. They were all pointing away from each other. And he put his knuckle by the key, and it went snap. And it never got hit! People think that it got hit. If it had, then there would not be any more about him. There was a man in Russia who heard about it and he tried it on his roof, and a blue ball came out and it went for his head. And his shoe blew open. So it was true and it was also not a good idea. And he put up a rod on his house, and he put some bells on it, and they rang when there was one coming. And his wife wrote him a letter and she said, how do I make it stop."
SUBJECT = "Benjamin Franklin kite experiment, thunderstorm, key, Leyden jar, lightning rod, Georg Richmann"
ORIGIN = {
    "maker": "a man who had already been knocked over by a turkey",
    "today": "all of the little hairs have stood up",
    "needs": "the ribbon to stay dry",
}
BRASS, CLOUD, KITE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h in range(3):                                                       # he put a key on the string
        for i in range(56):
            a = math.tau * i / 56
            o = P(math.cos(a), math.sin(a), 0)
            z = (-46, 0, 46)[h]
            fill(w, o * (548 if h == 1 else 500) + Z * z, o if h == 1 else P(o[0] * 0.4, o[1] * 0.4, -1 if h == 0 else 1), P(-o[1], o[0], 0), (86 if h == 1 else 84, 22, 57), W.BLUE if i % 7 == 0 else BRASS, "it is a key", 446, 1130)
    for i in range(8):
        y = -580 - 56 * i
        for n, a in ((Z, X), (-Z, X), (X, Z), (-X, Z)):
            fill(w, P(0, y, 0) + n * 48, n, UP, (76, 22, 52), W.BLUE if i in (0, 1) else BRASS, "it is a key", 446, 1130)
    for j, L in ((3, 4), (4, 4), (5, 2), (6, 4), (7, 3)):
        for i in range(L):
            fill(w, P(92 + 54 * i, -580 - 56 * j, 0), Z, X, (52, 70, 50), W.BLUE if i == L - 1 else BRASS, "it is a key", 446, 1130)
    kc = P(-250, 760, 240)                                                   # it is a kite
    ka = W.unit(P(0.86, 0.30, -0.10)); kb = W.unit(P(-0.32, 0.80, 0.42)); kn = W.unit(np.cross(ka, kb)); kb = np.cross(kn, ka)
    for i in range(-5, 6):
        for j in range(-6, 5):
            if abs(i) / 5.6 + abs(j + 0.6) / 6.0 > 1.02:
                continue
            q = kc + ka * 62 * i + kb * 62 * j
            if np.linalg.norm(q) < 1090:
                fill(w, q, kn, kb, (58, 14, 58), W.BLUE if i == 0 or j == 0 else KITE, "it is a kite", 446, 1130)
    tl = [kc - kb * (400 + 46 * i) + ka * 70 * math.sin(i * 0.8) for i in range(12)]
    for i in range(11):
        if np.linalg.norm(tl[i]) > 470:
            fill(w, tl[i], kn, tl[i + 1] - tl[i], (16 if i % 2 else 92, 14, 44), W.BLUE if i % 2 else KITE, "it is a kite", 446, 1130)
    s0, s1 = kc, P(-40, 556, -30)                                            # they were all pointing away from each other
    for i in range(9):
        q = s0 + (s1 - s0) * (i + 0.5) / 9
        fill(w, q, X, s1 - s0, (15, 15, 34), W.BLUE, "the little hairs", 446, 1130)
        for k in range(5):
            g = math.tau * k / 5 + i
            v = P(math.cos(g), 0.2, math.sin(g))
            fill(w, q + v * 34, Z, v, (11, 11, 40), KITE if k % 2 else W.BLUE, "the little hairs", 446, 1130)
    c = P(-640, -780, -470)                                                  # and he stood in a shed
    f = W.unit(P(0.86, 0, 0.36)); s = np.cross(UP, f)
    man(w, c, UP, f, KITE, 2.9, ((0.95, 1.15), (0.3, 0.1)), 0.2, part="he put his knuckle by it")
    hd = c + UP * 2.9 * 184
    for i in range(12):
        g = math.tau * i / 12
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + v * 104 + UP * 58, UP + v * 0.4, v, (52, 16, 60), W.BLUE if i % 3 == 0 else KITE, "he put his knuckle by it", 446, 1130)
        if v @ f < 0.2:
            for m in range(3):
                fill(w, hd + v * 88 - UP * (10 + 42 * m), v, UP, (42, 14, 40), W.BLUE if m == 2 else CLOUD, "he put his knuckle by it", 446, 1130)
    for m in range(8):
        for i in (-1, 0, 1):
            fill(w, c - f * (84 + 4 * m) + s * 52 * i + UP * (390 - 42 * m), f, UP, (49, 13, 40), W.BLUE if i == 0 else KITE, "he put his knuckle by it", 446, 1130)
    pts = [P(-330, -210, -560), P(-300, -150, -520), P(-340, -110, -500), P(-290, -60, -480), P(-320, 0, -470)]
    a0 = c + (UP * 250 + f * 110) * 1.9 * 0.9
    zig = [a0, a0 + P(70, 60, -20), a0 + P(60, 130, 10), a0 + P(150, 160, 0), a0 + P(140, 230, 20), a0 + P(220, 250, 30)]
    for i in range(5):                                                       # and it went snap
        d = zig[i + 1] - zig[i]
        fill(w, (zig[i] + zig[i + 1]) / 2, Z, d, (30, 22, np.linalg.norm(d)), W.BLUE if i % 2 else BRASS, "it went snap", 446, 1130)
    for i in range(12):
        x = -900 + 58 * i
        for j in range(3):
            q = P(x, 60 + 30 * j - 0.02 * abs(x + 580) ** 1.3, -640 + 90 * j)
            if np.linalg.norm(q) < 1085 and x < -330:
                fill(w, q, UP - Z * 0.3, X, (86, 15, 54), W.BLUE if i % 4 == 0 else CLOUD, "a shed", 446, 1130)
    for (x, z) in ((-880, -330), (-880, -100)):
        for j in range(15):
            q = P(x, -800 + 58 * j, z)
            if np.linalg.norm(q) < 1085:
                fill(w, q, X, UP, (46, 46, 55), W.BLUE if j % 5 == 0 else CLOUD, "a shed", 446, 1130)
    for (x, y, z, r) in ((330, 760, 260, 190), (560, 620, 60, 170), (60, 850, 420, 180), (-620, 640, 460, 190), (760, 470, 260, 160), (420, 680, -180, 130)):      # a good cloud
        ball(P(x, y, z), (r * 1.25, r * 0.72, r), CLOUD, "a good cloud", 62, 15, lambda q: W.BLUE if q[1] > 0.55 else CLOUD, lambda q, c=P(x, y, z), r=r: np.linalg.norm(c + q * P(r * 1.25, r * 0.72, r)) < 1090)
    for (x0, z0, sd) in ((620, 60, 0), (420, -120, 1)):                       # and lightning
        q = P(x0, 480, z0)
        for i in range(12):
            d = P((58 if (i + sd) % 2 else -34) + 8, -78, 14 * math.sin(i + sd))
            if np.linalg.norm(q + d / 2) > 470 and np.linalg.norm(q + d) < 1080:
                fill(w, q + d / 2, Z, d, (44 - 2 * i, 24, np.linalg.norm(d) * 1.0), W.BLUE if i % 3 == 0 else BRASS, "lightning", 446, 1130)
            q = q + d
    hh = P(640, -800, -420)                                                  # he put up a rod and they rang
    for j in range(5):
        for n, a in ((Z, X), (-Z, X), (X, Z), (-X, Z)):
            for i in (-1, 0, 1):
                fill(w, hh + n * 118 + a * 76 * i + UP * 54 * j, n, UP, (71, 15, 50), W.BLUE if i == 0 and j in (1, 3) else CLOUD, "his house", 446, 1130)
    for m in range(4):
        for n, a in ((Z, X), (-Z, X)):
            for i in (-1, 0, 1):
                fill(w, hh + n * (112 - 32 * m) + a * 76 * i + UP * (262 + 30 * m), n * 0.8 + UP, a, (46, 14, 72), KITE, "his house", 446, 1130)
    for i in range(6):
        fill(w, hh + UP * (370 + 46 * i), Z, UP, (17, 17, 43), BRASS if i < 5 else W.BLUE, "his house", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 13):
            q = P(64 * i, -858 + 14 * math.sin(i * 0.7 + k * 0.4), 64 * k)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 5:
                fill(w, q, UP, X, (59, 12, 59), W.BLUE if (i * 2 + k) % 6 == 0 else KITE, "it was raining", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it went snap", "he put his knuckle by it", "limb", "it is a key", "it is a kite", "the little hairs", "his house", "a shed", "a good cloud", "lightning", "it was raining")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-300, -160, -1200], [-420, -360, -440], 90),
    "kite": eye([360, 520, -1020], [-160, 640, 160], 92),
    "back": eye([620, 220, 920], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Lightbulb", "membrane": "Kites", "cytoplasm": ("Lockandkey", "even"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Mass", 4), ("Macroglossum", "Time", 4), ("Owlfly", "Charge", 4), ("Butterfly", "Space", 3), ("Hornet", "Space", 4))]
HIVES = []
