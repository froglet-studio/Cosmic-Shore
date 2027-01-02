"""The one in the middle is not doing anything, he is the train.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hepulledwithhisarmsandhepushedwiththesticks"
SEED = 3902
NAME = "It Was Two Men and Some Bricks and That Was the Bridge"
DESCRIPTION = "It is a bridge and it is made of people. And there had been another bridge and it had fallen down, so nobody would believe him. And he said, I will show you. And he put two men on two chairs, and they held their arms out, and they had a stick each side. And at the ends there were some bricks on a rope. And in the middle there was a little seat, and it was not on anything. And there was a man called Kaichi, and he had come all the way from Japan to learn about bridges, and he sat on it. And he did not fall down. And you could feel your arms pull and the sticks push. And that is what the big red one does, it has got three of them. And he is on the money."
SUBJECT = "The human cantilever demonstration of the Forth Bridge, 1887, Benjamin Baker, Kaichi Watanabe, two men on chairs with sticks and bricks"
ORIGIN = {
    "maker": "a man called Kaichi, who has come from Japan to look",
    "today": "lift your feet up",
    "needs": "a cushion, it is quite a hard seat",
}
MEN, STICKS, BRICK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the seat in the middle, and the core is on it, and it is not on anything
    for i in range(9): [fill(w, P((i - 4) * 74, -470, (j_ - 3) * 74), UP, X, (68, 15, 68), W.BLUE if (i + j_) % 2 else STICKS, "the seat in the middle is not on anything", 446, 1130) for j_ in range(7)]
    for e in (-1, 1): [fill(w, P(e * 340, -430 + 62 * m, (j_ - 1) * 180), P(e, 0, 0), UP, (24, 24, 56), W.BLUE if m % 2 else STICKS, "the seat in the middle is not on anything", 446, 1130) for m in range(3) for j_ in range(3) if np.linalg.norm(P(e * 340, -430 + 62 * m, (j_ - 1) * 180)) > 455]
    # there are two men on two chairs, they are the bridge
    for e in (-1, 1):
        c = P(e * 720, -520, -60); f = -Z
        for m in range(6): [fill(w, c + UP * (62 + 74 * m) + P(math.cos(a) * (128 + 8 * m), 0, math.sin(a) * 88), W.unit(P(math.cos(a) * 88, 0, math.sin(a) * 128)), UP, (math.tau * 112 / 13 * 0.92, 15, 69), W.BLUE if n == 10 else MEN, "one of them is one end of the bridge", 446, 1130) for n in range(13) for a in [math.tau * n / 13]]
        hd(c + UP * 592, 84, f, W.BLUE, STICKS, "one of them is one end of the bridge", False); [fill(w, c + UP * (520 - 5 * abs(j_ - 2)) + P((j_ - 2) * 27, 0, -84), -Z, X, (24, 17, 24), STICKS, "one of them is one end of the bridge", 446, 1130) for j_ in range(5)]
        for s_ in (-1, 1): tube(w, [c + P(s_ * 130, 470, 0), c + P(s_ * (190 if s_ == e else 200), 330, -40), c + P(s_ * (250 if s_ == e else 280), 180, -60), c + P(s_ * (290 if s_ == e else 360), 40, -60)], [56, 48, 40, 34], MEN, "he pulled with his arms", 8, 50, lambda t, k: W.BLUE if t > 0.88 else MEN)
        for s_ in (-1, 1): rod(c + P(s_ * 90, -30, -120), c + P(s_ * (290 if s_ == e else 360), 60, -80), 36, STICKS, "he pushed with the sticks", 62)
        for s_ in (-1, 1): tube(w, [c + P(s_ * 66, 40, -70), c + P(s_ * 80, 30, -230), c + P(s_ * 84, -120, -270), c + P(s_ * 84, -260, -270)], [62, 56, 46, 40], MEN, "one of them is one end of the bridge", 8, 52, lambda t, k: STICKS if t > 0.85 else W.BLUE if 0.35 < t < 0.45 else MEN)
        [fill(w, c + P((i - 1.5) * 76, 10, (j_ - 1) * 76), UP, X, (70, 19, 70), W.BLUE if (i + j_) % 2 else BRICK, "they had got a chair each", 446, 1130) for i in range(4) for j_ in range(3)]; [fill(w, c + P(i * 130, -24 - 62 * m, k_ * 96), X, UP, (30, 30, 57), BRICK, "they had got a chair each", 446, 1130) for i in (-1, 1) for k_ in (-1, 1) for m in range(4)]; [fill(w, c + P((i - 1.5) * 76, 80 + 76 * m, 130), Z, X, (70, 13, 70), W.BLUE if (i + m) % 3 == 0 else BRICK, "they had got a chair each", 446, 1130) for i in range(4) for m in range(5)]
        # and at the end there are some bricks on a rope
        q = P(e * 985, -130, -90); [fill(w, q - UP * 62 * m + P(0, -300, 0) * 0, Z, UP, (13, 13, 56), W.BLUE, "there were some bricks on a rope", 446, 1130) for m in range(1, 4)]; [fill(w, q + P((i - 0.5) * 84, -290 - 44 * m, (j_ - 0.5) * 62), UP, X, (56, 38, 78), W.BLUE if (i + j_ + m) % 4 == 0 else BRICK, "there were some bricks on a rope", 446, 1130) for m in range(4) for i in range(2) for j_ in range(2) if np.linalg.norm(q + P((i - 0.5) * 84, -290 - 44 * m, 0)) < 1100]
    # this is the real one, he is going to do three of them
    for i in range(3):
        cx = (i - 1) * 520; z0 = 640
        for m in range(12): b = math.pi * (m + 0.5) / 12; [fill(w, q, P(0, math.sin(b), 0.6), W.unit(P(math.cos(b) * 0.7 * (1 if s_ > 0 else 1), 0.0, 0) + X), (38, 24, 44), W.BLUE if m % 4 == 0 else BRICK, "and the big one is red and it has got three", 446, 1130) for s_ in (-1, 1) for q in [P(cx + math.cos(b) * 240, 40 + s_ * math.sin(b) * 150, z0)] if 460 < np.linalg.norm(q) < 1090]
        [rod(P(cx + a_ * 240, 40, z0 + 10), P(cx + b_ * 60, 40 + c_ * 150, z0 + 10), 21, BRICK, "and the big one is red and it has got three", 60) for (a_, b_, c_) in ((-1, -1, 1), (-1, -1, -1), (1, 1, 1), (1, 1, -1))]
    [fill(w, P((i - 8) * 92, 30, 700), UP, X, (56, 17, 85), W.BLUE if i % 3 == 0 else STICKS, "and the big one is red and it has got three", 446, 1130) for i in range(17) if np.linalg.norm(P((i - 8) * 92, 30, 700)) < 1100]
    # that is Kaichi's friend with a book, and there is a floor
    FY = -850
    for r in range(8): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 11, math.tau * R / k * 0.9), W.BLUE if (3 * n + r) % 8 == 0 else BRICK if r % 3 == 1 else STICKS, "you could feel it in your arms", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i in range(3): c = P((i - 1) * 190, FY + 10, -560 - 60 * (i == 1)); f = Z; C = (BRICK, MEN, STICKS)[i]; man(w, c, UP, f, C, 1.2, ((0.6, 2.0 if i == 1 else 0.4), (0.9, 0.9)), 0.1, part="nobody had believed him"); hd(c + UP * 235, 37, f, W.BLUE, C, "nobody had believed him", False); [fill(w, c + UP * (278 + 22 * m), UP, X, (74 if m == 0 else 48, 19, 74 if m == 0 else 48), C, "nobody had believed him", 446, 1130) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the seat in the middle is not on anything", "he pulled with his arms", "he pushed with the sticks", "nobody had believed him", "one of them is one end of the bridge")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bridge": eye([0, 200, -1950], [0, -40, 0], 66),
    "man": eye([-1150, 250, -1500], [-640, -120, -100], 46),
    "back": eye([700, 500, 1750], [0, 0, 300], 58),
}
PARTS = {"nucleus": "Lightship", "membrane": "Compasses", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Mass", 4), ("Swan", "Mass", 3), ("Pipa", "Time", 4), ("Apalone", "Charge", 4), ("Beaver", "Space", 2))]
HIVES = []
