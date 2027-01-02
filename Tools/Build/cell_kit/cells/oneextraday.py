"""It is a clock and it is wrong and so is everybody.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "oneextraday"
SEED = 3155
NAME = "They Had Been Going the Right Way All Along"
DESCRIPTION = "He had a bet. He said that you can go round the world in eighty days, and they said no you can not, and he said, right then, I will catch the quarter to nine. And he took one man and one bag. And there was a policeman after him the whole way because he thought that he was a robber. And they went on a ship and they went on a train, and the train just stopped. In a wood. Because nobody had done the next bit. It said in the paper that it was finished! So he bought an elephant. And they got a lady out of a fire. And he missed a boat, and they had a sledge with a sail on it, and he ran out of coal so he bought the ship and he burned it. He burned it while he was on it, all of the top. And he got home and it was too late. It was five minutes. And he sat in his house and he had not got any money and he did not say anything. And she said, would you like to marry me. And he sent the man to ask about it for the Monday. And the man came running back with no hat on. He said, it is not Sunday tomorrow, it is today, I mean it is Saturday. They had gone round the same way as the world does. And if you do that then you get a day given to you, a little bit at a time, and they had never noticed. And he got there with three seconds left. And he had spent all of it. All he got was her."
SUBJECT = "Around the World in Eighty Days, Phileas Fogg and Passepartout, elephant, steamer, railway, international date line"
ORIGIN = {
    "maker": "a bet, and somebody who never got cross",
    "today": "they are home and they think that it is Sunday",
    "needs": "to look at the newspaper",
}
TRAIN, HAT, SHIP = W.TEAMS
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
    ax = W.unit(P(0.14, 0.95, -0.27)); a0, b0 = W.tangent_pair(ax)           # he never got cross
    for m in range(4):
        r = 420 + 58 * m
        k = round(math.tau * r / 66)
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            v = a0 * math.cos(g) + b0 * math.sin(g)
            fill(w, ax * (318 + (12 if m == 3 else 0)) + v * r, ax, v, (math.tau * r / k * 0.93, 26, 53), W.BLUE if m == 3 and i % 3 == 0 else HAT, "it is a hat", 446, 1130)
    for j in range(7):
        r = 318 + 5 * abs(j - 3)
        for i in range(30):
            g = math.tau * i / 30
            v = a0 * math.cos(g) + b0 * math.sin(g)
            fill(w, ax * (368 + 56 * j) + v * r, v, ax, (math.tau * r / 30 * 0.93, 20, 52), W.BLUE if j == 1 or (j == 2 and i % 2) else HAT, "it is a hat", 446, 1130)
    for q in range(46):
        g = q * W.GOLDEN; r = 300 * math.sqrt((q + 0.5) / 46)
        fill(w, ax * 742 + (a0 * math.cos(g) + b0 * math.sin(g)) * r, ax, a0, (70, 18, 70), HAT if q % 6 else W.BLUE, "it is a hat", 446, 1130)
    for e in (-1, 1):                                                        # you could not tell what he was thinking
        for i in range(7):
            fill(w, P(e * (30 + 42 * i), -150 - 22 * math.sin(i * 0.9) + 5 * i * i * 0.5, -458 + 6 * i), -Z, P(e, -0.3 * math.cos(i * 0.9), 0), (52 - 6 * i, 20, 41), W.BLUE if i == 6 else HAT, "you could not tell", 446, 1130)
    for i in range(20):
        g = math.tau * i / 20
        fill(w, P(150 + 92 * math.cos(g), 90 + 92 * math.sin(g), -470), -Z, P(-math.sin(g), math.cos(g), 0), (18, 16, 27), SHIP if i % 5 else W.BLUE, "you could not tell", 446, 1130)
    for i in range(9):
        fill(w, P(246 + 12 * i, 60 - 40 * i, -440 + 16 * i), P(0.5, 0, -1), P(0.3, -1, 0.3), (12, 12, 34), W.BLUE, "you could not tell", 446, 1130)
    tx = W.unit(P(-0.10, 0.90, -0.42)); u0 = W.unit(X - tx * tx[0]); v0 = np.cross(tx, u0)         # round the world
    at = lambda g, r=720.0, h=-90.0: (u0 * math.cos(g) + v0 * math.sin(g)) * r + tx * h
    N = 104
    for i in range(N):
        g = math.tau * i / N
        o = u0 * math.cos(g) + v0 * math.sin(g); tg = -u0 * math.sin(g) + v0 * math.cos(g)
        if 0.16 < i / N < 0.21:                                              # nobody had done the next bit
            if i % 2:
                fill(w, at(g, 720 + 60 * math.sin(i * 7), -130 - 26 * (i % 3)), tx + tg, o + tg * 0.8, (28, 20, 180), W.BLUE, "nobody had done the next bit", 446, 1130)
            continue
        for e in (-1, 1):
            fill(w, at(g, 720 + 62 * e, -78), tx, tg, (20, 24, math.tau * 720 / N * 0.93), W.BLUE if i % 9 == 0 else TRAIN, "round the world", 446, 1130)
        fill(w, at(g, 720, -108), tx, o, (24, 20, 205), HAT if i % 2 else SHIP, "round the world", 446, 1130)
    for c in range(5):                                                       # the quarter to nine
        g = -1.72 + 0.262 * c
        o = u0 * math.cos(g) + v0 * math.sin(g); tg = u0 * math.sin(g) - v0 * math.cos(g)
        q = at(g, 720, 0)
        eng = c == 0
        for i in range(-1, 2):
            for j in range(3 if not eng else 2):
                for e in (-1, 1):
                    fill(w, q + tg * 54 * i + o * 64 * e + tx * (4 + 50 * j), o * e, tg, (47, 17, 50), W.BLUE if j == 1 and not eng else TRAIN, "the quarter to nine", 446, 1130)
            for e in (-1, 0, 1):
                fill(w, q + tg * 54 * i + o * 42 * e + tx * (150 if not eng else 104), tx, tg, (39, 17, 50), HAT if not eng else TRAIN, "the quarter to nine", 446, 1130)
        for i in (-1, 1):
            for e in (-1, 1):
                fill(w, q + tg * 50 * i + o * 74 * e - tx * 32, o * e, tg, (44, 17, 44), SHIP, "the quarter to nine", 446, 1130)
        if eng:
            for i in range(10):
                h = math.tau * i / 10
                fill(w, q + tg * 98 + (o * math.cos(h) + tx * math.sin(h)) * 52 + tx * 50, tg, o * -math.sin(h) + tx * math.cos(h), (40, 18, 32), W.BLUE if i % 2 else TRAIN, "the quarter to nine", 446, 1130)
            for j in range(4):
                fill(w, q + tg * 40 + tx * (132 + 42 * j), tg, tx, (34 + 16 * (j == 3), 34 + 16 * (j == 3), 38), W.BLUE if j == 3 else SHIP, "the quarter to nine", 446, 1130)
            for j in range(6):
                ball(q + tg * (30 - 60 * j) + tx * (320 + 26 * j) + o * 24 * j, 34 + 8 * j, W.BLUE, "the quarter to nine", 34, 12)
            for m in range(3):
                fill(w, q + tg * (120 + 22 * m) - tx * (16 + 12 * m), tg + tx, o, (30, 14, 130 - 34 * m), SHIP, "the quarter to nine", 446, 1130)
    ec = at(math.pi * 0.93, 720, 40); ff = W.unit(P(0.42, 0, -0.9)); ss = np.cross(UP, ff)       # so he bought an elephant
    ec = P(-735, -20, -210)
    ball(ec, (150, 128, 165), SHIP, "he bought an elephant", 46, 15, lambda q: W.BLUE if q[1] > 0.72 else SHIP)
    eh = ec + ff * 190 + UP * 44
    ball(eh, 90, SHIP, "he bought an elephant", 36, 14)
    tube(w, [eh + ff * 80 - UP * 20, eh + ff * 145 - UP * 110, eh + ff * 180 - UP * 210, eh + ff * 260 - UP * 190], [40, 32, 25, 19], SHIP, "he bought an elephant", 8, 40, lambda t, g: W.BLUE if t > 2.6 else SHIP)
    for e in (-1, 1):
        for i in range(12):
            h = math.tau * i / 12
            for r in (28, 72):
                fill(w, eh - ff * 16 + ss * e * (110 + r * math.cos(h)) + UP * (4 + 1.25 * r * math.sin(h)), ff, UP * math.cos(h) - ss * e * math.sin(h), (38, 14, r * 0.5), W.BLUE if r > 50 and i % 2 else SHIP, "he bought an elephant", 446, 1130)
        for m in range(3):
            fill(w, eh + ff * (82 + 30 * m) + ss * e * 42 - UP * (44 + 4 * m), UP, ff, (17 - 3 * m, 16, 30), W.BLUE, "he bought an elephant", 446, 1130)
        ball(eh + ff * 66 + ss * e * 56 + UP * 28, 15, TRAIN, "he bought an elephant", 14, 11)
        for k in (-1, 1):
            tube(w, [ec + ff * 92 * k + ss * e * 80 - UP * 90, ec + ff * 92 * k + ss * e * 84 - UP * 230], [46, 42], SHIP, "he bought an elephant", 8, 45, lambda t, g: W.BLUE if t > 0.75 else SHIP)
    for i in range(-1, 2):
        for e in (-1, 1):
            fill(w, ec + UP * 170 + ff * 50 * i + ss * e * 70, ss * e, ff, (62, 15, 47), HAT if i else W.BLUE, "he bought an elephant", 446, 1130)
    for k, x in enumerate((-46, 46)):
        man(w, ec + UP * 128 + ff * x, UP, ff, TRAIN if k else HAT, 0.85, ((0.4, 0.4), (0.6, 0.8)), 0.0, hat=HAT if k == 0 else None, part="he took one man")
    sc = P(690, -70, -330); d = W.unit(P(-0.35, 0, -0.94)); b = np.cross(UP, d)                  # so he bought the ship and he burned it
    for i in range(-5, 6):
        hw = 92 * (1 - (abs(i) / 6.2) ** 2.2) + 6
        for j in range(3):
            for e in (-1, 1):
                fill(w, sc + d * 54 * i + b * e * hw * (0.70 + 0.15 * j) + UP * (50 * j - 60 + 1.6 * i * i), b * e - UP * 0.3, d, (46, 15, 51), W.BLUE if j == 2 else SHIP, "he burned it while he was on it", 446, 1130)
        if abs(i) < 5 and i % 3:
            fill(w, sc + d * 54 * i + UP * 60, UP, d, (hw * 1.4, 14, 50), HAT, "he burned it while he was on it", 446, 1130)
    for (i, h) in ((-2, 5), (1, 5)):
        for j in range(h):
            fill(w, sc + d * 60 * i + UP * (90 + 46 * j), d, UP, (50, 50, 42), W.BLUE if j == 3 else TRAIN, "he burned it while he was on it", 446, 1130)
    for k in range(26):
        a = k * W.GOLDEN; t = (k * 0.7549) % 1
        q = sc + d * (420 * t - 210) + b * 50 * math.cos(a) + UP * (110 + 70 * ((k * 0.5698) % 1))
        fill(w, q, b, UP + d * 0.4 * math.sin(a), (26, 18, 70), HAT if k % 3 else W.BLUE, "he burned it while he was on it", 446, 1130)
    man(w, sc + d * 230 + UP * 60, UP, d, W.BLUE, 0.8, ((0.4, 1.5), (0.4, 1.5)), 0.2, part="he took one man")
    for k in range(64):                                                      # it is Saturday
        a = k * W.GOLDEN; t = (k * 0.7549) % 1
        q = P(math.cos(a) * (300 + 480 * t), -780 + 190 * ((k * 0.5698) % 1), math.sin(a) * (300 + 480 * t) - 60)
        if np.linalg.norm(q) < 1080:
            n = W.unit(P(math.cos(a) * 0.6, 1.0, math.sin(a) * 0.6 - 0.5))
            fill(w, q, n, W.tangent_pair(n)[0], (88, 14, 118), HAT if k % 8 == 0 else (W.BLUE if k % 3 else TRAIN), "it is not Sunday tomorrow", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you could not tell", "he took one man", "limb", "the quarter to nine", "he bought an elephant", "he burned it while he was on it", "nobody had done the next bit", "round the world", "it is a hat", "it is not Sunday tomorrow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "elephant": eye([-880, 260, -1000], [-620, -30, -240], 84),
    "ship": eye([760, 260, -1080], [620, -20, -260], 86),
    "back": eye([260, 420, 1080], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Stegosaurus", "membrane": "Ranuptheclock", "cytoplasm": ("Ticket", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Charge", 4), ("Angelfish", "Space", 3), ("BlanketOctopus", "Time", 4), ("Amphiprion", "Mass", 4), ("Balistoides", "Time", 4))]
HIVES = []
