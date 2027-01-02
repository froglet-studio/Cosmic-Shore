"""It is a big hall and they have all got a hand on their heart.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thestairswentdownandtheydidnotstop"
SEED = 3502
NAME = "They All Had One Hand on Their Heart and It Was Hot"
DESCRIPTION = "He had five palaces, one for each of the things that you can do, and he had done all of them. And he had a tower with eleven thousand stairs. And somebody came with some swords, and they had writing on, and it was different every day. And they said that he could have everything. They said that there was a place under the ground, and it had got all of the treasure in it. And he only had to do some very bad things first. And he did them. And there was a rock, and it opened, and there were stairs, and they were marble, and there were candles all down them. And they went down, and they went faster and faster, and it was more like falling. And it was the biggest room that there was. And it was so big that you could not see the other side. And it was full of people. And they were all walking about, and nobody was talking to anybody, and they had all got their right hand on their heart. And he asked one of them why. And he did not say. He just opened his coat. And you could see right in, like through a window. And it was on fire. And he thought, well, that is them. And he had three days to have a look round. And he put his hand on his chest, just to see. And it was a bit warm."
SUBJECT = "Vathek, William Beckford, 1786: the caliph descends the stairs to the subterranean Halls of Eblis, where the damned wander, right hand on their hearts, which burn in transparent breasts like crystal, Soliman, Nouronihar."
ORIGIN = {
    "maker": "a man who said that he could have everything",
    "today": "they are only just coming in and the others have not looked round",
    "needs": "a different present",
}
FIRE, HALL, PEOPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    for n in range(16):                                                       # and it was the biggest room that there was
        a = math.radians(-18 + 216 * n / 15); x, z = math.cos(a) * 860, math.sin(a) * 800 - 40
        for h in range(11):
            y = -700 + 112 * h; p = P(x, y, z)
            if np.linalg.norm(p) > 1090: continue
            [fill(w, p + P(math.cos(q) * 56, 0, math.sin(q) * 56), P(math.cos(q), 0, math.sin(q)), UP, (52, 6, 106), W.BLUE if h in (0, 8) or (i + h * 2) % 11 == 0 else PEOPLE if h in (2, 4, 6, 7) else HALL, "you could not see the other side", 446, 1130) for i, q in enumerate([math.tau * z / 6 + 0.3 for z in range(6)])]
        [fill(w, P(x * (1 - 0.13 * m), 520 + 96 * m - 8 * m * m, z * (1 - 0.13 * m)), P(-math.cos(a) * (1 - 0.16 * m), -0.3 - 0.2 * m, -math.sin(a) * (1 - 0.16 * m)), P(-math.cos(a) * 0.7, 0.8 - 0.14 * m, -math.sin(a) * 0.7), (74 - 6 * m, 15, 108), W.BLUE if m == 0 else PEOPLE if m % 2 else HALL, "you could not see the other side", 446, 1130) for m in range(6) if np.linalg.norm(P(x * (1 - 0.13 * m), 520 + 96 * m, z * (1 - 0.13 * m))) < 1090]
    for h in range(15):                                                       # and there were stairs, and there were candles all down them
        y = 560 - 88 * h; x = -40 + 340 * math.sin(h * 0.0) ; a = math.radians(108 + 13 * h); R = 560 + 6 * h; c = P(math.cos(a) * R, y, -math.sin(a) * R * 0.0 + 0) if False else P(math.cos(a) * R, 640 - 92 * h, math.sin(a) * R * 0.0 + 330 - 44 * h)
        if not 480 < np.linalg.norm(c) < 1080: continue
        [fill(w, c + P(math.cos(a), 0, math.sin(a) * 0.4) * 78 * v, UP, P(math.cos(a), 0, 0.4 * math.sin(a)), (92, 26, 74), W.BLUE if v == 0 else PEOPLE, "they went down and they went faster and faster", 446, 1130) for v in (-1, 0, 1)]
    def soul(c, f, k, d, part):                                               # and they had all got their right hand on their heart, and it was on fire
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f))
        [fill(w, c + UP * (22 + 40 * m) * k + (s_ * math.cos(q) + f * math.sin(q)) * (58 - 9 * m) * k, s_ * math.cos(q) + f * math.sin(q) + UP * 0.2, UP, (38 * k, 13, 38 * k), W.BLUE if (i + m * 2) % 7 == 0 else d, part, 446, 1130) for m in range(4) for i, q in enumerate([math.tau * z / 9 for z in range(9)]) if not (m == 3 and math.sin(q) > 0.8)]
        ball(c + UP * 212 * k, 34 * k, d, part, 17 * k, 12, lambda q: W.BLUE if q @ f > 0.6 else d); ht = c + UP * 148 * k + f * 46 * k; ball(ht, 25 * k, FIRE, "it was on fire", 15 * k, 12); [fill(w, ht + UP * (30 + 17 * m) * k + s_ * 5 * k * math.sin(m * 2.5), f, UP, ((26 - 7 * m) * k, 12, 24 * k), W.BLUE if m == 2 else FIRE, "it was on fire", 446, 1130) for m in range(3)]
        tube(w, [c + UP * 168 * k + s_ * 34 * k, c + UP * 118 * k + s_ * 62 * k + f * 40 * k, c + UP * 134 * k + s_ * 16 * k + f * 80 * k], [13 * k, 11 * k, 11 * k], d, part, 6, 26 * k)
    for n in range(17):
        a = math.radians(-20 + 220 * ((n * 0.618) % 1)); r = 560 + 210 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, -690, math.sin(a) * r * 0.9 - 60); soul(p, P(math.sin(n * 2.4), 0, -0.8 + 0.5 * math.cos(n * 1.7)), 1.15 + 0.3 * (n % 2), PEOPLE if n % 3 else HALL, "nobody was talking to anybody") if 700 < np.linalg.norm(p) < 1000 else None
    for x, z, k, f in ((-430, -560, 2.3, (0.5, 0, -0.8)), (400, -590, 2.5, (-0.4, 0, -0.9)), (-690, -230, 2.4, (0.8, 0, -0.6)), (690, -260, 2.2, (-0.2, 0, -1))): soul(P(x, -690, z), P(*f), k, PEOPLE, "he just opened his coat")
    kg = P(0, 520, -60); [fill(w, P(84 * x, 508, -60 + 84 * z), UP, X, (80, 24, 80), W.BLUE if (x + z) % 3 == 0 else HALL, "they had come to have everything", 446, 1130) for x in range(-3, 4) for z in range(-2, 3)]; man(w, P(-90, 530, -90), UP, W.unit(P(0.3, -0.2, -1)), PEOPLE, 1.9, ((0.9, 1.3), (1.0, 1.3)), 0.2, part="they had come to have everything"); man(w, P(110, 530, -80), UP, W.unit(P(-0.3, -0.2, -1)), FIRE, 1.7, ((0.9, 1.0), (1.0, 2.0)), 0.2, part="they had come to have everything"); ball(P(-90, 530 + 372, -90), (70, 48, 70), W.BLUE, "they had come to have everything", 32, 12, lambda q: FIRE if abs(q[0]) < 0.25 else W.BLUE)
    for x in range(-10, 11): [fill(w, P(x * 88, -740, z * 88), UP, X, (82, 11, 82), W.BLUE if (x * z) % 7 == 3 else FIRE if abs((abs(x) + abs(z)) % 4 - 2) < 1 else HALL, "it was marble", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 88, -740, z * 88)) < 1080]
    for n in range(12): a = math.radians(-14 + 208 * n / 11); c = P(math.cos(a) * 690, 170 + 60 * (n % 2), math.sin(a) * 640 - 60); (tube(w, [c - UP * 100, c - UP * 20, c], [16, 30, 74], FIRE, "there were candles all down them", 8, 34, lambda t, k: W.BLUE if t > 0.8 else FIRE), [fill(w, c + UP * (34 + 34 * m), P(-math.cos(a), 0, -math.sin(a)), UP, (46 - 13 * m, 16, 40), W.BLUE if m == 2 else FIRE, "there were candles all down them", 446, 1130) for m in range(3)]) if np.linalg.norm(c) < 1000 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they had come to have everything", "it was on fire", "he just opened his coat", "nobody was talking to anybody", "there were candles all down them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hall": eye([0, 160, -1950], [0, 20, 0], 74),
    "hearts": eye([-300, -300, -1500], [0, -360, 0], 74),
    "arrivals": eye([420, 900, -1250], [0, 400, 0], 72),
}
PARTS = {"nucleus": "Hands", "membrane": "Flames", "cytoplasm": ("Spark", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Moloch", "Charge", 2), ("Chameleon", "Mass", 3), ("Camel", "Time", 2), ("Vulture", "Time", 2), ("DesertLocust", "Space", 4))]
HIVES = []
