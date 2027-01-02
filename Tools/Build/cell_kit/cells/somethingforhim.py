"""It is a boat and he will not say hello.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somethingforhim"
SEED = 3182
NAME = "He Only Goes the One Way"
DESCRIPTION = "It is dark and there is a river, and there is a man, and you have to give him a penny. That is why they put one in your mouth. So that you do not lose it. And if you have not got one, then he does not shout at you, he just does not let you on, and you have to walk up and down at the side for a hundred years. And there are loads of them. They all hold out their hands. And he has got a beard and he has got a horrible old coat with a knot in it, and he pushes it with a pole, and he puts all of the pennies in a bag. And I do not know what he spends it on. And on the other side there is a dog, and it has got three heads, and it is very pleased when you come. It is only if you go back. And a man got past it once because he played it some music, and a lady did because she had a cake. And my grandad had a lot of change in his pocket always. It was for the car park. And I went to look in his coat and it was still in there, and I said, is that enough, and my mum said, yes. That is plenty."
SUBJECT = "Charon the ferryman on the Styx, coin in the mouth, souls waiting on the bank, Cerberus"
ORIGIN = {
    "maker": "the dark, and somebody who had to have a job",
    "today": "it is a long queue",
    "needs": "another hundred years, or a penny",
}
COAT, RIVER, GHOST = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for m in range(15):                                                      # he will not say hello
        t = m / 14
        y = 690 - 1160 * t
        r = 640 * math.sin(math.pi * (0.13 + 0.42 * min(1, 2.2 * t))) if t < 0.45 else 640 + 60 * (t - 0.45)
        n = max(8, round(math.tau * r / 82))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            if v[2] < -0.30 and abs(v[0]) < (0.0 if t < 0.18 else min(0.72, 2.6 * (t - 0.18)) if t < 0.72 else 0.72 - 1.9 * (t - 0.72)):
                continue
            fold = 26 * math.sin(9 * a + 2 * t)
            q = P(v[0] * (r + fold), y, v[2] * (r + fold) * 0.88 + 60 * (1 - t))
            if 470 < np.linalg.norm(q) < 1115:
                fill(w, q, v + UP * (0.8 * (0.45 - t) if t < 0.45 else 0), UP - v * (0.6 * (0.45 - t) if t < 0.45 else 0), (math.tau * r / n * 0.93, 14, 78), W.BLUE if fold > 21 else COAT, "he had got a horrible old coat", 446, 1130)
    for i in range(34):                                                      # the edge of his hood
        a = math.tau * i / 34
        q = P(math.sin(a) * (430 + 30 * math.cos(a)), 30 + 470 * math.cos(a) + 40 * (math.cos(a) > 0.9), -430 + 60 * abs(math.sin(a)))
        fill(w, q, P(math.sin(a), math.cos(a), -0.9), P(math.cos(a), -math.sin(a), 0), (74, 44, 82), W.BLUE if i % 5 == 0 else COAT, "he will not say hello", 446, 1130)
    for k in range(-5, 6):                                                   # and he had got a beard
        for m in range(6 - abs(k) // 2):
            q = P(42 * k + 10 * math.sin(m + k), -455 - 56 * m - 3 * k * k * 0 + 5 * abs(k), -430 - 12 * m)
            fill(w, q, -Z, UP + X * 0.15 * math.sin(k + m), (36, 20, 53), W.BLUE if (k + m) % 3 else GHOST, "he had got a beard", 446, 1130)
    for e, p2 in ((-1, P(-600, -330, -590)), (1, P(690, 60, -590))):
        tube(w, [P(e * 590, 40, -60), P(e * 800, -120, -300), p2], [150, 130, 96], COAT, "he had got a horrible old coat", 11, 54, lambda t, g: W.BLUE if t > 1.7 else COAT)
        for i in range(4):
            for m in range(3):
                q = p2 + P(-e * (30 + 34 * m) if e < 0 else -20 + 10 * m, (-54 + 34 * i), -80 - 10 * m)
                fill(w, q, -Z, X, (28, 26, 32), W.BLUE if m == 2 else GHOST, "he only goes the one way", 446, 1130)
    rod(P(690, 730, -560), P(700, -900, -500), 40, W.BLUE, "he pushes it with a pole", 52, 0)
    bp = P(-560, -440, -690)                                                 # he puts all of the pennies in a bag
    ball(bp - UP * 60, (92, 104, 80), COAT, "he puts all of the pennies in a bag", 34, 14, lambda q: W.BLUE if q[1] > 0.8 else COAT)
    for i in range(9):
        a = 2.4 * i
        fill(w, bp + P(46 * math.cos(a), 64 + 16 * (i % 3), 40 * math.sin(a)), P(math.cos(a), 1.2, math.sin(a)), X, (44, 13, 44), RIVER if i % 3 else W.BLUE, "you have to give him a penny", 446, 1130)
    d = P(1, 0, 0)                                                           # it is a boat
    for i in range(-14, 15):
        x = 62 * i
        hw = 235 * math.sqrt(max(0.02, 1 - (i / 14.6) ** 2)); up = 1.25 * max(0, abs(i) - 5) ** 2 * 1.6
        for e in (-1, 1):
            for m in range(4):
                q = P(x, -790 + 48 * m + up, -230 + e * hw * (0.55 + 0.15 * m))
                if np.linalg.norm(q) < 1115:
                    fill(w, q, P(0, -0.5, e), X, (46, 22, 59), W.BLUE if m == 3 else COAT if (i + m) % 5 else GHOST, "it is a boat", 446, 1130)
        for j in range(-2, 3):
            q = P(x, -826 + up, -230 + hw * 0.24 * j)
            if np.linalg.norm(q) < 1115:
                fill(w, q, UP, X, (hw * 0.23, 22, 58), COAT if i % 3 else W.BLUE, "it is a boat", 446, 1130)
    def ghost(c, k, f, arms, dm=GHOST):                                      # there are loads of them
        f = W.unit(f); s = np.cross(UP, f)
        for m in range(7):
            t = m / 6
            r = (30 + 50 * t + 8 * math.sin(4 * t)) * k
            for i in range(10):
                a = math.tau * (i + 0.5 * (m % 2)) / 10
                v = f * math.cos(a) + s * math.sin(a)
                fill(w, c + UP * (190 - 36 * m) * k + v * r + s * 10 * math.sin(3 * t), v, UP, (math.tau * r / 10 * 0.9, 13, 33 * k), W.BLUE if m == 6 or (i + m) % 6 == 0 else dm, "there are loads of them", 446, 1130)
        h = c + UP * 236 * k
        for q in W.fibonacci(34):
            if q @ f < 0.72:
                fill(w, h + q * P(40, 46, 40) * k, q, W.tangent_pair(q)[0], (24 * k, 13, 24 * k), W.BLUE if q[1] > 0.8 else dm, "there are loads of them", 446, 1130)
        for e in (-1, 1):
            fill(w, h + f * 38 * k + s * e * 15 * k + UP * 5, f, UP, (13, 17, 20 * k), COAT, "there are loads of them", 446, 1130)
            T.limb(w, [c + UP * 165 * k + s * e * 42 * k, c + UP * (150 + 22 * arms) * k + s * e * 62 * k + f * 60 * k, c + UP * (150 + 60 * arms) * k + s * e * 42 * k + f * 124 * k], 18 * k, dm, 30)
        fill(w, c + UP * (166 + 60 * arms) * k + f * 146 * k, UP, f, (36, 13, 36), RIVER, "you have to give him a penny", 446, 1130)
    for n, (x, z, k) in enumerate(((-420, -720, 1.25), (-170, -800, 1.1), (90, -770, 1.2), (330, -730, 1.0), (-660, -590, 1.0))):
        ghost(P(x, -905 + 0 * n, z) * 0.955, k, P(-x * 0.0006, 0.0, 1) if n % 2 else P(0.35, 0, -0.9), 0.8 - 0.3 * (n % 3))
    ghost(P(-330, -750, -230), 1.25, P(0.2, 0, -1), 0.2); ghost(P(230, -750, -230), 1.15, P(-0.2, 0, -1), 0.6)
    dg = P(690, -780, 130); f = W.unit(P(-0.2, 0, -1)); s = np.cross(UP, f)    # on the other side there is a dog
    beast(w, dg, UP, f, GHOST, 2.2, legs=60, neck=(30, 30), ears=30, nose=44, tail=((-24, 40), (-12, 96)), horns=None, trim=W.BLUE, part="there is a dog and it has got three heads", head_turn=0.0)
    for e in (-1, 1):
        h = dg + UP * 300 + f * 150 + s * e * 150
        T.limb(w, [dg + UP * 200 + f * 90, dg + UP * 250 + f * 120 + s * e * 80, h], 44, GHOST, 44)
        ball(h, 66, GHOST, "there is a dog and it has got three heads", 32, 14)
        for i in range(3):
            fill(w, h + (f + s * e * 0.2) * (70 + 30 * i) - UP * 14, UP, f, (52 - 10 * i, 40, 28), W.BLUE if i == 2 else GHOST, "there is a dog and it has got three heads", 446, 1130)
        for g in (-1, 1):
            fill(w, h + UP * 74 + s * g * 38, f, UP, (30, 18, 54), W.BLUE, "there is a dog and it has got three heads", 446, 1130)
            fill(w, h + UP * 22 + s * g * 30 + f * 66, f, UP, (20, 18, 20), COAT, "there is a dog and it has got three heads", 446, 1130)
    for i in range(-16, 17):                                                 # it is dark and there is a river
        for k in range(-15, 15):
            q = P(62 * i, 0, 62 * k)
            ph = q[2] / 62 + 1.6 * math.sin(q[0] / 260)
            q[1] = -935 + 24 * math.sin(ph)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP - Z * 0.4 * math.cos(ph), X, (58, 24, 58), W.BLUE if math.sin(ph) > 0.80 else RIVER, "there is a river", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you have to give him a penny", "he only goes the one way", "he pushes it with a pole", "he will not say hello", "he had got a beard", "he puts all of the pennies in a bag", "limb", "there are loads of them", "there is a dog and it has got three heads", "it is a boat", "he had got a horrible old coat", "there is a river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queue": eye([-420, -440, -1280], [-150, -640, -400], 88),
    "dog": eye([1040, -240, -820], [560, -480, 0], 94),
    "bag": eye([-860, -60, -1060], [-300, -200, -200], 92),
}
PARTS = {"nucleus": "Lamp", "membrane": "Skulls", "cytoplasm": ("Coin", "even"), "sky": "Cavemouth"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 4), ("Paradisaea", "Charge", 4), ("ViolinBeetle", "Mass", 4), ("PeacockSpider", "Time", 4), ("Minnow", "Charge", 5))]
HIVES = []
