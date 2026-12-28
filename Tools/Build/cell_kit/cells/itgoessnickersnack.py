"""It is a thing and nobody knows what any of it means.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itgoessnickersnack"
SEED = 3146
NAME = "I Know What It Did but Not What It Was"
DESCRIPTION = "It has got jaws that bite and claws that catch, and eyes that are on fire, and it burbles. And I do not know what burbling is but I know that I would not like it. And his dad said to be careful of it, and so he went straight out and looked for it. And he had a sword, and it was a vorpal one. And nobody knows what that is! The man who made it up said that he did not know either. Somebody wrote to him and asked. And he had a rest by a tree, and he was having a think, and that is when it came. And it goes snicker-snack. And he left it there, and he went home with just the head. And his dad was so pleased that he said callooh. And the first bit is the same as the last bit, it is all of the toves going round and round on the grass. So it was teatime when it started and it is still teatime. And you can tell what is happening all the way. My brother is only four and he got under the table. And we had to do nouns, and I said that it is good for that. You do not have to know what it is and you can still tell that it is one. And two of them got out. He made up chortle and he made up galumph, and people use them, my nan says chortle. And they are in the dictionary next to the real ones. And I made one up and it is snobble. And I am waiting."
SUBJECT = "Jabberwocky by Lewis Carroll, vorpal sword, Tumtum tree, slithy toves, invented words, chortle"
ORIGIN = {
    "maker": "a word, and it had to be something after that",
    "today": "it has come through the wood and it is burbling",
    "needs": "a vorpal one",
}
IT, WOOD, BOY = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i, q in enumerate(W.fibonacci(400)):                                 # it has got jaws that bite and claws that catch
        if q[2] < -0.40 and np.hypot(q[0], q[1]) < 0.86 or q[1] < -0.88:
            continue
        fill(w, q * P(530, 530, 570), q, UP - q * q[1] + X * 0.01, (62, 8, 74), W.BLUE if (int(q[1] * 7 + 20) % 4 == 0 and q[2] < 0.2) else IT, "nobody knows what it is", 446, 1130)
    for i in range(15):                                                      # it has got buttons
        a = math.tau * i / 15
        o = P(math.cos(a), math.sin(a), 0)
        fill(w, o * 510 - Z * 215, o * 0.5 - Z, o, (70, 18, 96), W.BLUE if i % 3 == 0 else IT, "nobody knows what it is", 446, 1130)
    nk = [P(-300, 440, -60), P(-470, 620, -200), P(-420, 700, -400), P(-250, 600, -560)]
    tube(w, nk, [120, 92, 78, 74], IT, "a neck", 11, 46, lambda t, g: W.BLUE if int(t * 7) % 3 == 2 else IT)
    h = P(-170, 510, -640); f = W.unit(P(0.72, -0.44, -0.54)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    ball(h, (112, 100, 112), IT, "jaws that bite", 38, 8)
    for e, tl in ((1, 0.30), (-1, -0.42)):
        d = W.unit(f + u * tl)
        for m in range(6):
            fill(w, h + d * (112 + 36 * m) + u * 8 * e, u * e, d, (104 - 9 * m, 24, 34), W.BLUE if m == 5 else IT, "jaws that bite", 446, 1130)
            for i in (-1, 1):
                fill(w, h + d * (120 + 36 * m) + s * i * (42 - 4 * m) - u * 22 * e, s, u, (15, 13, 36), W.BLUE, "jaws that bite", 446, 1130)
    for e in (-1, 1):                                                        # and eyes that are on fire
        ball(h + s * e * 74 + u * 82 + f * 30, 40, BOY, "eyes that are on fire", 24, 14)
        for i in range(6):
            fill(w, h + s * e * (96 + 36 * i) + u * (96 - 6 * i * i) - f * (20 + 22 * i), u, s * e - f * 0.5, (13, 12, 40), W.BLUE, "jaws that bite", 446, 1130)
        for i in range(3):
            fill(w, h + s * e * (50 + 20 * i) - f * (50 + 34 * i) + u * (70 + 30 * i), s, u - f, (22 - 4 * i, 18, 42), W.BLUE if i == 2 else IT, "jaws that bite", 446, 1130)
    for e in (-1, 1):                                                        # it comes whiffling
        root = P(330 * e, 350, 260)
        for k in range(5):
            tip = P((880 - 40 * abs(k - 1)) * e, 640 - 250 * k, 330 - 60 * k)
            tip = tip * min(1, 1060 / np.linalg.norm(tip))
            for i in range(10):
                q = root + (tip - root) * (i + 0.5) / 10 + UP * 70 * math.sin(math.pi * i / 10)
                fill(w, q, Z, tip - root, (24, 24, np.linalg.norm(tip - root) / 10 * 0.9), W.BLUE if i == 9 else IT, "wings", 446, 1130)
            if k < 4:
                tip2 = P((880 - 40 * abs(k)) * e, 640 - 250 * (k + 1), 330 - 60 * (k + 1)); tip2 = tip2 * min(1, 1060 / np.linalg.norm(tip2))
                for i in range(2, 9):
                    A = root + (tip - root) * (i + 0.5) / 10; B = root + (tip2 - root) * (i + 0.5) / 10
                    n = max(1, round(np.linalg.norm(B - A) / 60))
                    for j in range(n):
                        q = A + (B - A) * (j + 0.5) / n + UP * 40 * math.sin(math.pi * i / 10)
                        fill(w, q, Z + UP * 0.2, B - A, (52, 24, np.linalg.norm(B - A) / n * 0.9), W.BLUE if (i + j) % 5 == 0 else BOY, "wings", 446, 1130)
        tube(w, [P(420 * e, 60, -300), P(640 * e, -60, -430), P(560 * e, -160, -640)], [70, 54, 42], IT, "claws that catch", 8, 46, lambda t, g: W.BLUE if 0.9 < t < 1.1 else IT)
        for k in range(4):
            v = W.unit(P(-0.35 * e + 0.32 * (k - 1.5), -0.35 - 0.1 * k, -0.7))
            for i in range(3):
                fill(w, P(560 * e, -170, -650) + v * (40 + 42 * i) - UP * 7 * i * i, UP, v, (28 - 7 * i, 22 - 5 * i, 40), W.BLUE if i == 2 else IT, "claws that catch", 446, 1130)
        tube(w, [P(270 * e, -480, 60), P(400 * e, -640, -60), P(330 * e, -790, -110)], [118, 92, 66], IT, "it has got feet as well", 11, 48, lambda t, g: W.BLUE if t > 1.6 else IT)
        for k in range(-1, 2):
            fill(w, P((330 + 50 * k) * e, -822, -210), UP, P(0.25 * k * e, 0, -1), (40, 34, 120), W.BLUE if k == 0 else IT, "it has got feet as well", 446, 1130)
    tube(w, [P(120, -560, 420), P(470, -700, 520), P(760, -640, 330), P(860, -480, 60), P(760, -330, -120)], [100, 78, 56, 38, 20], IT, "a tail", 10, 50, lambda t, g: W.BLUE if int(t * 5) % 4 == 3 else IT)
    c = P(130, -800, -700)                                                   # and he had a sword
    f = W.unit(P(-0.35, 0, 0.8))
    man(w, c, UP, f, BOY, 1.85, ((0.55, 1.6), (0.5, 1.4)), 0.5, hat=W.BLUE, part="he had a sword")
    a0 = c + UP * 440 + f * 90
    d = W.unit(P(-0.30, 0.93, 0.15)); sd = W.unit(np.cross(d, Z))
    for i in range(8):                                                       # and it goes snicker-snack
        fill(w, a0 + d * (60 + 45 * i), Z, d, (44 - 4 * (i > 5) * (i - 4), 18, 43), W.BLUE if i % 4 == 3 else BOY, "it is a vorpal one", 446, 1130)
    fill(w, a0 + d * 24, Z, sd, (24, 24, 130), W.BLUE, "it is a vorpal one", 446, 1130)
    t0 = P(690, -850, -330)                                                  # he had a rest by a tree
    for i in range(16):
        r = 78 - 3 * i
        for k in range(7):
            g = math.tau * k / 7 + 0.25 * i
            v = P(math.cos(g), 0, math.sin(g))
            q = t0 + UP * 56 * i + X * 42 * math.sin(i * 0.4) + v * r
            if np.linalg.norm(q) < 1085:
                fill(w, q, v, UP, (math.tau * r / 7 * 0.9, 16, 53), W.BLUE if (i + k) % 5 == 0 else WOOD, "a tree", 446, 1130)
    for k in range(17):
        a = k * W.GOLDEN; r = 260 * math.sqrt((k + 0.5) / 17)
        q = t0 + P(math.cos(a) * r - 30, 900 - 0.0012 * r * r, math.sin(a) * r)
        if np.linalg.norm(q) < 1040:
            ball(q, 62, WOOD, "a tree", 42, 22, lambda q: W.BLUE if q[1] > 0.7 else WOOD)
    for (x, z, r) in ((-420, -640, 0.5), (-640, -470, 2.0), (-250, -800, -0.9)):   # it is all of the toves
        c = P(x, -795, z); f = W.unit(P(math.cos(r), 0, math.sin(r)))
        ball(c, (62, 50, 62), BOY, "all of the toves", 30, 13, lambda q: W.BLUE if q[1] < -0.4 else BOY)
        for i in range(9):
            g = 1.3 * i
            b = np.cross(UP, f)
            fill(w, c + f * (70 + 20 * i) + (UP * math.sin(g) + b * math.cos(g)) * 17 + UP * 20, f, UP * math.cos(g) - b * math.sin(g) + f * 0.5, (15, 14, 28), WOOD if i % 2 else W.BLUE, "all of the toves", 446, 1130)
        for i in range(5):
            fill(w, c - f * (64 + 24 * i) + UP * (10 + 10 * i), UP, f, (20, 16, 22), W.BLUE if i % 2 else BOY, "all of the toves", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            x, z = 64 * i, 64 * k
            q = P(x, -858 + 22 * math.sin(x / 130) * math.cos(z / 150), z)
            if np.linalg.norm(q) < 1105 and (i * 2 + k) % 5:
                fill(w, q, UP, X + Z * 0.3 * math.sin(k), (59, 30, 59), W.BLUE if (i + 2 * k) % 7 == 0 else WOOD, "the grass", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had a sword", "it is a vorpal one", "limb", "eyes that are on fire", "jaws that bite", "all of the toves", "claws that catch", "a neck", "a tree", "nobody knows what it is", "it has got feet as well", "a tail", "wings", "the grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([140, 300, -1200], [-140, 440, -520], 88),
    "boy": eye([420, -480, -1160], [40, -520, -520], 92),
    "back": eye([-480, 420, 980], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Storybook", "membrane": "Thistles", "cytoplasm": ("Burr", "even"), "sky": "Aboutthemenu"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Mass", 4), ("Hylobates", "Charge", 4), ("Tarsier", "Time", 4), ("Uroplatus", "Space", 4), ("Lepas", "Time", 4))]
HIVES = []
