"""It is a jar and there is a man living in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mindmysun"
SEED = 3173
NAME = "He Had Got a Cup and He Threw It Away"
DESCRIPTION = "He had a house and he did not want it. So he got a jar, one of the big ones for oil, and he put it on its side in the middle of the town, and he lived in that. And he had a stick and a bag and a cup. And then he saw a boy having a drink with his hands. And he said, a child has beaten me, and he threw the cup away. And he used to go round in the daytime with a lamp, and it was lit, and he put it up to people's faces. And they said, what are you doing? And he said, I am looking for an honest man. And he hugged statues in the winter to get used to it. And there was a king, and he was the king of nearly everywhere, and he was only twenty. And everybody went to see him and this man did not. So the king came to him. And he had got all of his soldiers, and he stood right in front, and he said, I am the king. And he said, I am the dog. And he said, you can have anything that you want, what would you like? And the man looked up at him, and he said, could you just move over a bit. You are in my sun. And they all laughed. And the king did not laugh. He said, if I was not me, then I would like to be him. And my uncle has got a van, and he lives in it, by the sea. And everybody is always saying have you got somewhere yet. And he says, yes, look, it has got a door on both sides."
SUBJECT = "Diogenes the Cynic living in a storage jar in Athens, lamp in daylight, Alexander the Great standing in his sun, dogs"
ORIGIN = {
    "maker": "olive oil, and before that it was a river bank",
    "today": "somebody is in the way of the sun",
    "needs": "him to move over a bit",
}
JAR, KING, SUN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def rad(z):                                                              # it is a jar and there is a man living in it
        t = (z + 330) / 1230
        return 505 - 26 * math.exp(-((t - 0.06) / 0.05) ** 2) + 120 * math.sin(math.pi * min(1, t * 1.05)) ** 1.0 if t < 0.55 else 625 * math.sqrt(max(0.02, 1 - ((t - 0.50) / 0.52) ** 2.2))
    for m in range(18):
        z = -330 + 66 * m
        r = rad(z)
        n = max(8, round(math.tau * r / 84))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), math.sin(a), 0)
            q = v * r + Z * z
            if np.linalg.norm(q) < 1100:
                greek = m in (5, 9)
                fill(w, q, v + Z * (rad(z - 10) - rad(z + 10)) / 20, Z, (math.tau * r / n * 0.93, 9, 62), W.BLUE if greek and i % 2 or m in (3, 7, 12) else (SUN if greek else JAR), "it is a jar", 446, 1130)
    for i in range(48):
        a = math.tau * i / 48
        v = P(math.cos(a), math.sin(a), 0)
        for m in range(2):
            fill(w, v * (520 + 34 * m) - Z * (372 - 20 * m), -Z + v * 0.8 * m, P(-v[1], v[0], 0), (44, 15, math.tau * 530 / 48 * 0.93), W.BLUE if m and i % 3 == 0 else JAR, "it is a jar", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(530 * e, 130, -300), P(740 * e, 210, -260), P(800 * e, 170, -40), P(640 * e, 90, 150)], [48, 44, 44, 48], JAR, "it is a jar", 9, 46, lambda t, g: W.BLUE if g % 2 == 0 else JAR)
    for i in range(9):                                                       # it has got a crack in it
        fill(w, P(-330 + 24 * math.sin(i * 2.4) - 10 * i, -400 + 18 * i, -350 + 0 * i) * 1.06, -Z, P(0.6 * (-1) ** i, 1, 0), (13, 40, 52), KING, "it is a jar", 446, 1130)
    c = P(-190, -640, -590)                                                  # could you just move over a bit
    f = W.unit(P(0.62, 0.15, -0.6)); s = np.cross(UP, W.unit(P(f[0], 0, f[2])))
    hd = sit(w, c, P(0.62, 0, -0.6), SUN, 2.1, ((1.0, 0.75), (0.2, -0.3)), "could you just move over a bit")
    for m in range(4):
        for i in range(-2, 3):
            fill(w, hd + f * (62 - 3 * i * i) + s * 23 * i - UP * (40 + 26 * m), f + s * 0.25 * i, UP, (21, 15, 24), W.BLUE if (m + i) % 2 else SUN, "could you just move over a bit", 446, 1130)
    for i in range(-3, 4):
        for k in range(-2, 3):
            fill(w, c + P(56 * i, -30, 56 * k), UP, X, (52, 20, 52), JAR if (i + k) % 3 else W.BLUE, "a stick and a bag", 446, 1130)
    rod(c + P(-250, -150, -20), c + P(-150, 300, 40), 22, JAR, "a stick and a bag", 44)
    ball(c + P(-240, 10, -60), (62, 58, 52), JAR, "a stick and a bag", 28, 13, lambda q: W.BLUE if q[1] > 0.6 else JAR)
    lp = c + P(70, -140, -150)                                               # he was looking for an honest man
    ball(lp, (72, 32, 46), JAR, "he put it up to people's faces", 24, 13)
    for m in range(4):
        fill(w, lp + P(88 + 9 * m, 34 + 28 * m, 0), Z, UP, (30 - 6 * m, 22, 27), SUN if m else W.BLUE, "he put it up to people's faces", 446, 1130)
    k0 = P(575, -835, -330)                                                  # he was the king of nearly everywhere
    fk = W.unit(P(-0.85, 0, -0.45)); sk = np.cross(UP, fk)
    man(w, k0, UP, fk, KING, 5.0, ((0.25, -0.1), (0.35, 0.2)), 0.10, part="he was the king of nearly everywhere")
    hk = k0 + UP * 5.0 * 182
    for q in W.fibonacci(64):
        if q[1] > -0.2 and q @ fk < 0.55:
            v = hk + q * 152 + UP * 10
            if np.linalg.norm(v) < 1090:
                fill(w, v, q, UP - q * q[1] + X * 0.01, (48, 18, 50), W.BLUE if abs(q @ sk) < 0.14 else KING, "he was the king of nearly everywhere", 446, 1130)
    for i in range(13):
        a = -0.6 + 2.7 * i / 12
        v = -fk * math.sin(a - 0.4) + UP * math.cos(a - 0.4)
        for m in range(2):
            q = hk + v * (190 + 46 * m)
            if np.linalg.norm(q) < 1090:
                fill(w, q, sk, v, (44, 34, 44), W.BLUE if m and i % 2 else SUN, "he was the king of nearly everywhere", 446, 1130)
    for m in range(10):
        for i in range(-2, 3):
            q = k0 - fk * (150 + 12 * m) + sk * i * (62 + 7 * m) + UP * (660 - 60 * m)
            fill(w, q, -fk + sk * 0.12 * i, UP, (60 + 6 * m, 16, 57), W.BLUE if m == 9 or abs(i) == 2 and m % 2 else KING, "he was the king of nearly everywhere", 446, 1130)
    for i in range(18):                                                      # you are in my sun
        for k in range(-1, 2):
            q = P(560 - 58 * i, -862, -400 - 13 * i) + P(0.2, 0, 1) * 54 * k * (1.0 if i < 13 else 0.7)
            if np.linalg.norm(q) < 1095:
                fill(w, q, UP, X, (52, 26, 56), KING, "you are in my sun", 446, 1130)
    su = P(860, 380, 280) * 1.0                                              # and that was all he wanted
    su = P(330, 780, 330)
    ball(su, 118, SUN, "and that was all that he wanted", 44, 16)
    for i in range(16):
        a = math.tau * i / 16
        v = W.unit(X * math.cos(a) + UP * math.sin(a))
        for m in range(4 if i % 2 else 3):
            q = su + v * (164 + 50 * m)
            if np.linalg.norm(q) < 1090:
                fill(w, q, Z, v, (34 - 7 * m, 18, 47), W.BLUE if m == 0 else SUN, "and that was all that he wanted", 446, 1130)
    for n, (x, z, r) in enumerate(((-560, -330, 0.9), (-470, -560, 0.3), (-620, -60, 1.6), (190, -600, 2.6))):   # I am the dog
        beast(w, P(x, -850, z), UP, P(math.cos(r), 0, -math.sin(r)), SUN if n % 2 else JAR, 1.15 + 0.1 * (n % 2), legs=58, neck=(38, 44), ears=30, nose=38, tail=((-26, 34), (-20, 80)), horns=None, trim=W.BLUE, part="I am the dog", head_turn=0.3)
    for n in range(11):                                                      # he had got all of his soldiers
        a = 0.05 * math.pi + 0.62 * math.pi * n / 10 + 0.0
        q = P(math.cos(a) * 640, -850, math.sin(a) * 640)
        g = W.unit(P(-math.cos(a), 0, -math.sin(a)))
        man(w, q, UP, g, KING if n % 2 else W.BLUE, 1.35, ((0.6, 0.4), (0.5, 0.1)), 0.0, hat=SUN, part="he had got all of his soldiers")
        sd = np.cross(UP, g)
        rod(q + g * 80 + sd * 60, q + g * 80 + sd * 60 + UP * 560, 15, W.BLUE, "he had got all of his soldiers", 52)
        for i in range(14):
            gg = i * W.GOLDEN; r = 82 * math.sqrt((i + 0.5) / 14)
            fill(w, q + g * (96 - 0.0014 * r * r) - sd * 50 + (sd * math.cos(gg) + UP * math.sin(gg)) * r + UP * 150, g, UP, (37, 14, 37), SUN if i < 4 else KING, "he had got all of his soldiers", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -900, 64 * k)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 4:
                fill(w, q, UP, X, (60, 14, 60), W.BLUE if (i // 2 + k // 2) % 2 == 0 else JAR, "in the middle of the town", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "could you just move over a bit", "he put it up to people's faces", "a stick and a bag", "limb", "I am the dog", "he was the king of nearly everywhere", "he had got all of his soldiers", "you are in my sun", "it is a jar", "and that was all that he wanted", "in the middle of the town")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-300, -420, -1260], [-180, -560, -500], 84),
    "king": eye([-60, 260, -1200], [560, -60, -300], 92),
    "side": eye([-1080, 260, -420], [0, -80, 100], 100),
}
PARTS = {"nucleus": "Vault", "membrane": "Zellige", "cytoplasm": ("Coin", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elephant", "Mass", 1), ("Raccoon", "Charge", 3), ("Seal", "Mass", 2), ("Lion", "Mass", 1), ("Mouse", "Time", 3))]
HIVES = []
