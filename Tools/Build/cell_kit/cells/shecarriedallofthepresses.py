"""It is a bush and there is a lady who is not a man.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shecarriedallofthepresses"
SEED = 3499
NAME = "He Had No Idea and They Named It After the Captain"
DESCRIPTION = "There was a man who was mad about plants, and they were sending a ship all the way round the world, and he could go. And he had a housekeeper, and she knew more than he did. And they did not have ladies on ships. So she tied herself up flat with some bandages, and she put some trousers on, and she got a job as his boy. And he had a bad leg. So it was her who went up all of the hills. And she had the gun, and she had the sandwiches, and she had the big wooden presses for the flowers, and she had them on her back. And the sailors said that she was as strong as an ox. And they did wonder. And at one place there was a bush, and it was all over a wall, and it was pink. And it was the leaves that were pink, and there was a tiny white flower right in the middle. And she found that. And they called it after the captain. And she got six thousand of them, and they are all still in a drawer. And they got to an island, and somebody took one look at her, and he said, that is a lady. And everybody said, no. And she went a bit red. And she did get home, and it took her nine years. And she was the first one. And there is one named after her now, and it is a sort of potato."
SUBJECT = "Jeanne Baret, first woman to sail around the world, 1766 to 1775, disguised as valet to the botanist Philibert Commerson on Bougainville's Etoile: bougainvillea, plant presses, Tahiti, Solanum baretiae."
ORIGIN = {
    "maker": "a housekeeper, and she knew more than he did",
    "today": "she has just found the one that is on all of the walls now",
    "needs": "somebody to have asked her",
}
FLOWERS, JEANNE, LEAVES = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for n in range(7):                                                        # there was a bush, and it was all over a wall, and it was pink
        a0 = math.radians(-60 + 50 * n); P_ = []; g = 1 if n % 2 else -1
        for j in range(9): a = a0 + g * 0.19 * j; r = 500 + 40 * math.sin(j * 1.1 + n) + 24 * j; P_.append(P(math.cos(a) * r, math.sin(a) * r * 0.98, 240 - 74 * j + 40 * math.sin(n)))
        P_ = [q for q in P_ if 480 < np.linalg.norm(q) < 1060]; tube(w, P_, [34 - 3 * j for j in range(len(P_))], LEAVES, "it was all over a wall", 7, 54, lambda t, k: W.BLUE if (k + int(t * 20)) % 9 == 0 else LEAVES)
        for j in range(1, len(P_)):
            for v in (-1, 0, 1):
                q0 = P_[j]; o = W.unit(P(q0[0], q0[1], 0)); d = W.unit(o * 0.8 + P(-o[1], o[0], 0) * v * 0.9 + P(0, 0, -1.5)); c = q0 + d * (96 + 40 * (v == 0)) + o * 60 * (v == 0)
                if not 510 < np.linalg.norm(c) < 1050: continue
                a_, b_ = W.tangent_pair(d)                                    # three pink leaves, and a tiny white flower right in the middle
                for m in range(3): e = a_ * math.cos(math.tau * m / 3 + n) + b_ * math.sin(math.tau * m / 3 + n); fill(w, c + e * 52 + d * 8, d - e * 0.5, e, (78, 12, 96), JEANNE if (n + j) % 5 == 0 else FLOWERS, "it was the leaves that were pink", 446, 1130)
                fill(w, c + d * 44, d, a_, (24, 24, 24), W.BLUE, "there was a tiny white flower right in the middle", 446, 1130)
    J = lambda x, y, z=0: P(x, 40 + y, -380 + z)                              # and she had the big wooden presses, and she had them on her back
    jn = P(-560, -640, -430); f = W.unit(P(0.75, 0.25, -0.35)); man(w, jn, UP + P(0.12, 0, 0), f, JEANNE, 3.4, ((1.1, 2.2), (0.9, 1.1)), 0.4, part="she tied herself up flat with some bandages"); hh = jn + W.unit(UP + P(0.12, 0, 0)) * 620; [fill(w, hh + P(math.cos(q) * 118, 18 * math.cos(3 * q), math.sin(q) * 118), UP + P(0.3 * math.cos(q), 0, 0), P(math.cos(q), 0, math.sin(q)), (62, 16, 84), W.BLUE if i % 4 == 0 else LEAVES, "she put some trousers on", 446, 1130) for i, q in enumerate([math.tau * z / 12 for z in range(12)])]; ball(hh + UP * 48, (74, 60, 74), LEAVES, "she put some trousers on", 34, 12, lambda q: W.BLUE if q[1] < -0.2 else LEAVES, lambda q: q[1] > -0.5)
    pk = jn + P(-150, 370, 60); [fill(w, pk + P(-34 * m, 0, 8 * m) + UP * 74 * v + Z * 80 * u, -X, UP, (74, 22, 68), W.BLUE if m % 3 == 1 else FLOWERS if m % 3 else JEANNE, "she had the big wooden presses", 446, 1130) for m in range(5) for v in (-1, 0, 1) for u in (-1, 0, 1)]; [rod(pk + P(20, 120, 80 * u), pk + P(-170, 120, 80 * u + 30), 18, W.BLUE, "she had the big wooden presses", 40) for u in (-1, 1)]
    hd(P(610, -480, -470), 92, P(-0.7, 0.3, -0.7), FLOWERS, LEAVES, "he had a bad leg"); cm = P(640, -720, -440); tube(w, [cm + UP * 150, cm + UP * 60, cm], [70, 92, 84], LEAVES, "he had a bad leg", 13, 42, lambda t, k: W.BLUE if k in (3, 4) else LEAVES); tube(w, [cm + P(-20, 0, -40), cm + P(-190, 10, -110), cm + P(-330, 20, -130)], [44, 38, 46], W.BLUE, "he had a bad leg", 10, 38, lambda t, k: W.BLUE if int(t * 10) % 2 else FLOWERS); [fill(w, cm + P(-300 + 60 * x, -56, -130 + 60 * z), UP, X, (56, 40, 56), LEAVES if (x + z) % 2 else W.BLUE, "he had a bad leg", 446, 1130) for x in range(3) for z in (-1, 0, 1)]
    for x in range(-11, 12): [fill(w, P(x * 86, -800 + 70 * math.exp(-((x + 6) ** 2 + (z + 5) ** 2) / 16) + 40 * math.sin(x * 0.7) * math.sin(z * 0.6), z * 86), P(0.2 * math.sin(x), 1, 0.2 * math.cos(z)), X, (80, 15, 80), W.BLUE if (x * 3 + z * 5) % 13 == 0 else JEANNE if (x // 2 + z // 2) % 3 == 0 else LEAVES, "it was her who went up all of the hills", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 86, -800, z * 86)) < 1080]
    sh = P(420, 720, 330); [fill(w, sh + P(66 * x, 50 * h, (54 - 9 * abs(x)) * g), P(0, -0.3, g), X, (60, 14, 48), W.BLUE if h == 2 else JEANNE, "they were sending a ship all the way round the world", 446, 1130) for x in range(-3, 4) for h in range(3) for g in (-1, 1)] if False else None
    for n in range(10): p = P(-420 + 96 * n, -770 + 24 * (n % 2), -640 + 40 * abs(n - 4.5)); [fill(w, p, P(0.3 * math.sin(n * 2), 1, -0.4), P(math.sin(n), 0, math.cos(n)), (84, 11, 108), W.BLUE, "they are all still in a drawer", 446, 1130), fill(w, p + P(0, 24, -8), P(0.3 * math.sin(n * 2), 1, -0.4), P(math.sin(n), 0, math.cos(n)), (18, 11, 80), LEAVES, "they are all still in a drawer", 446, 1130), fill(w, p + P(math.sin(n) * 30, 40, math.cos(n) * 30), P(0.3 * math.sin(n * 2), 1, -0.4), P(math.sin(n + 0.8), 0, math.cos(n + 0.8)), (42, 11, 42), FLOWERS, "they are all still in a drawer", 446, 1130)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she tied herself up flat with some bandages", "she put some trousers on", "she had the big wooden presses", "he had a bad leg", "there was a tiny white flower right in the middle", "they are all still in a drawer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bush": eye([0, 160, -1950], [0, 20, 0], 72),
    "her": eye([-700, 200, -1500], [-300, -160, -100], 70),
    "drawer": eye([420, -420, -1600], [0, -260, 0], 76),
}
PARTS = {"nucleus": "Posy", "membrane": "Ivy", "cytoplasm": ("Petal", "even"), "sky": "Tallships"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaDragon", "Mass", 4), ("SandDollar", "Space", 4), ("MantisShrimp", "Charge", 4), ("Solaster", "Time", 4), ("Chelmon", "Space", 4))]
HIVES = []
