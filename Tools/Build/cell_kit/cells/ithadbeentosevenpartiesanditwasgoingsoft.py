"""It is a pineapple, and you can not eat it, it has got to go back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadbeentosevenpartiesanditwasgoingsoft"
SEED = 3764
NAME = "They Had Only Got It Until Eleven and Nobody Said So"
DESCRIPTION = "There was a fruit, and it had a crown on already, and everybody went mad about it. And a king had his picture painted being given one. And you could not get them. They came on a ship, and most of them went bad, and if you grew one you had to have a man, and he had a hot house, and he had to sleep in there. And one of them cost as much as a coach. So there was a shop. And you could hire it. And you had it for the evening, and you put it in the middle of the table with some other fruit under it, that did not matter. And everybody came in, and they said, oh. And nobody said, is it real. And you looked at it all through the soup, and you looked at it all through the fish. And the next night it went to somebody else, and they had some of the same people. And they thought, I have seen that before. And they did not say so. And there were ladies who took it for a walk, under their arm. And there was one with a guard. And in the end it had been to all of them, and it was leaning a bit, and there was a smell. And somebody who was really rich bought it, and they ate it. And then there were steam ships, and there was one on every barrow, and it was a penny a slice. And they had already put them on all the gate posts. They are still up there. And people think that they are something to do with pine cones."
SUBJECT = "The craze for the pineapple in Georgian Britain, hired out for an evening as a table centrepiece and carved on gateposts."
ORIGIN = {
    "maker": "a king who had his picture painted being given one",
    "today": "everybody has said oh",
    "needs": "another evening, it has got to be a cheap one",
}
PINE, GUESTS, LEAVES = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it had a crown on already, and everybody went mad about it
    c = P(0, 610, 0); RX, RY = 226, 262
    for m in range(9):
        ph = math.pi * (m + 0.5) / 9; y = -math.cos(ph) * RY; r = math.sin(ph) ** 0.8 * RX; k = max(5, round(math.tau * r / 78))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); nn = W.unit(o * math.sin(ph) + UP * -math.cos(ph) * 0.8); q = c + o * r + UP * y; t = P(-math.sin(a), 0, math.cos(a))
            if np.linalg.norm(q) > 445: fill(w, q, nn, W.unit(np.cross(nn, t) + t), (54, 20, 54), PINE, "a fruit and it had a crown on already", 446, 1130); fill(w, q + nn * 24, nn, W.unit(np.cross(nn, t) + t), (22, 14, 22), W.BLUE if (n + m) % 3 == 0 else GUESTS, "a fruit and it had a crown on already", 446, 1130)
    for r in range(4):
        k = 9 - r
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); lean = (0.95, 0.65, 0.38, 0.14)[r]; L = (170, 200, 215, 200)[r]
            for j_ in range(4): u = (j_ + 0.5) / 4; q = c + UP * (RY - 6 + 0.72 * L * u * (1 - 0.35 * u * lean) + 10 * r) + o * (26 + L * lean * u ** 1.25); (fill(w, q, W.unit(o - UP * lean * 0.6), W.unit(UP + o * lean * (0.5 + 1.1 * u)), (50 * (1 - 0.72 * u), 10, L / 4 * 0.95), W.BLUE if j_ == 3 or (j_ == 1 and n % 3 == 0) else LEAVES, "a fruit and it had a crown on already", 446, 1130) if np.linalg.norm(q) < 1105 else None)
    # you put it in the middle of the table with some other fruit under it, that did not matter
    for n in range(16): a = math.tau * n / 16; q = P(math.cos(a) * 330, 372, math.sin(a) * 330); ball(q, 52, (LEAVES, GUESTS, PINE, W.BLUE)[n % 4], "some other fruit under it that did not matter", 24, 10)
    for m, (R, y) in enumerate(((440, 300), (452, 268))): [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.4, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (30, 13, math.tau * R / 28 * 0.92), W.BLUE if n % 4 == m else PINE, "you put it in the middle of the table", 446, 1130) for n in range(28) for a in [math.tau * n / 28]]
    for e in range(6): a = math.tau * (e + 0.5) / 6; o = P(math.cos(a), 0, math.sin(a)); tube(w, [o * 452 + UP * 255, o * 500 + UP * 60, o * 560 - UP * 160, o * 520 - UP * 330], [18, 15, 15, 22], PINE, "you put it in the middle of the table", 6, 46, lambda t, k: W.BLUE if k % 4 == 1 else PINE)
    for r in range(5): R = 470 + 72 * r; k = round(math.tau * R / 104); [fill(w, P(math.cos(a) * R, -350, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (66, 12, math.tau * R / k * 0.92), W.BLUE if r == 3 or (n + r) % 9 == 0 else LEAVES, "everybody came in and they said oh", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for n in range(26): a = math.tau * n / 26; o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 800 + UP * (-396 - 66 * m) + o * (14 * math.sin(3 * n + m)), o, UP, (math.tau * 800 / 26 * 0.88, 10, 62), W.BLUE if (n + m) % 6 == 0 else LEAVES, "you put it in the middle of the table", 446, 1130) for m in range(2)]
    # everybody came in, and they said, oh, and nobody said, is it real
    for n in range(11):
        a = math.radians(-90 + 360 * (n + 0.5) / 11); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); q = o * 700 - UP * 338; disc(q, UP, 52, W.BLUE, "you looked at it all through the soup", 24, 8, lambda t_: PINE if t_ < 0.5 else W.BLUE)
        b = o * 890 - UP * 560; g = -o; C_ = (GUESTS, GUESTS, PINE)[n % 3]; tube(w, [b, b + UP * 90, b + UP * 190], [58, 48, 58], C_, "everybody came in and they said oh", 9, 40, lambda t_, k: W.BLUE if k == 1 else C_); h = b + UP * 268; look = W.unit(g + UP * 0.9); hd(h, 44, look, W.BLUE, GUESTS, "everybody came in and they said oh")
        big = n % 2 == 0
        for m in range(4 if big else 1): R = (52, 60, 52, 36)[m]; [fill(w, h + UP * (44 + 40 * m) + P(math.cos(v), 0, math.sin(v)) * R + o * 16, P(math.cos(v), 0.2, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (35, 12, math.tau * R / 8 * 0.88), LEAVES if (m + i) % 4 == 0 else W.BLUE, "everybody came in and they said oh", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 8, endpoint=False))]
        for e in (-1, 1): s0 = b + UP * 176 + t * 60 * e; tube(w, [s0, s0 + g * 60 + t * 24 * e - UP * 20, s0 + g * 96 - t * 20 * e + UP * (60 if n % 3 == 0 else 6)], [17, 15, 13], C_, "everybody came in and they said oh", 6, 34)
    # and there was one with a guard
    for e in (-1, 1): b = P(230 * e, -800, -600); g = P(0, 0, -1); man(w, b, UP, g, PINE, 1.35, ((0.3, 0.5), (0.9, 1.4)), 0.0, part="there was one with a guard") if np.linalg.norm(b) < 1140 else None; hd(b + UP * 265, 45, g, W.BLUE, PINE, "there was one with a guard"); [fill(w, b + UP * 312 + P(math.cos(v), 0, math.sin(v)) * 40, P(math.cos(v), 0, math.sin(v)), UP, (26, 11, 40), GUESTS, "there was one with a guard", 446, 1130) for v in np.linspace(0, math.tau, 8, endpoint=False)]; rod(b + P(74 * e, 10, -60), b + P(74 * e, 400, -60), 11, LEAVES, "there was one with a guard", 50); fill(w, b + P(74 * e, 440, -60), Z, UP, (28, 11, 70), W.BLUE, "there was one with a guard", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a fruit and it had a crown on already", "everybody came in and they said oh", "there was one with a guard", "some other fruit under it that did not matter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fruit": eye([-300, 700, -1500], [0, 640, 0], 50),
    "guests": eye([300, 100, -1850], [0, -330, -560], 56),
    "guards": eye([0, -500, -1750], [0, -620, -760], 46),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Chandeliers", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wobbegong", "Mass", 4), ("Cyanea", "Charge", 4), ("Aurelia", "Space", 4), ("Amblyrhynchus", "Time", 4), ("Hymenocera", "Charge", 4))]
HIVES = []
