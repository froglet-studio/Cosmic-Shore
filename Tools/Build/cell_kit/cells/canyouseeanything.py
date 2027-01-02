"""It is a little hole and he is looking through it with a candle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "canyouseeanything"
SEED = 3186
NAME = "It Took a Minute for It to Get Used to the Light"
DESCRIPTION = "He had been looking for years and years and there was only enough money for one more go. And the boy who brought the water found a step. And it was under the sand, under some old huts, and there were sixteen. And there was a door, and there was a passage full of stones, and there was another door. And he made a hole in the corner of it. It was only a little hole. And hot air came out, and it made the candle go funny. It had been in there for three thousand years, that air. And he put his face up to it. And everybody was stood behind him and nobody could see, and nobody said anything, and he did not say anything. And they said, can you see anything. And he said, yes. Wonderful things. And it was all gold, and it was all just piled up, there were beds that were like cows, and chairs, and there were wheels off of something, and there were two men standing by a wall and they were not real. And somebody had left some flowers. And there was a box of his dinner, and there was a chair, and it was a little one, it was from when he was small. My mum has got my wellies in the loft from when I was two. I went up with a torch."
SUBJECT = "Howard Carter opening Tutankhamun's tomb in 1922, candle at the hole, gilded couches, chariot wheels, guardian statues"
ORIGIN = {
    "maker": "three thousand years with the door shut",
    "today": "somebody has asked him if he can see anything",
    "needs": "him to say something",
}
WALL, GOLD, MAN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def side(y):                                                             # and it was all gold
        return 470 + (150 * math.sin(math.pi * min(1, max(0, (430 - y) / 900)) * 0.5)) if y < 430 else 470 * math.sqrt(max(0.02, 1 - ((y - 430) / 270) ** 2))
    for m in range(23):
        y = 690 - 54 * m
        W0 = side(y) + (60 if y < -330 else 0)
        n = 13
        for e in (-1, 1):
            for i in range(n):
                a = -1.05 + (math.pi * 0.98) * i / (n - 1)
                v = P(e * math.cos(a), 0, math.sin(a))
                q = P(e * math.cos(a) * W0, y, math.sin(a) * 430 + 30)
                if (y < 400 and math.sin(a) < -0.60 and abs(q[0]) < 400) or np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1112:
                    continue
                fill(w, q, v, UP, (math.pi * (W0 + 430) / 2 / n * 0.98, 18, 49), W.BLUE if m % 2 else GOLD, "wonderful things, he said", 446, 1130)
    for e in (-1, 1):                                                        # it hung down on both sides
        for m in range(11):
            for j in range(3):
                q = P(e * (300 + 62 * j - 2 * m), -330 - 52 * m, -430 - 6 * m)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, P(e * 0.15, 0, -1), X, (46, 22, 58), W.BLUE if m % 2 else GOLD, "wonderful things, he said", 446, 1130)
    for i in range(22):
        a = math.pi * (0.04 + 0.92 * i / 21)
        q = P(math.cos(a) * 455, 150 + 330 * math.sin(a), -390 + 30 * math.sin(a))
        fill(w, q, P(math.cos(a), math.sin(a), -0.8), P(-math.sin(a), math.cos(a), 0), (62, 34, 64), W.BLUE if i % 3 == 0 else GOLD, "wonderful things, he said", 446, 1130)
    sn = [P(-40, 560, -330), P(-46, 640, -430), P(-44, 730, -400), P(-40, 780, -470)]              # a snake on his hat, and a bird
    tube(w, sn, [40, 48, 56, 32], GOLD, "there was a snake on his hat", 8, 34, lambda t, g: W.BLUE if g % 3 == 0 else GOLD)
    for i in range(3):
        for j in (-1, 0, 1):
            fill(w, P(60 + 24 * j * (1 - 0.3 * i), 560 + 44 * i, -400 - 30 * i), P(0, 0.3, -1), UP, (24 - 5 * i, 28, 42), WALL if i == 2 else GOLD, "there was a snake on his hat", 446, 1130)
    for m in range(9):                                                       # and a beard with a plait in it
        fill(w, P(0, -470 - 44 * m, -450 - 3 * m), -Z, UP + X * 0.4 * (-1) ** m, (66 - 2 * m + (16 if m == 8 else 0), 54, 38), W.BLUE if m % 2 else MAN, "wonderful things, he said", 446, 1130)
    def guard(x, z, ff):                                                     # there were two men by a wall and they were not real
        c = P(x, -860, z); f = W.unit(ff); s = np.cross(UP, f)
        man(w, c, UP, f, WALL, 3.3, ((0.55, -0.1), (0.7, 0.4)), 0.35, part="two men and they were not real")
        h = c + UP * 3.3 * 186
        for m in range(4):
            for i in range(-3, 4):
                fill(w, h - f * (10 + 4 * i * i * 0) + s * i * (32 + 5 * m) + UP * (50 - 44 * m) - f * 40 + f * (60 if abs(i) == 3 and m > 0 else 0), -f + s * 0.35 * i, UP, (32 + 5 * m, 20, 42), W.BLUE if m % 2 else GOLD, "two men and they were not real", 446, 1130)
        for m in range(4):
            r = 88 + 16 * m
            for i in range(13):
                a = math.tau * i / 13; v = f * math.cos(a) + s * math.sin(a)
                fill(w, c + UP * 3.3 * (96 - 13 * m) + v * r, v, UP, (math.tau * r / 13 * 0.9, 18, 40), W.BLUE if i % 3 == 0 else GOLD, "two men and they were not real", 446, 1130)
        st = c + f * 210 + s * 130
        rod(st, st + UP * 640, 26, GOLD, "two men and they were not real", 52, 4)
    guard(-690, -40, P(0.45, 0, -0.9)); guard(690, -40, P(-0.45, 0, -0.9))
    def bed(c, d, k):                                                        # there were beds that were like cows
        d = W.unit(d); s = np.cross(UP, d)
        for i in range(-6, 7):
            for j in range(-2, 3):
                fill(w, c + d * 52 * i * k + s * j * 44 * k + UP * (0.8 * i * i), UP, d, (41 * k, 20, 50 * k), GOLD if (i + j) % 3 else W.BLUE, "beds that were like cows", 446, 1130)
        for e in (-1, 1):
            for i in (-5, 5):
                rod(c + d * 52 * i * k + s * e * 88 * k - UP * 170 * k, c + d * 52 * i * k + s * e * 88 * k, 30, GOLD, "beds that were like cows", 44)
            h = c + d * 370 * k + s * e * 88 * k + UP * 90 * k
            ball(h, (44 * k, 40 * k, 40 * k), GOLD, "beds that were like cows", 24, 13)
            for m in range(3):
                fill(w, h + d * (46 + 24 * m) * k - UP * 12 * m, UP, d, ((44 - 8 * m) * k, 34 * k, 24 * k), W.BLUE if m == 2 else GOLD, "beds that were like cows", 446, 1130)
            for g in (-1, 1):
                for m in range(4):
                    fill(w, h + UP * (44 + 26 * m) * k + s * g * (20 + 22 * math.sin(0.9 * m)) * k, d, UP + s * g * (0.8 - 0.5 * m), (15, 15, 30 * k), W.BLUE, "beds that were like cows", 446, 1130)
    bed(P(-330, -700, 300), P(-0.75, 0, -0.66), 1.0); bed(P(420, -720, 260), P(0.75, 0, -0.66), 0.95)
    def wheel(c, n, R):                                                      # there were wheels off of something
        n = W.unit(n); a1, b1 = W.tangent_pair(n); k = round(math.tau * R / 44)
        for i in range(k):
            a = math.tau * i / k; v = a1 * math.cos(a) + b1 * math.sin(a)
            fill(w, c + v * R, v, np.cross(n, v), (36, 28, 42), W.BLUE if i % 5 == 0 else MAN, "wheels off of something", 446, 1130)
        for i in range(6):
            v = a1 * math.cos(math.tau * i / 6) + b1 * math.sin(math.tau * i / 6)
            fill(w, c + v * R * 0.52, n, v, (24, 20, R * 0.72), GOLD, "wheels off of something", 446, 1130)
    wheel(P(-560, -640, -420), P(0.5, 0.25, -1), 150); wheel(P(-430, -720, -500) + P(150, 0, 0), P(0.1, 0.4, -1), 120); wheel(P(560, -660, -420), P(-0.5, 0.3, -1), 140)
    for i in range(5):                                                       # a little chair, from when he was small
        for j in range(4):
            fill(w, P(330 + 38 * i, -770 + 38 * j, -560), -Z, UP, (34, 18, 34), W.BLUE if (i + j) % 2 else GOLD, "it was a little one", 446, 1130) if i < 4 else None
    for i in range(4):
        for j in range(3):
            fill(w, P(330 + 38 * i, -790, -600 - 38 * j), UP, X, (34, 18, 34), GOLD, "it was a little one", 446, 1130)
        rod(P(330 + 114 * (i % 2), -880, -600 - 76 * (i // 2)), P(330 + 114 * (i % 2), -800, -600 - 76 * (i // 2)), 18, W.BLUE, "it was a little one", 38)
    for i in range(-14, 15):                                                 # it was only a little hole
        for m in range(19):
            x = 74 * (i + 0.5 * (m % 2)); y = -930 + 58 * m
            z = -560 + 0 * y
            r = math.hypot(x, y + 60)
            if r < 560 + 40 * math.sin(4 * math.atan2(y + 60, x)) or y > 330 or (y > -60 and abs(x) < 700):
                continue
            q = P(x, y, z + 500 * (1 - 1) + 120 * (abs(x) > 600))
            if np.linalg.norm(q) < 1112 and abs(x) > 380:
                fill(w, q, -Z, X, (53, 40, 69), W.BLUE if (3 * i + 5 * m) % 13 == 0 else WALL, "he made a hole in the corner", 446, 1130)
    c = P(-90, -880, -700) * 0.98                                            # and he did not say anything
    man(w, c, UP, P(0.15, 0, 1), MAN, 1.65, ((0.6, 1.0), (0.8, 0.7)), 0.12, hat=MAN, part="he did not say anything")
    cd = c + P(100, 1.65 * 205, 60)                                          # it made the candle go funny
    rod(cd - UP * 50, cd + UP * 34, 26, W.BLUE, "it made the candle go funny", 30)
    for i in range(12):
        t = i / 11
        fill(w, cd + UP * (48 + 100 * t) + X * 34 * t * t + P(math.cos(2.4 * i), 0, math.sin(2.4 * i)) * 18 * (1 - t), P(math.cos(2.4 * i), 0.2, math.sin(2.4 * i)), UP, (22, 14, 36), GOLD, "it made the candle go funny", 446, 1130)
    for n, x in enumerate((-300, 150, 330)):                                 # and they said, can you see anything
        man(w, P(x, -860, -640 - 20 * (n == 1)), UP, P(-0.4 * np.sign(x + 90), 0, 1), MAN, 1.3, ((0.5, 0.2 + 0.4 * n), (0.6, -0.2)), 0.15, hat=(None, W.BLUE, MAN)[n], part="can you see anything, they said") if x != 330 else None
    for m in range(9):                                                       # the boy who brought the water found a step
        for i in range(-13, 14):
            q = P(72 * i, -905 - 0.0 * m + 26 * (m - 4) * (m > 4), -560 + 118 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, X, (112, 24, 67), W.BLUE if (i + m) % 4 == 0 else WALL if (i * 2 + m) % 3 else MAN, "he found a step", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it made the candle go funny", "he did not say anything", "can you see anything, they said", "there was a snake on his hat", "limb", "it was a little one", "wheels off of something", "beds that were like cows", "two men and they were not real", "wonderful things, he said", "he made a hole in the corner", "he found a step")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-240, -520, -1290], [-60, -560, -400], 84),
    "left": eye([-1010, 40, -760], [-200, -260, 0], 98),
    "face": eye([180, 200, -1250], [0, 120, 0], 92),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Hourglasses", "cytoplasm": ("Spark", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 4), ("Gurnard", "Mass", 4), ("Physalia", "Charge", 4), ("Tursiops", "Space", 2), ("Delphinapterus", "Time", 2))]
HIVES = []
