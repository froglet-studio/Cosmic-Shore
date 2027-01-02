"""It is a soldier and he has got a nut in his mouth.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlytheuglyone"
SEED = 3164
NAME = "He Had to Do It with Her Shoe"
DESCRIPTION = "It was a present and it was for everybody, and nobody liked it but her. He had a big head and thin legs and a wooden coat, and you put a nut in and you pulled his back. And her brother gave him the biggest one, the hardest one, and it went crack and it was not the nut. Three of his teeth came out. And she tied her ribbon round him, and she put him to bed in the cupboard with the glass door. And it got to midnight. And the clock did not ring, it only whirred. And there were little eyes all along the bottom of the wall. And the floor came up, and it was a mouse, and he had got seven heads, and all of them had a crown on. All seven. And the gingerbread men went first and they got eaten. And the cupboard opened by itself and he got out, and he was only as big as he was, and he had got a sword and it was a toy one. And he was losing. And she took off her shoe, and she threw it, right in the middle. And that was that. And they do it at the theatre by the station, and I was a mouse. I was third from the back. And you can not see out of the head, so you hold on to the tail in front. And my dad said, which one was you, and I said that I was the good one. And he said that he thought so."
SUBJECT = "The Nutcracker and the Mouse King, E T A Hoffmann, seven crowned heads, slipper thrown at midnight, toy cupboard"
ORIGIN = {
    "maker": "a godfather who mended clocks",
    "today": "the biggest one, the hardest one, and it has gone crack",
    "needs": "his three teeth back",
}
COAT, MICE, TOYS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def panel(c, n, al, sx, sy, dx, dy, t, part, col):                       # he had got a big head
        b = W.unit(np.cross(n, al))
        for i in range(-sx, sx + 1):
            for k in range(-sy, sy + 1):
                dm = col(i, k)
                if dm is not None:
                    fill(w, c + b * dx * i + al * dy * k, n, al, (dx * 0.93, t, dy * 0.93), dm, part, 446, 1130)
    face = "he had got a big head"
    for e in (-1, 1):
        panel(P(e * 492, 60, 30), X * e, UP, 5, 5, 70, 66, 22, face, lambda i, k: W.BLUE if k == 5 or (i * i + k * k) % 13 == 0 else TOYS)
    panel(P(0, 60, 490), Z, UP, 6, 5, 72, 66, 22, face, lambda i, k: W.BLUE if (i + k) % 5 == 0 else COAT)
    panel(P(0, 325, -452), -Z, UP, 6, 2, 72, 62, 26, face, lambda i, k: TOYS)
    for e in (-1, 1):
        for i in range(12):                                                  # eyes, and big black eyebrows
            g = math.tau * i / 12
            fill(w, P(e * 210 + 62 * math.cos(g), 330 + 58 * math.sin(g), -492), -Z, P(-math.sin(g), math.cos(g), 0), (34, 24, 32), W.BLUE, "nobody liked him but her", 446, 1130)
        ball(P(e * 210, 330, -500), 30, MICE, "nobody liked him but her", 20, 14)
        for i in range(5):
            fill(w, P(e * (120 + 48 * i), 432 + 22 * math.sin(i * 0.8), -496), -Z, P(e, 0.35 - 0.2 * i, 0), (36, 30, 47), COAT, "nobody liked him but her", 446, 1130)
        for i in range(8):                                                   # and a moustache
            fill(w, P(e * (40 + 50 * i), 236 - 16 * math.sin(i * 0.6) + 1.8 * i * i, -505 + 3 * i), -Z, P(e, -0.2 + 0.09 * i, 0), (56 - 5 * i, 34, 48), W.BLUE if i % 3 == 2 else COAT, "nobody liked him but her", 446, 1130)
    for m in range(4):
        fill(w, P(0, 360 - 40 * m, -510 - 12 * m), -Z, UP, (44 + 10 * m, 40, 38), TOYS if m < 3 else MICE, "nobody liked him but her", 446, 1130)
    for i in range(-5, 6):                                                   # three of his teeth came out
        if i not in (1, 2, 4):
            fill(w, P(74 * i, 150, -470 + 1.2 * i * i), -Z, UP, (68, 40, 66), W.BLUE, "three of his teeth came out", 446, 1130)
        if i != -2:
            fill(w, P(74 * i, -196, -500 + 1.2 * i * i), -Z, UP, (68, 40, 60), W.BLUE, "three of his teeth came out", 446, 1130)
    for k, (x, y, z) in enumerate(((240, 20, -640), (330, -120, -690), (420, -10, -590))):
        fill(w, P(x, y, z), P(0.4, 0.3 * k - 0.3, -1), P(0.5, 1, 0.2 * k), (66, 38, 66), W.BLUE, "three of his teeth came out", 446, 1130)
    for j in range(4):                                                       # and his chin goes down
        panel(P(0, -262 - 58 * j, -490 + 10 * j), -Z, UP, 5 - (j > 2), 0, 74, 58, 30, "his chin goes down", lambda i, k: TOYS if j < 1 else (W.BLUE if (i + j) % 3 == 0 else COAT))
    for i in range(-3, 4):
        for m in range(3 - abs(i) // 2):
            fill(w, P(58 * i, -494 - 48 * m, -500 + 6 * m), P(0, -0.15, -1), P(0.12 * i, 1, 0), (50, 28, 46), W.BLUE if (i + m) % 2 else COAT, "his chin goes down", 446, 1130)
    for m in range(4):                                                       # a hat
        r = 440 - 8 * m
        for i in range(34):
            a = math.tau * i / 34
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, v * r + UP * (500 + 60 * m), v, UP, (math.tau * r / 34 * 0.93, 24, 56), W.BLUE if m == 0 or (m == 3 and i % 2) else (MICE if (i // 2) % 5 == 0 else COAT), "he had got a wooden coat", 446, 1130)
    for m in range(4):
        fill(w, P(0, 560 + 48 * m, -470), -Z, UP, (74 - 14 * m, 26, 45), W.BLUE if m % 2 else TOYS, "he had got a wooden coat", 446, 1130)
    for j in range(5):                                                       # he had got a wooden coat
        r = 390 + 12 * j
        for i in range(30):
            a = math.tau * i / 30
            v = P(math.cos(a), 0, 0.72 * math.sin(a))
            fr = abs(math.cos(a)) < 0.45 and math.sin(a) < 0
            fill(w, v * r + UP * (-600 - 62 * j), W.unit(v), UP, (math.tau * r / 30 * 0.88, 24, 58), W.BLUE if fr and i % 2 else (TOYS if fr else COAT), "he had got a wooden coat", 446, 1130)
    for e in (-1, 1):
        for i in range(16):
            a = math.tau * i / 16
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, P(e * 560, -540, 0) + v * 110, v + UP * 0.6, UP - v * 0.6, (40, 20, 74), W.BLUE if i % 2 else TOYS, "he had got a wooden coat", 446, 1130)
        tube(w, [P(e * 570, -590, 0), P(e * 640, -720, -40), P(e * 610, -840, -120)], [82, 76, 66], COAT, "he had got a wooden coat", 11, 48, lambda t, g: W.BLUE if t > 1.6 else COAT)
    k0 = P(690, -760, -480)                                                  # and he had got seven heads
    f = W.unit(P(-0.62, 0.0, -0.78)); s = np.cross(UP, f)
    ball(k0 + UP * 70, (112, 150, 112), MICE, "he had got seven heads", 38, 14, lambda q: W.BLUE if q @ f > 0.75 else MICE)
    tube(w, [k0 - f * 100, k0 - f * 170 + s * 120 - UP * 20, k0 - f * 80 + s * 260 + UP * 40], [24, 18, 13], MICE, "he had got seven heads", 6, 38, lambda t, g: MICE)
    for n in range(7):
        a = -1.25 + 2.5 * n / 6
        c = k0 + UP * (268 + 70 * math.cos(a)) + s * 215 * math.sin(a) + f * (40 - 26 * (n % 2))
        T.limb(w, [k0 + UP * 170 + s * 50 * math.sin(a), (c + k0 + UP * 170) / 2, c], 18, MICE, 34)
        ball(c, 46, MICE, "he had got seven heads", 26, 12)
        for m in range(2):
            fill(w, c + f * (50 + 24 * m) - UP * 10, f, UP, (26 - 9 * m, 26 - 9 * m, 23), W.BLUE if m else MICE, "he had got seven heads", 446, 1130)
        for e in (-1, 1):
            fill(w, c + s * e * 40 + UP * 34, f, UP, (28, 13, 28), MICE, "he had got seven heads", 446, 1130)
        for i in range(5):
            g = math.tau * i / 5
            fill(w, c + UP * 64 + (f * math.cos(g) + s * math.sin(g)) * 24, f * math.cos(g) + s * math.sin(g), UP, (17, 11, 32), TOYS, "all of them had a crown on", 446, 1130)
    for e in (-1, 1):
        T.limb(w, [k0 + UP * 130 + s * e * 90, k0 + UP * 110 + s * e * 170 + f * 60, k0 + UP * 190 + s * e * 180 + f * 130], 18, MICE, 32)
    for m in range(5):
        fill(w, k0 + UP * (200 + 46 * m) - s * 185 + f * 140, f, UP, (24 - 3 * m, 13, 43), W.BLUE, "he had got seven heads", 446, 1130)
    sh = P(-640, -250, -590); d = W.unit(P(0.80, -0.10, 0.45)); b = W.unit(np.cross(UP, d)); u = np.cross(d, b)              # she took off her shoe
    for i in range(-4, 5):
        hw = (40, 44, 44, 38, 40, 50, 54, 46, 26)[i + 4]
        fill(w, sh + d * 44 * i + u * (30 if i < -2 else 8 - 2 * i), u, d, (hw * 1.9, 14, 41), TOYS, "she took off her shoe", 446, 1130)
        for e in (-1, 1):
            fill(w, sh + d * 44 * i + b * e * hw + u * 40, b * e, d, (56 if i < -1 else 38, 14, 41), W.BLUE if i == -4 else TOYS, "she took off her shoe", 446, 1130)
        if i > 0:
            fill(w, sh + d * 44 * i + u * 66, u + d * 0.3, d, (hw * 1.7, 14, 41), TOYS if i != 2 else W.BLUE, "she took off her shoe", 446, 1130)
    for m in range(3):
        fill(w, sh - d * 176 - u * (20 + 34 * m), d, u, (34 - 6 * m, 34 - 6 * m, 31), W.BLUE, "she took off her shoe", 446, 1130)
    man(w, P(-650, -868, -420), UP, W.unit(P(0.75, 0, -0.4)), TOYS, 1.55, ((1.1, 1.3), (0.3, -0.2)), 0.4, part="nobody else could see")
    for n in range(8):                                                       # there were little eyes along the wall
        a = -2.95 + 0.36 * n
        c = P(math.cos(a) * 560, -838, math.sin(a) * 640 - 60)
        if 1.2 < abs(a + 0.2) < 3.2:
            beast(w, c, UP, W.unit(P(-math.cos(a), 0, -0.3)), MICE if n % 3 else W.BLUE, 0.62, legs=24, neck=(30, 14), ears=40, nose=34, tail=((-50, 10), (-110, 0)), horns=None, trim=W.BLUE, part="little eyes", head_turn=0.0)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -884, 64 * k)
            if np.linalg.norm(q) < 1100:
                fill(w, q, UP, X, (59, 14, 59), W.BLUE if (i + k) % 2 else (MICE if (i + 2 * k) % 3 else TOYS), "the floor came up", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nobody liked him but her", "three of his teeth came out", "all of them had a crown on", "he had got seven heads", "limb", "she took off her shoe", "nobody else could see", "little eyes", "his chin goes down", "he had got a big head", "he had got a wooden coat", "the floor came up")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([320, -300, -1240], [600, -560, -440], 84),
    "shoe": eye([-900, -60, -1000], [-380, -240, -420], 90),
    "side": eye([1060, 220, -520], [0, 0, 0], 100),
}
PARTS = {"nucleus": "Acorns", "membrane": "Clockwork", "cytoplasm": ("Halfabeatbehind", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Space", 4), ("Buceros", "Time", 4), ("Casuarius", "Mass", 2), ("Acherontia", "Charge", 4), ("Quetzal", "Space", 4))]
HIVES = []
