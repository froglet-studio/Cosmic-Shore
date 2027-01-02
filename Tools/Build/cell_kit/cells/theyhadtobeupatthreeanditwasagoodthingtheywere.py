"""It is some bread and it is the shape of a moon.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtobeupatthreeanditwasagoodthingtheywere"
SEED = 3680
NAME = "They Heard It Through the Floor While It Was Rising"
DESCRIPTION = "There was a very big army and it was all round the town, and it had been there for two months. And nobody could get in, and nobody could get out, and they had eaten the donkeys. And there was a big wall. And the army thought, we will go under it. And they dug at night, so that nobody would hear. And everybody was asleep. But there were some men who have to get up at three, and it was the bakers. And they were in the cellar, and they had their sleeves up, and it was nice and warm. And there was a bowl of peas on the floor. And the peas were jumping. And one of them put his ear on the bricks. And he said, that is not a mouse. And he ran, and he had flour all up him, and he left white feet all along the street. And they stopped it just in time. And there was a king who came down a hill with a lot of horses, and they had wings on, and that was the end of that. And they said to the bakers, what would you like. And they said, can we do a special one. And there had been a moon on all the flags. And so they did it that shape, so that you could bite it. And somebody took it to France and forgot to say. And it is probably not true, and I had two."
SUBJECT = "The legend of the Viennese bakers who heard the Ottoman tunnellers in the siege of 1683 and baked the crescent kipferl, ancestor of the croissant; King Sobieski's winged hussars."
ORIGIN = {
    "maker": "some men who get up at three",
    "today": "he has got his ear on the bricks",
    "needs": "the hill to have horses on it",
}
WALL, BAKERS, BREAD = W.TEAMS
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
    # so they did it that shape, so that you could bite it: one enormous one, round the core, with the points towards you
    pts = []; N = 34
    for n in range(N + 1): a = math.radians(-64 + 308 * n / N); pts.append((P(math.cos(a) * 690, 60 + math.sin(a) * 690, 80 - 260 * abs((n / N - 0.5) * 2) ** 2.5), 215 * math.sin(math.pi * n / N) ** 0.62 + 16))
    for n in range(N):
        (a_, ra), (b_, rb) = pts[n], pts[n + 1]; d = W.unit(b_ - a_); c = (a_ + b_) / 2; o = W.unit(P(c[0], c[1] - 60, 0)); s_ = np.cross(d, o); R = (ra + rb) / 2 * (1.0 if (n // 2) % 2 == 0 else 0.82); k = max(5, round(math.tau * R / 82))
        for z_ in range(k):
            q = math.tau * z_ / k; dr = o * math.cos(q) + s_ * math.sin(q); p = c + dr * R
            if 500 < np.linalg.norm(p) < 1110: fill(w, p, dr, d, (math.tau * R / k * 0.92, 12, np.linalg.norm(b_ - a_) * (1 + 0.0 * math.cos(q)) * 0.94), W.BLUE if (n // 2) % 2 and z_ % 4 == 0 else BAKERS if n % 4 == 1 and z_ % 3 == 0 else BREAD, "they did it that shape so that you could bite it", 446, 1130)
    # there was a big wall, and they were asleep; it goes round the back, and there are tents on the other side of it
    for i in range(30):
        a = math.radians(-12 + 204 * i / 29); o = P(math.cos(a), 0, math.sin(a))
        for v in range(4): p = o * 930 + UP * (-560 + 88 * v); (fill(w, p, -o, UP, (106, 24, 83), W.BLUE if (i + v) % 5 == 0 else WALL, "there was a big wall and everybody was asleep", 446, 1130) if (v < 3 or i % 2) and np.linalg.norm(p) < 1096 else None)
    # there were some men who have to get up at three, and they were in the cellar, and there was a bowl of peas, and the peas were jumping
    for i in range(-6, 7):
        for v in range(4): p = P(92 * i, -800 + 5 * abs(i), -560 + 92 * v); (fill(w, p, UP, X, (86, 14, 86), W.BLUE if (i + v) % 4 == 0 else WALL, "and they were in the cellar", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
    for n, (x, z, D_) in enumerate(((-420, -430, BAKERS), (-215, -540, BAKERS), (400, -440, BAKERS))):
        b = P(x, -780, z); man(w, b, UP, P(0.3 * (1 if x < 0 else -1), 0, -1), D_, 1.55, ((1.0, 1.4), (1.3, 0.9)), 0.1, part="there were some men who get up at three"); h = b + UP * 300; hd(h, 50, P(0, 0, -1), W.BLUE, BREAD, "there were some men who get up at three"); [fill(w, h + UP * (54 + 40 * m) + P(math.cos(q), 0, math.sin(q)) * (44 + 16 * m), P(math.cos(q), 0.1, math.sin(q)), UP, (36 + 12 * m, 13, 38), W.BLUE, "there were some men who get up at three", 446, 1130) for m in range(3) for q in [math.tau * z_ / 8 for z_ in range(8)]]
    # one of them has put his ear on the bricks
    b = P(150, -740, -620); tube(w, [b, b + X * 110 + UP * 40, b + X * 200 - UP * 6], [58, 74, 50], BAKERS, "he put his ear on the bricks and he said that is not a mouse", 9, 38); hd(b + X * 266 - UP * 16, 48, P(0.5, 0, -1), W.BLUE, WALL, "he put his ear on the bricks and he said that is not a mouse"); tube(w, [b + X * 10, b - X * 120 - UP * 20], [40, 26], WALL, "he put his ear on the bricks and he said that is not a mouse", 7, 40)
    bw = P(-40, -700, -700); [fill(w, bw + P(math.cos(q), 0, math.sin(q)) * (40 + 28 * m) + UP * 34 * m, W.unit(P(math.cos(q), -0.6, math.sin(q))), UP, (math.tau * (40 + 28 * m) / 11 * 0.92, 12, 34), W.BLUE if m == 2 else WALL, "and the peas were jumping", 446, 1130) for m in range(3) for q in [math.tau * z_ / 11 for z_ in range(11)]]; [ball(bw + P(80 * math.sin(n * 2.4), 90 + 26 * n, 70 * math.cos(n * 2.4)), 19, BREAD, "and the peas were jumping", 16, 9) for n in range(9)]
    # and there was a king who came down a hill with a lot of horses, and they had wings on
    for n, (x, y, z) in enumerate(((-800, 380, -330), (-880, 130, -120), (800, 380, -330), (880, 130, -120))):
        c = P(x, y, z); f = W.unit(P(-0.55 * np.sign(x), -0.30, -0.8)); up = W.unit(UP - f * (UP @ f)); sd = np.cross(up, f); k = 1.0
        tube(w, [c - f * 90, c, c + f * 86], [44, 54, 46], BAKERS if n % 2 else WALL, "a king came down the hill and the horses had wings on", 8, 44); tube(w, [c + f * 90 + up * 20, c + f * 140 + up * 100, c + f * 196 + up * 92], [32, 26, 18], BAKERS if n % 2 else WALL, "a king came down the hill and the horses had wings on", 7, 34)
        [rod(c + f * 74 * g + sd * 30 * e - up * 40, c + f * (74 * g + 60 * (1 if e * g > 0 else -0.3)) + sd * 34 * e - up * 146, 18, W.BLUE, "a king came down the hill and the horses had wings on", 38, 0) for g in (-1, 1) for e in (-1, 1)]
        tube(w, [c + up * 50, c + up * 140], [34, 28], BREAD, "a king came down the hill and the horses had wings on", 7, 36); ball(c + up * 170, 28, W.BLUE, "a king came down the hill and the horses had wings on", 20, 11); [fill(w, c - f * (44 - 34 * math.cos(0.35 * m)) + up * (100 + 44 * m) + sd * 34 * e, sd, W.unit(up + f * 0.16 * m), (54, 11, 41), W.BLUE if m % 2 else BREAD, "a king came down the hill and the horses had wings on", 446, 1130) for e in (-1, 1) for m in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his ear on the bricks and he said that is not a mouse", "and the peas were jumping", "there were some men who get up at three", "a king came down the hill and the horses had wings on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bread": eye([0, 60, -2050], [0, 20, 0], 88),
    "cellar": eye([120, -380, -1700], [0, -560, -300], 58),
    "king": eye([-1300, 700, -1200], [-200, 60, 0], 74),
}
PARTS = {"nucleus": "Candles", "membrane": "Buoys", "cytoplasm": ("Star", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Owl", "Space", 2), ("Duskbat", "Charge", 4), ("Orthocone", "Mass", 4), ("Lemur", "Mass", 3))]
HIVES = []
