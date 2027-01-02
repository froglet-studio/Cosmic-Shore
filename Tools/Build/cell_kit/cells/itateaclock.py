"""It is a crocodile and it is ticking.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itateaclock"
SEED = 3175
NAME = "He Can Hear It Before He Can See It"
DESCRIPTION = "It had his hand. It was the boy who did it, he cut it off in a fight and he threw it to the crocodile. And it liked it. It liked it so much that it has been after the rest of him ever since. It goes round and round the island, and it licks its lips. And he has got a hook now, and he says that it is better than a hand, it is good for doing your hair. And he is not scared of anything, only two things, and one is his own blood because it is a funny colour. And the other one is that. But it swallowed a clock. So it goes tick tick tick, and he can hear it and he runs. And he said to the man, it is a lucky thing, that clock. And then he said, but one day it will run down, and then he will get me. And I thought about that a lot. It is not the crocodile that is the scary bit, it is when it goes quiet. And the boy did the noise, when he got on the ship. He did it with his mouth and he did not even know that he was doing it, and the captain got down on the floor. And we had a clock at my nan's and it was so loud that I could not go to sleep. I put it in a drawer. And then we were packing it all up, and I put it by my bed, and it had stopped. And my dad did something to the back of it. And I went straight off."
SUBJECT = "Peter Pan by J M Barrie, crocodile that swallowed an alarm clock, Captain Hook, ticking, Neverland"
ORIGIN = {
    "maker": "a hand, and it liked it",
    "today": "it has not gone quiet yet",
    "needs": "the rest of him",
}
CROC, HOOK, CLOCK = W.TEAMS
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
    A = P(610, 490, 490)                                                     # it is a crocodile
    for i, q in enumerate(W.fibonacci(560)):
        if q[2] < -0.24 and (q[0] / 0.84) ** 2 + (q[1] / 0.92) ** 2 < 1:
            continue
        fill(w, q * A, q / A, X - q * q[0] + UP * 0.01, (58, 11, 64), W.BLUE if q[1] < -0.70 or i % 15 == 0 else CROC, "it is a crocodile", 446, 1130)
    tube(w, [P(-560, -60, 0), P(-790, -170, -160), P(-900, 40, -330), P(-790, 260, -430), P(-620, 330, -500)], [210, 140, 96, 62, 26], CROC, "it is a crocodile", 13, 50, lambda t, g: W.BLUE if g in (3, 9) else CROC)
    for i in range(25):                                                      # it has got bumps all down its back
        t = i / 24
        x = 640 - 1240 * t
        y = 505 * math.sqrt(max(0, 1 - (x / 690) ** 2))
        for e in (-1, 1):
            for m in range(3):
                fill(w, P(x, y + 30 + 30 * m, 70 * e), Z, UP + X * 0.3 * (x / 640), (44 - 14 * m, 26, 30), W.BLUE if m == 2 else CROC, "it is a crocodile", 446, 1130)
    for x, z in ((-360, -200), (380, -200), (-360, 250), (380, 250)):
        tube(w, [P(x, -360, z), P(x * 1.25, -560, z * 1.3), P(x * 1.12, -780, z * 1.5)], [118, 84, 66], CROC, "it is a crocodile", 10, 48, lambda t, g: W.BLUE if t > 1.7 else CROC)
        for k in range(-1, 2):
            fill(w, P(x * 1.12 + 52 * k, -840, z * 1.5 - 60), UP, Z + X * 0.3 * k, (40, 30, 100), W.BLUE if k == 0 else CROC, "it is a crocodile", 446, 1130)
    n0 = P(560, 120, -180)                                                   # it licks its lips
    for e, up in ((1, 0.62), (-1, -0.10)):
        d = W.unit(P(0.62, up, -0.55)); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for i in range(9):
            hw = 128 - 8.5 * i + (12 if i > 6 else 0)
            for k in range(-2, 3):
                q = n0 + d * (40 + 54 * i) + s * k * hw * 0.42 + u * (e * (18 - 5 * k * k) + 30 * e)
                if np.linalg.norm(q) < 1095:
                    fill(w, q, u * e + s * 0.25 * k, d, (hw * 0.40, 26, 51), CROC if (i + k) % 6 else W.BLUE, "it licks its lips", 446, 1130)
            for v in (-1, 1):
                for m in range(2):
                    q = n0 + d * (66 + 54 * i) + s * v * hw * 0.92 - u * e * (6 + 30 * m)
                    if np.linalg.norm(q) < 1095:
                        fill(w, q, s * v, u, (30 - 12 * m, 22 - 6 * m, 32), W.BLUE, "it licks its lips", 446, 1130)
        if e > 0:
            for v in (-1, 1):
                ball(n0 + d * 60 + s * v * 84 + u * 104, 46, CROC, "it licks its lips", 26, 13)
                ball(n0 + d * 82 + s * v * 96 + u * 116, 25, HOOK, "it licks its lips", 18, 12)
                ball(n0 + d * 480 + s * v * 34 + u * 62, 22, W.BLUE, "it licks its lips", 16, 11)
        else:
            for i in range(7):
                fill(w, n0 + d * (90 + 48 * i) + u * (26 + 6 * math.sin(i)), u, d, (72 - 5 * i, 18, 45), HOOK, "it licks its lips", 446, 1130)
    for i in range(60):                                                      # so it goes tick tick tick
        a = math.tau * i / 60
        v = P(math.sin(a), math.cos(a), 0)
        big = i % 5 == 0
        fill(w, v * (430 if big else 452) - Z * 300, -Z, v, (34 if big else 18, 46, 92 if big else 40), CLOCK, "tick tick tick", 446, 1130)
    for i in range(54):
        a = math.tau * i / 54
        v = P(math.sin(a), math.cos(a), 0)
        fill(w, v * 516 - Z * 292, -Z + v * 0.4, P(v[1], -v[0], 0), (46, 74, math.tau * 516 / 54 * 0.93), CLOCK if i % 9 else W.BLUE, "tick tick tick", 446, 1130)
    for (a, L, wd) in ((-0.94, 250, 40), (0.62, 350, 28)):
        v = P(math.sin(a), math.cos(a), 0)
        for m in range(round(L / 46)):
            fill(w, v * (24 + 46 * m) - Z * 476, -Z, v, (wd * (1.7 if m == round(L / 46) - 2 else 1), 44, 43), CLOCK, "tick tick tick", 446, 1130)
    ball(P(0, 0, -492), 36, HOOK, "tick tick tick", 22, 13)
    for e in (-1, 1):                                                        # two bells on the top
        for q in W.fibonacci(46):
            if q[1] > -0.1:
                fill(w, P(250 * e, 560, -270) + q * P(118, 104, 96), q, UP - q * q[1] + X * 0.01, (38, 34, 42), W.BLUE if q[1] > 0.85 else CLOCK, "tick tick tick", 446, 1130)
    for m in range(4):
        fill(w, P(0, 560 + 40 * m, -290), -Z, UP, (26 + 30 * (m == 3), 26, 37), W.BLUE if m < 3 else CLOCK, "tick tick tick", 446, 1130)
    c = P(830, -330, -470); f = W.unit(P(0.55, 0, -0.75)); s = np.cross(UP, f)                    # he can hear it and he runs
    c = P(590, -810, -430)
    man(w, c, W.unit(P(0.2, 1, -0.1)), f, HOOK, 2.2, ((0.9, 1.3), (1.0, 0.9)), 0.9, part="he can hear it and he runs")
    for m in range(6):
        for i in range(-2, 3):
            fill(w, c - f * (84 + 16 * m) + s * i * (34 + 5 * m) + UP * (300 - 48 * m), -f, UP, (34 + 4 * m, 34, 45), W.BLUE if m == 5 else HOOK, "he can hear it and he runs", 446, 1130)
    hd = c + UP * 2.2 * 186 + f * 20
    for i in range(16):
        a = math.tau * i / 16
        v = f * math.cos(a) + s * math.sin(a)
        for m in range(2):
            fill(w, hd + v * (70 + 34 * m) + UP * (66 + 30 * m * abs(math.sin(a))), UP - v * 0.4 * m, v, (42, 32, 40), W.BLUE if m else HOOK, "he can hear it and he runs", 446, 1130)
    for i in range(5):
        fill(w, hd - f * (20 + 34 * i) + UP * (110 + 30 * i - 7 * i * i), UP, f, (40, 14, 38), CLOCK, "he can hear it and he runs", 446, 1130)
    hk = c + UP * 2.2 * 215 + f * 118 + s * 96                               # and he has got a hook now
    for i in range(11):
        a = -0.4 + 4.0 * i / 10
        fill(w, hk + (UP * math.sin(a) + f * math.cos(a)) * 56 + UP * 54, np.cross(f, UP), UP * math.cos(a) - f * math.sin(a), (17 - i * 0.6, 17 - i * 0.6, 24), W.BLUE, "he has got a hook now", 446, 1130)
    pp = P(-420, 600, -420); u = W.unit(P(0.62, 0.45, -0.5)); f = W.unit(P(0.2, -0.75, -0.6))      # it was the boy who did it
    man(w, pp, u, f, CROC, 1.45, ((0.2, 1.5), (1.0, 0.1)), 0.55, part="it was the boy who did it")
    for m in range(4):
        fill(w, pp + u * 1.45 * (212 + 24 * m) - f * 18 * m, f, u, (56 - 15 * m, 17, 33), CROC if m else W.BLUE, "it was the boy who did it", 446, 1130)
    for i in range(9):
        fill(w, pp + u * 250 + f * 40 + np.cross(u, f) * 60 + u * 30 * i, f, u, (22 - 1.6 * i, 12, 28), W.BLUE, "it was the boy who did it", 446, 1130)
    for k in range(5):                                                       # round and round the island
        for i in range(40):
            a = math.tau * i / 40 + 0.1 * k
            r = 640 + 90 * k
            q = P(math.cos(a) * r, -880 + 20 * math.sin(6 * a + k) + 14 * k * (k > 2), math.sin(a) * r)
            if np.linalg.norm(q) < 1105 and (i + 3 * k) % 7:
                fill(w, q, UP + P(math.cos(a), 0, math.sin(a)) * 0.3 * math.cos(k * 1.6), P(-math.sin(a), 0, math.cos(a)), (56, 36, math.tau * r / 40 * 0.9), W.BLUE if (i + k) % 6 == 0 else CLOCK if k == 2 else HOOK, "round and round the island", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tick tick tick", "he has got a hook now", "he can hear it and he runs", "limb", "it was the boy who did it", "it licks its lips", "it is a crocodile", "round and round the island")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "jaws": eye([520, 160, -1240], [640, 40, -360], 88),
    "man": eye([260, -520, -1260], [560, -600, -420], 82),
    "tail": eye([-1060, 420, -560], [-300, 60, -100], 96),
}
PARTS = {"nucleus": "Clocks", "membrane": "Hourglasses", "cytoplasm": ("Cog", "even"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Time", 4), ("HorseshoeCrab", "Space", 4), ("Scallop", "Mass", 4), ("SeaSpider", "Mass", 3), ("Heterocentrotus", "Charge", 4))]
HIVES = []
