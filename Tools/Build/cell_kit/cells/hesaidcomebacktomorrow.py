"""It is an eye and two people are holding it open.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidcomebacktomorrow"
SEED = 3433
NAME = "He Said Where Are My Forks I Want to See Him"
DESCRIPTION = "He wanted to marry the giant's daughter, and wherever she walked four white flowers came up. And everybody told him, do not ask him, he does not like it. Because on the day that she got married, he was going to die. So they went, seven of them, and they went past nine gates and nine dogs, and nobody barked. And he was in his chair. And his eyelids were so heavy that they had come down over his eyes, and he could not lift them. And he said, where are those useless boys of mine. Get the forks. And they came with two big forks, and they got them under, and they pushed. And up it went. And there was an eye. And he had a good look. And he said, come back tomorrow. And when they turned round he threw a spear at them, and one of them caught it, and threw it back. And it was the same the next day, and the one after. And then he said, right, I want a comb, and it is behind the ear of a pig. And he wanted forty things like that. And they had to go and get all of them, and he had to have a shave."
SUBJECT = "Culhwch and Olwen, the Mabinogion: the giant Ysbaddaden Bencawr, whose eyelids are raised with forks, sets forty impossible tasks, Olwen of the white track, King Arthur's men, the boar Twrch Trwyth and the comb."
ORIGIN = {
    "maker": "his mum and dad, and they had been careful with the other boys",
    "today": "two of his boys have got the forks under",
    "needs": "a comb, and it is behind the ear of a pig",
}
LID, FACE, FORK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    zf = lambda x, y: -400 + 0.00046 * (x + 160) ** 2 + 0.00036 * (y - 20) ** 2           # there was an eye
    lens = lambda x, y: (x / 500) ** 2 + ((y + 10) / (430 if y > -10 else 400)) ** 2
    for i in range(-13, 11):
        for j in range(-10, 12):
            x, y = i * 80 + 40 * (j % 2), j * 78; z = zf(x, y); p = P(x, y, z)
            if lens(x, y) < 1.0 or math.hypot((x + 160) / 960, (y - 20) / 880) > 1 or np.linalg.norm(p) > 1090: continue
            fill(w, p, W.unit(P(0.00092 * (x + 160), 0.00072 * (y - 20), -1)), X, (75, 22, 77), W.BLUE if (i * 5 + j * 3) % 23 == 0 else FACE, "he was in his chair", 446, 1130)
    for r in range(5):                                                        # his eyelids were so heavy
        for i in range(19): a = math.radians(8 + 164 * i / 18); Rx = 500 + 34 * r; Ry = 440 + 64 * r; x, y = math.cos(a) * Rx, math.sin(a) * Ry - 10; fill(w, P(x, y, min(zf(x, y), -440 + 0.0009 * x * x) - 110 + 26 * abs(r - 1)), W.unit(P(0.3 * math.cos(a), 0.5 * (r - 1) * 0.6, -1)), P(-math.sin(a) * Rx, math.cos(a) * Ry, 0), (66, 26, 92), W.BLUE if r == 0 and i % 2 else FACE if r == 3 and i % 3 == 0 else LID, "his eyelids were so heavy", 446, 1130)
    for i in range(13): a = math.radians(200 + 140 * i / 12); fill(w, P(math.cos(a) * 520, math.sin(a) * 420 - 10, -500), W.unit(P(0.3 * math.cos(a), 0.4 * math.sin(a), -1)), P(-math.sin(a) * 520, math.cos(a) * 420, 0), (64, 30, 100), W.BLUE if i % 3 == 0 else LID, "his eyelids were so heavy", 446, 1130)
    for i in range(9): a = math.radians(28 + 124 * i / 8); b = P(math.cos(a) * 540, math.sin(a) * 520, -580); tube(w, [b, b + P(math.cos(a) * 60, 30, -80), b + P(math.cos(a) * 110, 120, -110)], [22, 19, 9], LID, "his eyelids were so heavy", 6, 40, lambda t, k: W.BLUE if k == 2 else LID)
    for m in range(11): x = -560 + 112 * m; b = P(x, 780 - 0.0002 * x * x, zf(x, 700) - 60); [tube(w, [b, b + P(30 * q + 20, 60 + 20 * q, -50), b + P(80 + 40 * q, 50 + 60 * q, -90)], [32, 30, 10], LID, "come and see him about it" if 0 else "he had to have a shave", 6, 44, lambda t, k, m=m: W.BLUE if (k + m) % 4 == 0 else LID) for q in (0, 1)] if np.linalg.norm(b) < 1050 else None
    tube(w, [P(-560, 300, -330), P(-590, 60, -420), P(-600, -160, -500), P(-560, -290, -440)], [66, 88, 122, 90], FACE, "he had a good look", 12, 50, lambda t, k: W.BLUE if k == 5 else FACE); [ball(P(-600 + 90 * g, -240, -460), 54, FACE, "he had a good look", 28, 13) for g in (-1, 1)]
    for r in range(3): [fill(w, P(-860 + math.cos(a) * (150 - 40 * r), 30 + math.sin(a) * (90 - 20 * r) * (1 if math.sin(a) < 0 else 0.7), -290 - 34 * r), P(-0.5, 0.1, -1), P(-math.sin(a), math.cos(a), 0), (44, 20, 60), W.BLUE if r == 0 and i % 2 else LID, "that they had come down over his eyes", 446, 1130) for i, a in enumerate([math.tau * z / (14 - 3 * r) for z in range(14 - 3 * r)])]
    for m in range(11): t = (m - 5) / 5; fill(w, P(-230 + 330 * t, -640 + 60 * t * t, -480 + 90 * t * t), P(0.2 * t, 0.2, -1), P(1, 0.36 * t, 0), (50, 34, 70), W.BLUE if m % 4 == 2 else LID, "come back tomorrow", 446, 1130)
    for m in range(13): t = (m - 6) / 6; b = P(-180 + 470 * t, -730 + 40 * t * t, -430 + 60 * t * t); tube(w, [b, b + P(20 * math.sin(m), -90, -40), b + P(50 * math.sin(m * 2), -190 + 40 * abs(t), -30)], [36, 32, 9], LID, "he had to have a shave", 6, 44, lambda t, k, m=m: W.BLUE if (k + m) % 5 == 0 else LID)
    for g in (-1, 1):                                                         # get the forks
        tip = P(g * 270, 330, -640); ft = P(g * 470, -600, -800) if 0 else P(g * 430, -520, -760); d = W.unit(tip - ft); nk = tip - d * 230; rod(ft, nk, 44, FORK, "they came with two big forks", 52, 5); sd = W.unit(np.cross(d, Z)); [fill(w, nk + sd * 34 * z, Z, sd, (44, 40, 33), FORK, "they came with two big forks", 446, 1130) for z in range(-3, 4)]; [rod(nk + sd * 98 * q, nk + sd * 98 * q + d * 220, 28, FORK, "they came with two big forks", 44, 5) for q in (-1, 0, 1)]
        for n in range(2): p = P(g * (330 + 190 * n), -900, -590 + 20 * n); man(w, p, UP, W.unit(P(g * 0.4 * (1 - 2 * n), 0, -0.4)), (FORK, FACE)[n], 1.8, ((1.0, 2.1), (1.1, 2.0)), 0.7, hat=(W.BLUE if n else LID), part="they pushed")
    for n in range(5): p = P(-150 + 74 * n, -935, -680 + 10 * n); man(w, p, UP, W.unit(P(0, 0, 1)), (FORK, LID, FACE)[n % 3], 0.95, ((0.7, 0.4), (0.7, 0.3)), 0.0, hat=(W.BLUE if n % 2 else None), part="they went, seven of them")
    pg = P(640, -870, 330); ball(pg, (190, 120, 120), FORK, "it is behind the ear of a pig", 42, 15, lambda q: W.BLUE if q[1] > 0.7 else FORK); ball(pg + P(-190, 20, -20), 84, FORK, "it is behind the ear of a pig", 32, 13); [fill(w, pg + P(-170, 110 + 20 * m, g * 50), X, UP, (44 - 14 * m, 12, 44), LID, "it is behind the ear of a pig", 446, 1130) for g in (-1, 1) for m in range(2)]; [fill(w, pg + P(-150 + 15 * m, 170 + 24 * (m % 2) * 0, 0), Z, UP, (11, 10, 70), W.BLUE, "it is behind the ear of a pig", 446, 1130) for m in range(6)]
    for n in range(10): c = P(-820 + 180 * (n % 5), -930, 260 + 260 * (n // 5)); [fill(w, c + UP * 34 + P(math.cos(q) * 40, 0, math.sin(q) * 40), UP + P(math.cos(q), 0, math.sin(q)) * -0.4, P(math.cos(q), 0, math.sin(q)), (34, 10, 52), W.BLUE, "four white flowers came up", 446, 1130) for q in [math.tau * z / 5 for z in range(5)]] if np.linalg.norm(c) < 1080 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -970, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else FORK if (x + z) % 2 else LID, "nobody barked", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -970, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they pushed", "they came with two big forks", "they went, seven of them", "he had a good look", "come back tomorrow", "his eyelids were so heavy", "it is behind the ear of a pig", "he had to have a shave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "forks": eye([140, -520, -1660], [0, -220, 0], 70),
    "nose": eye([-900, 260, -1340], [-240, 0, 0], 78),
    "lashes": eye([560, 780, -1260], [0, 160, 0], 78),
}
PARTS = {"nucleus": "Onesmallstep", "membrane": "Knotwork", "cytoplasm": ("Fork", "even"), "sky": "Giantrise"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Space", 4), ("LeafInsect", "Mass", 4), ("Ichneumon", "Charge", 4), ("Alucita", "Time", 4), ("StagBeetle", "Time", 4))]
HIVES = []
