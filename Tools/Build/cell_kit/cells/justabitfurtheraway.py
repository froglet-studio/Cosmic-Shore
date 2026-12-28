"""It is a tree with everything on it and there is a pool.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "justabitfurtheraway"
SEED = 3162
NAME = "It Goes Down Exactly As Much As He Does"
DESCRIPTION = "He is standing in it. It is up to his chin. And he is so thirsty, and he bends down, and it goes down. It goes all of the way to the mud. And he stands up and it comes back. And there is a tree and it is hanging right over him, and it has got pears on, and apples and figs and the shiny ones. And he puts his hand up and the wind comes and it puts them just there. It is always just there. It is never a long way. If it was a long way then you would stop. And he had been their friend, they used to have him round for dinner. And he took some home in his pockets to show people. And he did something worse as well, but my teacher said to look at that when I am older, and I looked, and she was right. And it is where the word is from, when somebody says do not tantalise the dog. And my grandad had a box, it was wood and it had three bottles in, and you could see them and you could not get them out, there was a bar across and it was locked. And that is called one as well! It is so that people did not have a drink when you were out. And nobody has got the key. And he is allowed it now, he is ninety, he can have what he likes. And we have still never got it open. He said, leave it. He said, it is the only one that I have still got that I am looking forward to."
SUBJECT = "Tantalus standing in the pool in Tartarus, fruit tree out of reach, receding water, tantalus decanter lock"
ORIGIN = {
    "maker": "his friends, who used to have him round for dinner",
    "today": "it is just there, and it is always just there",
    "needs": "a drink of water",
}
HAIR, WATER, FRUIT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i, q in enumerate(W.fibonacci(520)):                                 # he is standing in it
        front = q[2] < -0.12 and abs(q[0]) < 0.80
        if q[1] < 0.40 and front or q[1] < -0.70:
            continue
        r = 484 + 26 * math.sin(9 * math.atan2(q[0], q[2]) + 5 * q[1])
        fill(w, q * r, q + 0.25 * P(math.cos(9 * q[1]), 0, math.sin(9 * q[1])), UP - q * q[1] + X * 0.25 * math.sin(6 * q[1]), (46, 20, 78), W.BLUE if i % 6 == 0 else HAIR, "his hair", 446, 1130)
    for i in range(17):                                                      # and he had got a beard
        a = -math.pi / 2 + (i - 8) * 0.158
        o = P(math.cos(a), 0, math.sin(a))
        for m in range(6 - abs(i - 8) // 3):
            q = o * (500 + 14 * math.sin(m + i)) - UP * (188 + 45 * m) + X * 14 * math.sin(m * 1.1 + i * 0.7)
            fill(w, q, o, UP - X * 0.2 * math.cos(m * 1.1 + i * 0.7), (64, 24, 43), W.BLUE if (i + m) % 5 == 0 else HAIR, "his beard", 446, 1130)
    for e in (-1, 1):
        for i in range(6):                                                   # eyebrows and eyes
            fill(w, P(e * (66 + 42 * i), 196 + 34 * math.sin(0.5 + i * 0.5) - 6 * i, -462 + 9 * i), -Z, P(e, 0.35 - 0.16 * i, 0), (44 - 4 * i, 24, 40), HAIR if i % 4 else W.BLUE, "it always just gets away", 446, 1130)
        for i in range(12):
            g = math.tau * i / 12
            fill(w, P(e * 158 + 60 * math.cos(g), 96 + 46 * math.sin(g), -466), -Z, P(-math.sin(g), math.cos(g), 0), (24, 24, 28), FRUIT, "it always just gets away", 446, 1130)
        ball(P(e * 158, 120, -486), 24, HAIR, "it always just gets away", 18, 12)
        for m in range(5):
            fill(w, P(e * (30 + 26 * m), -128 - 4 * m * m, -490 + 7 * m), P(0, 0.2, -1), P(e, -0.12 * m, 0), (40 - 4 * m, 22, 27), HAIR if m % 4 else W.BLUE, "it always just gets away", 446, 1130)
    for m in range(5):
        fill(w, P(0, 110 - 44 * m, -468 - 9 * m), -Z, UP, (28 + 7 * m, 26, 41), HAIR, "it always just gets away", 446, 1130)
    for e, reach in ((-1, 0), (1, 70)):                                      # and he puts his hand up
        tube(w, [P(600 * e, -520, -120), P(740 * e, -260, -260), P(730 * e, 30, -330), P(610 * e, 230 + reach, -360)], [92, 78, 62, 50], FRUIT, "he puts his hand up", 12, 48, lambda t, g: W.BLUE if g % 6 == 0 else FRUIT)
        pm = P(585 * e, 290 + reach, -365); f = W.unit(P(-0.35 * e, 0.92, 0)); s = W.unit(P(0.92 * e, 0.35, -0.1)); n = W.unit(np.cross(f, s))
        for i in range(-1, 2):
            for j in range(3):
                fill(w, pm + s * 40 * i + f * 38 * j, n, f, (37, 38, 35), FRUIT, "he puts his hand up", 446, 1130)
        for i in range(4):
            for j in range(4):
                bend = 0.12 * j
                fill(w, pm + s * (54 - 36 * i) * (1 + 0.10 * j) + f * (112 + 34 * j) + n * 0, n, f + s * 0.12 * (1.5 - i), (24 - 3 * j, 24 - 3 * j, 31), W.BLUE if j == 3 else FRUIT, "he puts his hand up", 446, 1130)
        for j in range(3):
            fill(w, pm - s * (74 + 26 * j) + f * (20 + 30 * j), n, f - s * 0.7, (28 - 4 * j, 26, 34), W.BLUE if j == 2 else FRUIT, "he puts his hand up", 446, 1130)
    tk = [P(860, -760, 260), P(880, -330, 300), P(850, 120, 330), P(700, 520, 260), P(360, 720, 60), P(-60, 760, -120), P(-420, 690, -260), P(-700, 610, -300)]
    tube(w, tk, [104, 88, 76, 66, 54, 44, 34, 18], WATER, "a tree with everything on it", 11, 54, lambda t, g: W.BLUE if (g + int(3 * t)) % 5 == 0 else WATER)
    tube(w, [P(850, 160, 320), P(560, 420, 520), P(120, 620, 560), P(-300, 640, 500)], [60, 46, 34, 18], WATER, "a tree with everything on it", 9, 52, lambda t, g: W.BLUE if (g + int(3 * t)) % 5 == 0 else WATER)
    def leaf(c, d, L):
        d = W.unit(d); n = W.unit(np.cross(d, P(0.3, 0.2, 1)))
        for m in range(3):
            fill(w, c + d * L * (m + 0.5) / 3, n, d, ((26, 40, 22)[m] * L / 100, 12, L / 3.3), W.BLUE if m == 1 else WATER, "the wind comes", 446, 1130)
    for k in range(46):
        t = 3.1 + 3.8 * ((k * 0.7549) % 1)
        i = min(6, int(t)); q = tk[i] * (1 - t + i) + tk[i + 1] * (t - i)
        a = k * W.GOLDEN
        leaf(q + P(math.cos(a) * 60, 40 + 30 * math.sin(a), math.sin(a) * 60), P(math.cos(a) - 0.9, 0.35 + 0.5 * math.sin(a * 2), math.sin(a) * 0.8), 118)
    def fruit(c, kind, k):                                                   # pears and apples and figs and the shiny ones
        rod(c + UP * 62 * k, c + UP * 170 * k, 13, W.BLUE, "it is never a long way", 34)
        if kind == 0:
            ball(c, 62 * k, HAIR, "it is never a long way", 30, 14, lambda q: W.BLUE if q[0] < -0.75 else HAIR)
        elif kind == 1:
            ball(c - UP * 22 * k, 60 * k, FRUIT, "it is never a long way", 30, 14, lambda q: W.BLUE if q[0] < -0.8 else FRUIT)
            ball(c + UP * 40 * k, 38 * k, FRUIT, "it is never a long way", 26, 13)
        else:
            for q in W.fibonacci(30):
                fill(w, c + q * 62 * k, q, W.tangent_pair(q)[0], (24, 14, 34), HAIR if q[1] > 0.2 else W.BLUE, "it is never a long way", 446, 1130)
            for i in range(6):
                g = math.tau * i / 6
                fill(w, c - UP * 76 * k + P(math.cos(g), 0, math.sin(g)) * 20, P(math.cos(g), 0, math.sin(g)), UP, (17, 12, 34), HAIR, "it is never a long way", 446, 1130)
    for n, (x, y, z, k) in enumerate(((-640, 520, -430, 1.05), (-440, 545, -440, 0.95), (-230, 560, -400, 1.1), (30, 590, -330, 0.95), (270, 560, -330, 1.1), (500, 545, -330, 1.0), (700, 470, -280, 1.1), (-780, 420, -260, 0.9), (200, 480, 640, 1.2), (-160, 500, 640, 1.1), (560, 260, 620, 1.2))):
        fruit(P(x, y, z), n % 3, k)
    for m in range(9):                                                       # and it goes down
        r = 560 + 56 * m
        k = round(math.tau * r / 70)
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = P(math.cos(g), 0, math.sin(g))
            y = -430 + 20 * math.sin(m * 1.5) - 3 * m
            if np.linalg.norm(o * r + UP * y) < 1100 and (i + m) % 5:
                fill(w, o * r + UP * y, UP - o * 0.45 * math.cos(m * 1.5), P(-o[2], 0, o[0]), (50, 14, math.tau * r / k * 0.92), W.BLUE if m % 3 == 0 else WATER, "it goes down", 446, 1130)
    bx = P(-30, -730, -560)                                                  # my grandad had a box
    for i in range(-5, 6):
        for k in range(-1, 2):
            fill(w, bx + P(58 * i, -110, 58 * k), UP, X, (54, 26, 54), HAIR if i % 5 else W.BLUE, "you could not get them out", 446, 1130)
        fill(w, bx + P(58 * i, 128, -40), UP, X, (40, 26, 54), W.BLUE if i == 0 else HAIR, "you could not get them out", 446, 1130)
    for e in (-1, 1):
        for j in range(5):
            fill(w, bx + P(318 * e, -78 + 50 * j, -10), X * e, UP, (110, 24, 46), HAIR if j % 4 else W.BLUE, "you could not get them out", 446, 1130)
    for i in (-1, 0, 1):
        o = bx + P(185 * i, -90, 0)
        for m in range(6):
            r = (70, 74, 72, 40, 26, 34)[m]
            for g0 in range(10):
                g = math.tau * g0 / 10
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, o + UP * (20 + 40 * m) + v * r, v, UP, (math.tau * r / 10 * 0.9, 13, 37), W.BLUE if m > 3 or g0 % 5 == 0 else (FRUIT if i else WATER), "you could not get them out", 446, 1130)
    fill(w, bx + P(0, 92, -78), -Z, UP, (54, 22, 62), FRUIT, "nobody has got the key", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it always just gets away", "he puts his hand up", "it is never a long way", "nobody has got the key", "you could not get them out", "his beard", "his hair", "the wind comes", "a tree with everything on it", "it goes down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([-420, 380, -1180], [-420, 330, -340], 84),
    "fruit": eye([420, 760, -1000], [120, 420, -300], 92),
    "box": eye([160, -560, -1240], [-20, -640, -500], 84),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Grapes", "cytoplasm": ("Pip", "even"), "sky": "Well"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Clawfish", "Space", 4), ("Shoebill", "Mass", 4), ("Mudskipper", "Charge", 4), ("Carassius", "Time", 4), ("Waterscorpion", "Time", 4))]
HIVES = []
