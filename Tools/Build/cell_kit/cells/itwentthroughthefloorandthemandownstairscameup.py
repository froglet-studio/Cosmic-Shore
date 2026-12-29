"""It is a cup of coffee and he has counted it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentthroughthefloorandthemandownstairscameup"
SEED = 3593
NAME = "There Were Sixty and If You Talked He Started Again"
DESCRIPTION = "It was the first thing that he did. And he had got a glass jar, and it was full of beans. And he put them on the table, and he did them one at a time, and it was sixty. It was not fifty nine. And if there was somebody there then he did sixty for them as well, and you had to be quiet. And then he put it in the grinder, and he had it. And then he went for a walk, and he hummed, and it was not a tune, it was more of a howl, and he waved his arms about, and there were some oxen, and they ran off. And he had a pencil and it was a carpenter's one. And he came back, and he was hot, and he stood in the middle of the room, and he had got a big jug. And he poured it on his head. And he did it again. And he was still going up and down doing the howl. And it went on the floor, and it went in the floor, and the man downstairs looked up. And so he had to move. And he moved nearly seventy times. And he had got four pianos, and they had not got any legs, and he lay down on the floor with one so that he could feel it. Because he could not hear any of it by then. And there was some soup under the bed. And somebody came to see him, and he said, whatever is that, and he played it to him. And he cried, and he forgot about the soup. And then he had another sixty."
SUBJECT = "Ludwig van Beethoven's habits as told by Anton Schindler and others: sixty coffee beans counted for each cup, water poured over his hands and head while he hummed, floods through the floor in Vienna, and pianos without legs."
ORIGIN = {
    "maker": "a man downstairs",
    "today": "he has got to forty one",
    "needs": "you to be quiet",
}
HAIR, WATER, BEAN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for lay in (1, 0):                                                        # and he waved his arms about and he was hot: the core is his head
        for i in range(18 - lay):                                             # great locks, and every one is a whole lock from the root to the tip
            a0 = math.radians(-24 + 228 * (i + 0.5 * lay) / 17); lg = (430, 560, 480, 590, 390, 540)[(i * 5 + lay * 2) % 6] - 90 * lay; sw = (0.34 if math.cos(a0) > 0 else -0.34) * (1 if i % 4 else -0.5)
            pts = [P(math.cos(a0 + sw * t * t) * (506 + lg * t), math.sin(a0 + sw * t * t) * (500 + lg * t), -70 + 150 * lay + 60 * math.sin(3.0 * t + i)) for t in np.linspace(0, 1, 9)]
            pts = [p * min(1, 1090 / np.linalg.norm(p)) for p in pts]; tube(w, pts, [54, 58, 58, 54, 48, 41, 33, 25, 16], HAIR, "it was more of a howl and he waved his arms about", 7, 58, lambda t, k, i=i, lay=lay: W.BLUE if t > 0.88 else WATER if lay else HAIR, 14)
    for e in (-1, 1): [fill(w, P(e * (70 + 56 * m), 250 - 20 * m + 62 * m * 0.75, -440 + 26 * m), P(0.2 * e, 0.3, -1), P(e, 0.5, 0), (54 - 4 * m, 34, 56), HAIR if m % 2 == 0 else W.BLUE, "he was cross with it", 446, 1130) for m in range(5)]
    for r in range(4):                                                        # his collar, and his necktie
        for i in range(-5, 6): a = i * 0.21; R = 500 + 26 * r; p = P(math.sin(a) * R, -330 - 84 * r, -math.cos(a) * R * 0.72); p = p * max(1, 492 / np.linalg.norm(p)); fill(w, p, P(math.sin(a), 0.2, -math.cos(a)), P(0, -1, 0), (R * 0.2, 16, 80), W.BLUE if r < 2 and abs(i) < 4 else BEAN, "he had a pencil and it was a carpenter's one", 446, 1130)
    [tube(w, [P(e * 300, -560, 60), P(e * 620, -640, 10), P(e * 760, -780, -180)], [150, 146, 110], BEAN, "he had a pencil and it was a carpenter's one", 15, 56, lambda t, k: W.BLUE if k % 7 == 0 else BEAN) for e in (-1, 1)]
    jg = P(470, 800, -280)                                                    # and he had got a big jug, and he poured it on his head
    ax = W.unit(P(0.75, 0.55, -0.1)); s1 = W.unit(np.cross(ax, Z)); s2 = np.cross(s1, ax)
    for r in range(6): R = (92, 128, 142, 128, 96, 88)[r]; k = max(8, round(math.tau * R / 62)); [fill(w, jg + ax * (130 - 54 * r) + (s1 * math.cos(q) + s2 * math.sin(q)) * R, s1 * math.cos(q) + s2 * math.sin(q), ax, (math.tau * R / k * 0.92, 17, 50), W.BLUE if r in (1, 4) else BEAN, "he had got a big jug", 446, 1130) for z in range(k) for q in [math.tau * z / k] if np.linalg.norm(jg + ax * (130 - 54 * r) + (s1 * math.cos(q) + s2 * math.sin(q)) * R) < 1106]
    for n in range(9):
        for m in range(15):
            u = m / 14; a = 1.10 + (n - 4) * 0.05 + (n - 4) * 0.26 * u * (1 if n != 4 else 0); R = 720 - 200 * min(1, u * 2.2) + 40 * (n % 2); th = math.radians(62 - 118 * u) if n >= 4 else math.radians(62 + 118 * u); p = P(math.cos(th) * R, math.sin(th) * R * 0.99, -190 - 26 * (n % 4) - 60 * math.sin(math.pi * u)); t = P(math.sin(th), -math.cos(th), 0) * (1 if n >= 4 else -1); (fill(w, p, P(0, 0.2, -1), t, (30, 16, 74), W.BLUE if (m + n) % 3 == 0 else WATER, "he poured it on his head", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    for i in range(10):                                                       # and it was sixty
        for j in range(6): p = P(-216 + 48 * i, -716 + 10 * j, -730 + 58 * j); ball(p, (21, 16, 25), BEAN, "it was sixty and it was not fifty nine", 12, 11, lambda q: W.BLUE if abs(q[0]) < 0.25 else BEAN)
    for i in range(-5, 6):
        for j in range(-1, 6): p = P(76 * i, -764 + 10 * j, -770 + 70 * j); (fill(w, p, P(0, 1, -0.14), X, (66, 16, 72), W.BLUE if (i + j) % 6 == 0 else HAIR, "he put them on the table", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    cp = P(400, -640, -640); tube(w, [cp - UP * 60, cp, cp + UP * 60], [54, 86, 96], WATER, "it went in the grinder and he had it", 12, 36, lambda t, k: W.BLUE if t > 0.8 or k % 4 == 0 else WATER); disc(cp + UP * 44, UP, 74, BEAN, "it went in the grinder and he had it", 32, 12); [fill(w, cp + P(110 + 30 * math.sin(q), 40 * math.cos(q), 0), P(math.sin(q), math.cos(q), 0), P(math.cos(q), -math.sin(q), 0), (20, 20, 38), WATER, "it went in the grinder and he had it", 446, 1130) for q in (0.1, 0.9, 1.7, 2.5, 3.1)]
    pn = P(-560, -780, -430); [fill(w, pn + P(70 * i, 0, 80 * j), UP, X, (74, 50, 66), W.BLUE if (i + j) % 3 == 0 else BEAN, "they had not got any legs", 446, 1130) for i in range(-2, 3) for j in range(-1, 2) if np.linalg.norm(pn + P(70 * i, 0, 80 * j)) < 1100]; [fill(w, pn + P(-150 + 25 * i, 14, -146), UP, Z, (22, 14, 52), W.BLUE if i % 2 else HAIR, "they had not got any legs", 446, 1130) for i in range(13) if np.linalg.norm(pn + P(-150 + 25 * i, 14, -146)) < 1100]; [fill(w, pn + P(70 * i, 110, 120), P(0, 0.5, -1), X, (150, 18, 66), BEAN if i % 2 else W.BLUE, "they had not got any legs", 446, 1130) for i in range(-2, 3) if np.linalg.norm(pn + P(70 * i, 150, 120)) < 1090]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was sixty and it was not fifty nine", "he had got a big jug", "he poured it on his head", "it went in the grinder and he had it", "they had not got any legs", "he was cross with it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([0, 100, -2050], [0, 0, 0], 82),
    "beans": eye([60, -260, -1650], [0, -260, -80], 64),
    "jug": eye([620, 640, -1400], [160, 160, -40], 74),
}
PARTS = {"nucleus": "Reels", "membrane": "Score", "cytoplasm": ("Drop", "even"), "sky": "Twilight"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Bee", "Mass", 2))]
HIVES = []
