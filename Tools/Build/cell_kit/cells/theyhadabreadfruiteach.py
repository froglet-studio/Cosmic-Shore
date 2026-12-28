"""It is a boat and there is not any room in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadabreadfruiteach"
SEED = 3538
NAME = "He Had Shouted at Them and Then They Put Him in a Boat"
DESCRIPTION = "They had come for some trees. It was a thousand of them, and they were in pots, and they had the best cabin, and they had more to drink than anybody else did. And it was very nice on that island. And they had been there for six months, and they did not want to go home. And the captain was one of those who shouts. And he had counted his coconuts. And he said that somebody had been at them. And one morning it was still dark, and they came in and they got him, and he was in his nightshirt. And they put him in a little boat. And eighteen more of them got in as well, and it was for about ten. And the edge of it was that far out of the water. And they had some bread, and they had some pork, and somebody threw a cutlass in. And the rest of them waved, and they threw all of the trees over the side. And he had not got a map. And he had a pair of scales, and he had made them out of two coconut shells, and he used a bullet for the weight, and that is how much bread you had. And they caught a bird, and it was one bird. And it was three thousand six hundred miles. And it was forty one days. And he got them there. And he was still shouting."
SUBJECT = "William Bligh cast adrift in the Bounty's launch by Fletcher Christian, 28 April 1789, with eighteen men: 3,618 miles to Timor, bread weighed against a pistol ball in coconut shell scales; the breadfruit thrown overboard."
ORIGIN = {
    "maker": "some people who had had enough of him",
    "today": "it is about day nine",
    "needs": "another two feet of boat",
}
SAILORS, SEA, BOAT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def sea(y0, R0, dm, part, amp=60, fr=0.011, th=17):
        for r in range(R0, 12):
            R = 94 * r; k = round(math.tau * R / 94)
            for i, a in enumerate([math.tau * z / k for z in range(k)]):
                wv = math.sin(R * fr + 2.5 * math.sin(a * 2)); p = P(math.cos(a) * R, y0 + amp * wv * (R / 1100), math.sin(a) * R)
                if np.linalg.norm(p) < 1120: fill(w, p, P(-0.5 * wv * math.cos(a), 1, -0.5 * wv * math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (88, th, 88), W.BLUE if wv > 0.86 else dm, part, 446, 1130)
    for r in range(6):                                                        # and they put him in a little boat
        for i in range(27):
            t = -1 + 2 * (i + 0.5) / 27; wd = math.sqrt(max(0, 1 - abs(t) ** 2.4))
            for e in (-1, 1):
                if wd < 0.12: continue
                p = P(t * 960, -300 - 72 * r + 190 * t * t * (1 - r / 9), e * (560 - 50 * r - 4 * r * r) * wd ** 0.8)
                if 470 < np.linalg.norm(p) < 1130: fill(w, p, P(0.4 * t, -0.3, e), P(1, 0.38 * t, -e * 0.6 * t), (68, 24, 76), W.BLUE if r == 0 and i % 2 or (i * 3 + r * 5) % 17 == 0 else SAILORS if r == 1 else BOAT, "they put him in a little boat", 446, 1130)
    for n in range(14):                                                       # and eighteen more of them got in as well
        a = math.tau * (n + 0.5) / 14; x, z = math.cos(a) * 740, math.sin(a) * 520
        if math.sin(a) < -0.9: continue
        c = P(x, -300 + 150 * (x / 960) ** 2, z); c = c if np.linalg.norm(c) > 560 else c * 560 / np.linalg.norm(c); man(w, c + UP * -60, UP, W.unit(P(-math.cos(a), 0.2, -math.sin(a) - 0.4)), (SAILORS, SEA, SAILORS)[n % 3], 1.75, (((1.3, 1.2), (1.3, 1.3)), ((0.9, 2.2), (0.6, 0.6)), ((0.6, 0.5), (1.0, 1.6)))[n % 3], 0.0, hat=W.BLUE if n % 2 else BOAT, part="eighteen more of them got in as well")
    for n, x in enumerate((-520, 0, 520)):                                    # and it was three thousand six hundred miles
        for e in (-1, 1): a_ = P(x, -250, e * 480); b_ = P(x + 140, -720, e * 860); (rod(a_, b_, 18, BOAT, "it was three thousand six hundred miles", 56, 5), [fill(w, b_ + P(20 * m, -40 * m, e * 30 * m), P(1, 0.3, 0), b_ - a_, (74, 15, 60), W.BLUE if m == 1 else BOAT, "it was three thousand six hundred miles", 446, 1130) for m in range(2)]) if np.linalg.norm(b_) < 1120 else None
    rod(P(0, 410, 260), P(0, 1040, 200), 34, BOAT, "it was forty one days", 60, 4); rod(P(-520, 860, 150), P(520, 980, 150), 26, BOAT, "it was forty one days", 56)
    for i in range(12):
        for v in range(6): x = -500 + 90 * i; t = v / 5; p = P(x * (1 - 0.06 * v), 860 + 0.115 * (x + 500) - 34 - 82 * v, 130 + 170 * math.sin(math.pi * t) * 1.0); fill(w, p, P(0, 0.4 * math.cos(math.pi * t), -1), X, (78, 13, 84), W.BLUE if (i * 3 + v) % 11 == 0 else SEA if (i, v) in ((4, 2), (5, 3), (4, 3), (5, 2)) else SAILORS if v % 2 else BOAT, "it was forty one days", 446, 1130) if 470 < np.linalg.norm(p) < 1120 else None
    cp = P(-500, -330, -560); man(w, cp, UP, W.unit(P(0.6, 0.3, -0.8)), SAILORS, 2.5, ((1.6, 1.9), (0.7, 0.6)), 0.2, part="he was still shouting"); hd(cp + UP * 470, 86, P(0.4, 0.1, -1), SAILORS, W.BLUE, "he was still shouting"); disc(cp + UP * 440 + P(36, 0, -92), P(0.4, 0, -1), 32, W.BLUE, "he was still shouting", 19, 15); [fill(w, cp + UP * (210 - 54 * m) + P(math.cos(q) * (66 + 20 * m), 0, math.sin(q) * (66 + 20 * m)), P(math.cos(q), 0.3, math.sin(q)), UP, ((66 + 20 * m) * 0.6, 13, 56), W.BLUE if (z + m) % 3 else SEA, "he was in his nightshirt", 446, 1130) for m in range(4) for z in range(10) for q in [math.tau * z / 10]]
    [rod(cp + P(80 + 40 * m, 470 + 30 * e * (m + 1), -120), cp + P(120 + 46 * m, 480 + 44 * e * (m + 1), -130), 12, SEA, "he was still shouting", 34) for m in range(3) for e in (-1, 0, 1)]
    sc = P(330, 60, -660)                                                     # and he had a pair of scales, and he had made them out of two coconut shells
    rod(sc + P(-170, 20, 0), sc + P(170, -20, 0), 18, W.BLUE, "he had a pair of scales", 44); rod(sc, sc + UP * 150, 14, W.BLUE, "he had a pair of scales", 40)
    for e, dy in ((-1, -190), (1, -240)): c = sc + P(170 * e, dy, 0); [rod(sc + P(170 * e, -20 * e, 0), c + P(math.cos(q) * 70, 20, math.sin(q) * 70), 8, SEA, "he had a pair of scales", 46) for q in (0.3, 2.4, 4.5)]; ball(c, (82, 74, 82), BOAT, "two coconut shells", 30, 14, lambda q: W.BLUE if q[1] > 0.1 else BOAT, lambda q: q[1] < 0.25); ball(c + UP * 34, 26 if e < 0 else (58, 26, 50), SAILORS if e < 0 else W.BLUE, "two coconut shells", 20, 13)
    sea(-800, 4, SEA, "it was that far out of the water", 90, 0.013, 18)
    for n in range(7): a = math.radians(196 + 24 * n); c = P(math.cos(a) * 860, -700 + 30 * (n % 2), math.sin(a) * 800); (tube(w, [c, c + UP * 66], [36, 50], BOAT, "they threw all of the trees over the side", 8, 32, lambda t, k: W.BLUE if t > 0.6 else BOAT), [fill(w, c + UP * 104 + P(math.cos(q) * 46, 10, math.sin(q) * 46), P(math.cos(q), 1.2, math.sin(q)), P(math.cos(q), 0.4, math.sin(q)), (34, 11, 76), SEA if z % 2 else SAILORS, "they threw all of the trees over the side", 446, 1130) for z in range(6) for q in [math.tau * z / 6]]) if abs(c[0]) > 150 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was still shouting", "two coconut shells", "he had a pair of scales", "he was in his nightshirt", "they threw all of the trees over the side", "eighteen more of them got in as well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boat": eye([0, 160, -2050], [0, 0, 0], 78),
    "captain": eye([-760, 160, -1550], [-200, 0, -100], 68),
    "scales": eye([520, 40, -1550], [140, -60, -80], 66),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Oars", "cytoplasm": ("Barley", "even"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 2))]
HIVES = []
