"""It is a very big light and it is on its way down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "boxfiveisempty"
SEED = 3170
NAME = "Somebody Had Said to Leave Him a Seat"
DESCRIPTION = "He lived under it. It has got a lake under it, it really has, they kept on finding water when they were digging and so they put it in a tank. And he had a boat and a bed that was a coffin and an organ. And he had got a face that you should not look at, so he had a mask. And he did letters in red, and he said, I want box five, and I want my money, and I want her to do the singing. And they said, who does he think he is? And they sold his seat. And they had the other lady on, and she was in the middle of the big bit, and she went croak. It was a toad. It came right out of her. And somebody was laughing right by their ears and there was nobody there. And he said, she is singing to bring the chandelier down. And they all looked up. And it weighed as much as two elephants. And I like that he taught her, through the wall. She thought that he was an angel, and he let her. And she took his mask off because she wanted to know, and I would have as well. And at the end she could go, and she gave him a kiss on his head, and nobody ever had. Not even his mum, his mum threw him his first mask. And he let them both go, after that. And there is a man up there who does the bulbs. He goes up with a rope once a year and it takes him four days. He says good morning to it. I asked him who to, and he said, box five."
SUBJECT = "The Phantom of the Opera by Gaston Leroux, falling chandelier, mask, underground lake, box five, Christine"
ORIGIN = {
    "maker": "a rope, and a man who went up it once a year",
    "today": "everybody has looked up",
    "needs": "one seat, and nobody to be laughing in it",
}
GLASS, HIM, SEATS = W.TEAMS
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
    ax = W.unit(P(0.24, 0.95, -0.18)); a0, b0 = W.tangent_pair(ax)           # it is a very big light
    def hoop(r, h, n, size, dm, part, skip=None):
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            v = a0 * math.cos(g) + b0 * math.sin(g)
            fill(w, ax * h + v * r, v, ax, (math.tau * r / n * 0.92, size[0], size[1]), dm(i) if callable(dm) else dm, part, 446, 1130)
    big = "it is a very big light"
    for (r, h, n) in ((840, -150, 20), (620, 90, 16), (400, 330, 10)):
        hoop(r, h, round(r / 9), (26, 34), lambda i: W.BLUE if i % 4 == 0 else GLASS, big)
        hoop(r, h - 40, round(r / 12), (18, 26), GLASS, big)
        for i in range(n):
            g = math.tau * i / n
            v = a0 * math.cos(g) + b0 * math.sin(g)
            q = ax * h + v * r
            for m in range(3):                                               # there is a man who does the bulbs
                fill(w, q + v * (20 + 34 * m) - ax * (26 - 12 * m * m * 0.9), ax, v, (28, 16, 32), GLASS, big, 446, 1130)
            c = q + v * 104
            for k in range(6):
                a = math.tau * k / 6
                o = a0 * math.cos(a) + b0 * math.sin(a)
                fill(w, c + o * 34 + ax * 22, o + ax * 0.6, ax, (32, 13, 24), W.BLUE if k % 2 else GLASS, "he says good morning to it", 446, 1130)
            for m in range(2):
                fill(w, c + ax * (52 + 42 * m), v, ax, (24, 24, 39), W.BLUE, "he says good morning to it", 446, 1130)
            for m in range(3):
                fill(w, c + ax * (136 + 28 * m), v, ax, (30 - 9 * m, 26 - 6 * m, 27), SEATS, "he says good morning to it", 446, 1130)
            if n > 10 or i % 2:                                              # it had got drops on it
                for m in range(4):
                    fill(w, q - ax * (80 + 34 * m), v, ax + v * 0.0, (15 + 5 * m, 13, 28), W.BLUE if m % 2 else GLASS, "it had got drops on it", 446, 1130)
            g2 = math.tau * (i + 0.5) / n                                    # and strings between
            for t in range(5):
                gg = g + math.tau / n * (t + 0.5) / 5
                vv = a0 * math.cos(gg) + b0 * math.sin(gg)
                fill(w, ax * (h - 62 - 66 * math.sin(math.pi * (t + 0.5) / 5)) + vv * r, vv, ax * math.cos(math.pi * (t + 0.5) / 5) * -1 + np.cross(ax, vv), (15, 13, 30), W.BLUE, "it had got drops on it", 446, 1130)
    for i in range(12):
        g = math.tau * i / 12
        v = a0 * math.cos(g) + b0 * math.sin(g)
        for (r1, h1, r2, h2) in ((390, 320, 610, 80), (610, 80, 830, -160)):
            for m in range(6):
                t = (m + 0.5) / 6
                q = ax * (h1 + (h2 - h1) * t ** 1.7) + v * (r1 + (r2 - r1) * t ** 0.8)
                fill(w, q, np.cross(ax, v), v + ax * -0.9, (24, 24, 44), GLASS if m % 3 else W.BLUE, big, 446, 1130)
    for m in range(8):
        r = (330, 250, 170, 110, 80, 64, 90, 60)[m]
        hoop(r, 400 + 50 * m, max(8, round(r / 9)), (22, 46), lambda i, m=m: W.BLUE if (i + m) % 4 == 0 else GLASS, big)
    for k in range(5):                                                       # and the rope went
        q = ax * 830 + X * 26 * k + UP * 34 * k + P(0, 0, 8 * k)
        for i in range(7):
            a = math.tau * i / 7
            o = (X * math.cos(a) + (Z if k % 2 else UP) * math.sin(a)) * 28
            fill(w, q + o, o, np.cross(o, Z if not k % 2 else UP), (17, 17, 24), HIM if k > 2 else W.BLUE, "the rope went", 446, 1130)
    for m in range(5):                                                       # and they all looked up
        r = 470 + 116 * m
        n = round(math.pi * 1.5 * r / 104)
        for i in range(n):
            a = -math.pi * 0.5 + (i - (n - 1) / 2) * 104 / r
            o = P(math.cos(a), 0, math.sin(a))
            c = o * r + UP * (-880 + 36 * m)
            if not (460 < np.linalg.norm(c) < 1060) or abs(i - (n - 1) / 2) < 0.6 and m > 2:
                continue
            fill(w, c + UP * 30, UP, o, (84, 24, 74), SEATS, "they had all paid", 446, 1130)
            for j in range(2):
                fill(w, c + o * 44 + UP * (60 + 48 * j), -o, UP, (84 - 16 * j, 20, 45), W.BLUE if (i + m) % 5 == 0 and j else SEATS, "they had all paid", 446, 1130)
            if (i * 7 + m * 3) % 5 < 2 and np.linalg.norm(c) < 960:
                ball(c + UP * 122 - o * 6, 25, W.BLUE, "they all looked up", 19, 12)
                fill(w, c + UP * 74 - o * 6, -o, UP, (58, 40, 58), HIM if (i + m) % 3 == 0 else W.BLUE, "they all looked up", 446, 1130)
    c = P(-790, -360, -330); f = W.unit(P(0.80, 0, -0.60)); s = np.cross(UP, f)                   # he had got a face that you should not look at
    for m in range(8):
        r = 74 + 21 * m
        for i in range(17):
            a = math.tau * i / 17
            v = f * math.cos(a) + s * math.sin(a)
            if v @ f > 0.80 and m > 1:
                continue
            q = c + UP * (320 - 56 * m) + v * r * (1 + 0.10 * math.sin(4 * a + m))
            fill(w, q, v, UP, (math.tau * r / 17 * 0.92, 18, 53), W.BLUE if m == 0 else HIM, "he lived under it", 446, 1130)
    hd = c + UP * 432
    for q in W.fibonacci(100):
        v = f * q[2] + s * q[0] + UP * q[1]
        mask = q[2] > 0.10 and q[0] > -0.05 and q[1] > -0.45
        eye0 = q[2] > 0.5 and (abs(q[0]) - 0.36) ** 2 + (q[1] - 0.15) ** 2 < 0.03
        if not eye0:
            fill(w, hd + v * P(96, 114, 96), v, UP - v * v[1] + X * 0.01, (36, 18 if mask else 13, 37), W.BLUE if mask else HIM, "he had got a mask", 446, 1130)
    for i in range(14):
        a = math.tau * i / 14
        v = f * math.cos(a) + s * math.sin(a)
        fill(w, hd + v * 128 + UP * 84, UP, v, (56, 15, 56), HIM, "he had got a mask", 446, 1130)
        for m in range(3):
            fill(w, hd + v * 90 + UP * (110 + 44 * m), v, UP, (39, 16, 41), W.BLUE if m == 0 else HIM, "he had got a mask", 446, 1130)
    tube(w, [c + UP * 230 + s * 120, c + UP * 280 + s * 210 + f * 130, c + UP * 420 + s * 170 + f * 270], [44, 36, 26], HIM, "he lived under it", 8, 42, lambda t, g: W.BLUE if t > 1.7 else HIM)
    c = P(720, -560, -330); f = W.unit(P(-0.7, 0, -0.7))                     # and she was in the middle of the big bit
    man(w, c, UP, f, SEATS, 1.7, ((0.8, 0.9), (0.8, 0.9)), 0.0, part="she went croak")
    for m in range(5):
        r = 56 + 22 * m
        for i in range(12):
            a = math.tau * i / 12
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, c + UP * (170 - 40 * m) + v * r, v + UP * 0.4, UP, (math.tau * r / 12 * 0.9, 13, 38), W.BLUE if (i + m) % 3 == 0 else SEATS, "she went croak", 446, 1130)
    for i in range(-3, 4):
        for k in range(-3, 4):
            for j in range(2):
                if j == 0 or abs(i) == 3 or abs(k) == 3:
                    fill(w, c + P(54 * i, -20 - 54 * j, 54 * k), UP if j == 0 else P(i, 0, k), X if j == 0 else UP, (50, 22, 50), W.BLUE if (i + k) % 2 else HIM, "she went croak", 446, 1130)
    td = c + f * 190 + UP * 24
    ball(td, (52, 40, 58), HIM, "it was a toad", 26, 13)
    for e in (-1, 1):
        ball(td + np.cross(UP, f) * e * 30 + UP * 40 + f * 20, 17, W.BLUE, "it was a toad", 14, 11)
        fill(w, td + np.cross(UP, f) * e * 56 - UP * 24, UP, f, (30, 16, 62), HIM, "it was a toad", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a mask", "it was a toad", "she went croak", "limb", "he says good morning to it", "it had got drops on it", "the rope went", "he lived under it", "they all looked up", "it is a very big light", "they had all paid")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-420, 160, -1180], [-720, -60, -300], 82),
    "seats": eye([260, -380, -1260], [60, -560, -420], 92),
    "over": eye([340, 1000, -540], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "Chandeliers", "cytoplasm": ("Rose", "even"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Charge", 4), ("Hammerhead", "Space", 2), ("Pagurus", "Mass", 4), ("AngelShark", "Time", 4), ("SlipperLobster", "Space", 4))]
HIVES = []
