"""It has got somebody in it and he has been in there for ages.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twelveyearsinatree"
SEED = 3237
NAME = "You Can Come Out if You Do Some Jobs"
DESCRIPTION = "There was a witch on the island, and he worked for her, and he was only made of air, more or less. And she wanted him to do something horrible and he would not do it. So she split a pine tree down the middle and she put him in the crack and she shut it. And then she died. And nobody else knew how to open it. And he was in there for twelve years, and he made such a noise that the wolves joined in, and the bears did not like it. And then a man was washed up with his little girl and all of his books, and he was a wizard, and he heard it, and he opened up the tree. And he said, now you can work for me. And he said, when can I go. And the man said, soon. And he did a storm for him, and he sat on the top of the mast and he was on fire, and he put all of the people to sleep. And he kept on asking. And at the end he said, all right, go on then."
SUBJECT = "Ariel in the cloven pine, from Shakespeare's The Tempest: the spirit of the air shut in a split pine tree by the witch Sycorax for twelve years, Prospero with his staff and books opening it, Miranda, Caliban and the ship in the storm"
ORIGIN = {
    "maker": "a witch, and she did not tell anybody how to undo it",
    "today": "he is asking if he can go now",
    "needs": "one more storm and then that is it",
}
BARK, NEEDLE, AIR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def wd(y): return 60 + 560 * max(0, math.cos(y / 900 * math.pi / 2)) ** 0.75
    for m in range(-14, 15):                                                 # she split a pine tree down the middle
        y = 68 * m; r = 250 - 0.03 * y
        for e in (-1, 1):
            cx = e * (wd(y) + r * 0.62); n = 15
            for i in range(n):
                a = -math.pi * 0.62 + math.pi * 1.24 * i / (n - 1); v = P(e * math.cos(a), 0, math.sin(a)); p = P(cx, y, 0) + v * r
                if 470 < np.linalg.norm(p) < 1112: fill(w, p, v, UP - X * e * 0.5 * math.sin(y / 900 * math.pi / 2), (r * 1.24 * math.pi / (n - 1) * 0.94, 22 if (i * 3 + m) % 4 == 0 else 14, 66), W.BLUE if (i * 5 + m * 3) % 7 == 0 else BARK, "she split a pine tree down the middle", 446, 1130)
            for i in range(5):                                               # the inside of it is a different colour
                z = r * 0.78 * (i - 2) / 2; p = P(e * (wd(y) + 10 + 20 * abs(i - 2)), y, z)
                if 455 < np.linalg.norm(p) < 1112: fill(w, p, -X * e, UP - X * e * 0.5 * math.sin(y / 900 * math.pi / 2), (r * 0.36, 16, 64), W.BLUE if i % 2 == 0 else NEEDLE if m % 3 == 0 else BARK, "she put him in the crack and she shut it", 446, 1130)
    for n in range(20):                                                      # it was a pine
        e = 1 if n % 2 else -1; y = 860 - 74 * (n // 2) * 1.05; a = (0.5 + 0.9 * math.sin(2.4 * n)) ; d = W.unit(P(e * math.cos(a), 0.12, math.sin(a) * (1 if n % 4 < 2 else -1))); root = P(e * (wd(y) + 370), y, 0)
        if np.linalg.norm(root) > 1040: root = root * 1040 / np.linalg.norm(root)
        for j in range(4):
            p = root + d * (20 + 50 * j) - UP * 7 * j * j
            if 560 < np.linalg.norm(p) < 1105:
                fill(w, p, UP, d, (24 - 4 * j, 22, 48), BARK, "it was a pine", 446, 1130)
                for g in range(6):
                    b = math.tau * g / 6; o = W.unit(np.cross(d, UP) * math.cos(b) + UP * math.sin(b) + d * 0.6); q = p + o * 62; fill(w, q, np.cross(o, d), o, (24, 24, 88), W.BLUE if g == 1 else NEEDLE, "it was a pine", 446, 1130) if np.linalg.norm(q) < 1105 else None
    for n in range(7):                                                       # he was only made of air
        for i in range(34):
            t = i / 33; a = 0.9 * n + 5.2 * t; r = 480 + 80 * math.sin(3 * t + n) + 380 * t ** 2; y = -430 + 1180 * t - 120 * math.sin(n); zz = -130 - 300 * math.sin(math.pi * t) - 28 * n
            p = P(math.sin(a) * (120 + 200 * t) + 60 * (n - 3) * t, y, zz * (1 if abs(y) > 200 else 1)); q0 = np.linalg.norm(p); 
            if q0 < 480: p = p * 486 / q0
            if np.linalg.norm(p) < 1112: fill(w, p, -Z + X * 0.4 * math.sin(a), W.unit(P(math.cos(a) * 0.9, 0.8, 0)), (46 - 18 * t, 30, 46), W.BLUE if i % 5 == 0 else AIR, "he was only made of air", 446, 1130)
    f = -Z; hd = P(0, 560, -240); ball(hd, (64, 74, 64), AIR, "he made such a noise that the wolves joined in", 28, 14, lambda q: W.BLUE if q[2] < -0.75 and q[1] < 0 else AIR)
    for e in (-1, 1):
        fill(w, hd + P(e * 24, 14, -72), -Z, X, (18, 18, 20), W.BLUE, "he made such a noise that the wolves joined in", 446, 1130)
        T.limb(w, [P(e * 60, 470, -270), P(e * 210, 560, -300), P(e * 270, 760, -260)], 28, AIR, 36)      # he is pushing
        for k in range(4): fill(w, P(e * (250 + 16 * k), 800 + 8 * (k % 2), -264), -Z, UP, (13, 16, 52), W.BLUE, "he made such a noise that the wolves joined in", 446, 1130)
    for i in range(9): a = math.pi * (0.1 + 0.8 * i / 8); fill(w, hd + P(math.cos(a) * 88, math.sin(a) * 100, 0), P(math.cos(a), math.sin(a), 0), P(math.cos(a), math.sin(a), 0.4) if False else P(-math.sin(a), math.cos(a), 0), (30, 13, 24), W.BLUE if i % 2 else AIR, "he made such a noise that the wolves joined in", 446, 1130)
    c = P(520, -800, -480); f = W.unit(P(-0.8, 0, -0.2)); man(w, c, UP, f, AIR, 1.8, ((0.9, 1.2), (0.5, 0.6)), 0.1, hat=W.BLUE, part="he was a wizard and he heard it")      # he was a wizard
    s = np.cross(UP, f); rod(c + f * 170 - UP * 10, c + f * 190 + UP * 480, 20, NEEDLE, "he was a wizard and he heard it", 52, 4); ball(c + f * 190 + UP * 510, 34, W.BLUE, "he was a wizard and he heard it", 18, 13)
    for m in range(5):
        for i in range(9): a = math.pi * (0.15 + 0.7 * i / 8); v = s * math.cos(a) * 1.0 - f * math.sin(a); fill(w, c + v * (80 + 16 * m) + UP * (240 - 60 * m), v, UP, (34 + 5 * m, 14, 56), W.BLUE if m == 4 else NEEDLE if i % 2 else AIR, "he was a wizard and he heard it", 446, 1130)
    for i in range(6): fill(w, c + s * 180 + UP * (14 + 30 * i) + f * 6 * (-1) ** i, UP, f, (76, 27, 104 - 5 * i), (BARK, W.BLUE, AIR)[i % 3], "all of his books", 446, 1130)
    man(w, c - f * 190 - UP * 0 + s * 60, UP, f, W.BLUE, 1.0, ((0.6, 0.8), (0.4, 0.4)), 0.0, hat=BARK, part="his little girl")
    for (x, z, sz, dm) in ((-470, -560, 1.35, NEEDLE), (-690, -330, 1.3, AIR), (-250, -760, 1.2, AIR)):      # and the wolves joined in
        q = P(x, -800, z); q = q * min(1, 1010 / np.linalg.norm(q)); beast(w, q, W.unit(UP - 0.0 * Z), W.unit(P(-x * 0.4 + 200, 0, -200)), dm, sz, legs=50, neck=(20, 66), ears=20, nose=40, tail=((-26, -6), (-44, -30)), horns=None, trim=W.BLUE, part="the wolves joined in", head_turn=0.0)
    sh = P(-610, 250, -560)                                                  # he did a storm for him
    for i in range(-5, 6):
        for m in range(3): fill(w, sh + P(30 * i, 2.0 * i * i + 34 * m, -34 + 12 * m) * 1.0, -Z, X, (32, 40, 28), W.BLUE if m == 2 else BARK, "he sat on the top of the mast and he was on fire", 446, 1130)
    for (dx, hh) in ((-80, 4), (30, 6)):
        rod(sh + P(dx, 100, -20), sh + P(dx, 130 + 56 * hh, -20), 15, BARK, "he sat on the top of the mast and he was on fire", 44)
        for m in range(hh - 1): 
            for k in (-1, 0, 1): fill(w, sh + P(dx + 36 * k, 146 + 52 * m, -44 - 10 * (k == 0)), -Z, UP, (34, 13, 47), W.BLUE if m % 2 else NEEDLE, "he sat on the top of the mast and he was on fire", 446, 1130)
    for i in range(9): a = math.tau * i / 9; fill(w, sh + P(30 + math.cos(a) * 30, 500 + 24 * (i % 2), -20 + math.sin(a) * 30), P(math.cos(a), 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.4, (17, 13, 66), AIR if i % 2 else W.BLUE, "he sat on the top of the mast and he was on fire", 446, 1130)
    for i in range(24): x = -900 + 26 * i; p = P(x, 214 + 26 * math.sin(i * 0.9), -560 + 6 * (i % 2)); fill(w, p, UP - Z * 0.5, X + UP * 0.8 * math.cos(i * 0.9), (60, 14, 31), W.BLUE if i % 3 == 0 else NEEDLE, "he did a storm for him", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -935 + 10 * math.sin(i * 1.3 + k), 66 * k)
            if np.linalg.norm(p) < 1112 and (i * 2 + k) % 5: fill(w, p, UP, X, (62, 14, 62), W.BLUE if (i + k) % 6 == 0 else NEEDLE if (i * k) % 3 else AIR, "it was on an island", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his little girl", "all of his books", "he was a wizard and he heard it", "he made such a noise that the wolves joined in", "he sat on the top of the mast and he was on fire", "limb", "the wolves joined in", "he did a storm for him", "he was only made of air", "she put him in the crack and she shut it", "she split a pine tree down the middle", "it was a pine", "it was on an island")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wizard": eye([900, -420, -1000], [160, -400, -150], 88),
    "ship": eye([-1040, 480, -760], [-240, 220, -200], 90),
    "wolves": eye([-300, -560, -1240], [-120, -560, -200], 86),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Lightning", "cytoplasm": ("Feather", "even"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Space", 3), ("Hammerhead", "Mass", 2), ("Shieldbug", "Time", 4), ("Amphiprion", "Charge", 4), ("Butterfly", "Time", 4))]
HIVES = []
