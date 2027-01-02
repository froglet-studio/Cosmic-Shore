"""It is raining and one of them is winning.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentsidewaysandgotalittleoneanditwasoff"
SEED = 3756
NAME = "He Said I Will Have the One on the Left"
DESCRIPTION = "They were lords, and they had not got anything to do. And there was a club, and it had a window, and they sat in it, and it was raining. And there were two drops of rain, and they were at the top of the window. And one of them said, I will have the one on the left. And the other one said, how much. And he said, three thousand pounds. And it was a great deal, you could have had a street. And they looked at it. And the one on the left went down a bit, and then it stopped, and it had a think. And the one on the right came down very steadily, and it was fat. And everybody had got up out of their chairs. And the waiter was there with a tray and he did not breathe. And the one on the left went sideways and it got a little one, and it was off. And they were nearly at the bottom, and there was not a hair in it. And they ran together. They went into one drop. And it went down to the wood, and there it was. And nobody said anything, for quite a while. And they wrote it in the book. It was a big book, and everything was in it, and there was one about who would go bald, and there was one about if a man could live under water. And one of them said, there are two more at the top."
SUBJECT = "Lord Alvanley's bet of three thousand pounds on two raindrops running down the bow window of White's club."
ORIGIN = {
    "maker": "two lords, who had not got anything to do",
    "today": "there is not a hair in it",
    "needs": "two more, at the top",
}
GLASS, LORDS, DROPS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there was a club and it had a window, and it stuck out, and they sat in it
    for n in range(31):
        a = math.radians(-8 + 196 * n / 30); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); L = math.radians(196 / 30) * 800
        for m in range(17):
            y = 640 - 70 * m; bar = n % 5 == 0; cross = m % 4 == 0
            if (bar or cross) and np.linalg.norm(P(800, y, 0)) < 1100: fill(w, o * 800 + UP * y, -o, UP if bar else t, (40 if bar else 34, 9, 65 if bar else L * 0.92), W.BLUE if bar and m % 4 == 2 else GLASS, "there was a club and it had a window", 446, 1130)
    for m in range(3): [fill(w, P(math.cos(a) * (790 - 60 * m), -500 - 26 * m, math.sin(a) * (790 - 60 * m)), UP, P(-math.sin(a), 0, math.cos(a)), (56, 8, math.radians(196 / 24) * 760 * 0.92), W.BLUE if m == 1 else GLASS, "it went down to the wood", 446, 1130) for n in range(24) for a in [math.radians(-8 + 196 * (n + 0.5) / 24)]]
    # it was raining
    for i in range(150):
        a = math.radians(-4 + 188 * ((i * 0.618) % 1)); R = 880 + 120 * ((i * 0.7549) % 1); y = 560 - 960 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, q, -P(math.cos(a), 0, math.sin(a)), W.unit(P(0.12, -1, 0)), (9, 9, 60), W.BLUE if i % 3 else DROPS, "it was raining", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    # and there were two drops of rain, and they were at the top of the window
    def drop(c, R, C_, wob, part, tail):
        for m in range(13):
            z = m / 12; yy = -R + 3.1 * R * z; rr = R * (math.sqrt(max(0, 1 - ((yy) / R) ** 2)) if yy < 0.28 * R else 0.96 * (1 - (yy - 0.28 * R) / (1.82 * R)) ** 1.3); k = max(4, round(math.tau * rr / 40))
            if rr < 8: continue
            [fill(w, c + UP * yy + P(math.cos(v), 0, math.sin(v) * 0.6) * rr, W.unit(P(math.cos(v), -0.5 + z, math.sin(v) / 0.6)), P(-math.sin(v), 0, math.cos(v)), (3.1 * R / 12 * 0.9, 16, math.tau * rr / k * 0.84), W.BLUE if abs(v - 3.9) < 0.42 and 0.2 < z < 0.52 else C_, part, 446, 1130) for v in np.linspace(0, math.tau, k, endpoint=False)]
        last = None
        for m in range(tail):
            y = c[1] + R * 2.0 + 40 * m; q = P(c[0] + wob * math.sin(0.55 * m) * min(1, m / 4), y, c[2] + 0.35 * m * 14)
            if np.linalg.norm(q) > 1090: break
            if last is not None: fill(w, (q + last) / 2, -Z, W.unit(q - last), (30 + 8 * math.sin(m), 10, np.linalg.norm(q - last) * 0.86), W.BLUE if m % 3 == 0 else C_, part, 446, 1130)
            last = q
    drop(P(-420, 60, -560), 128, DROPS, 74, "the one on the left went sideways and got a little one", 14); drop(P(400, -70, -560), 150, LORDS, 12, "the one on the right was fat and very steady", 16)
    for x, y, R, C_ in ((-560, 190, 34, DROPS), (-250, 260, 26, DROPS), (560, 300, 30, LORDS), (300, 420, 22, LORDS), (-620, 460, 24, DROPS)): ball(P(x, y, -520), P(R, R * 1.25, R * 0.7), C_, "and there were some little ones", 17, 9)
    # they were lords, and one of them said, three thousand pounds
    for e in (-1, 1):
        c = P(330 * e, -640, -640); f = W.unit(P(-0.55 * e, 0.0, 0.35)); f = W.unit(P(-0.8 * e, 0, -0.35)); s_ = np.cross(UP, f)
        for i in range(-2, 3): [fill(w, c + s_ * 56 * i + f * 56 * j_, UP, f, (53, 14, 53), GLASS if (i + j_) % 3 else W.BLUE, "they sat in it", 446, 1130) for j_ in range(-1, 3)]; [fill(w, c + s_ * 56 * i - f * 100 + UP * (40 + 56 * j_), f, UP, (53, 12, 53), GLASS, "they sat in it", 446, 1130) for j_ in range(5 - (abs(i) == 2))]
        for z in (-1, 1): tube(w, [c + s_ * 156 * z - f * 90 + UP * 62, c + s_ * 156 * z + f * 130 + UP * 62], [34, 34], GLASS, "they sat in it", 8, 40)
        q = c + UP * 26; sit(w, q, f, LORDS, 1.6, ((1.3, 2.4 if e < 0 else 1.3), (0.9, 1.2)), "he said I will have the one on the left"); h = q + UP * 198; hd(h, 56, W.unit(f + UP * 0.6), W.BLUE, DROPS if e < 0 else LORDS, "he said I will have the one on the left"); [fill(w, h - UP * (54 + 14 * m) + f * 34, W.unit(f + UP * 0.3), s_, (17, 13, 62 - 16 * m), W.BLUE, "he said I will have the one on the left", 446, 1130) for m in range(3)]
    # the waiter was there with a tray and he did not breathe
    b = P(0, -760, -740); g = P(0, 0, 1); man(w, b, UP, g, DROPS, 1.35, ((0.6, 2.2), (0.4, 0.5)), 0.0, part="the waiter did not breathe"); hd(b + UP * 265, 44, W.unit(g + UP * 0.5), W.BLUE, LORDS, "the waiter did not breathe"); q = b + UP * 330 + P(-60, 0, 60); disc(q, UP, 66, W.BLUE, "the waiter did not breathe", 26, 10); [tube(w, [q + P(x, 8, 0), q + P(x, 30, 0), q + P(x, 62, 0)], [16, 5, 18], GLASS, "the waiter did not breathe", 6, 24) for x in (-28, 28)]
    # and they wrote it in the book
    c = P(0, 690, -230); up_ = W.unit(P(0, 0.75, 0.66)); 
    for e in (-1, 1):
        for i in range(4): x = 26 + 52 * i; [fill(w, c + X * e * x + up_ * 50 * j_ + np.cross(X, up_) * (-26 * math.sin(math.pi * (i + 0.5) / 5)), W.unit(np.cross(up_, X) * 1 + X * e * 0.25 * (2 - i) / 2), up_, (48, 11, 47), W.BLUE, "they wrote it in the book", 446, 1130) for j_ in range(-3, 4)]
        [fill(w, c + X * e * 122 + up_ * (130 - 42 * m) + np.cross(up_, X) * 44, np.cross(up_, X), X, (13, 9, 150 - 40 * (m % 3)), LORDS if e < 0 else DROPS, "they wrote it in the book", 446, 1130) for m in range(7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the one on the left went sideways and got a little one", "the one on the right was fat and very steady", "he said I will have the one on the left", "the waiter did not breathe")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "race": eye([0, 100, -2000], [0, 60, -560], 50),
    "lords": eye([-100, -350, -1700], [0, -540, -640], 50),
    "book": eye([100, 350, -1500], [0, 660, -230], 50),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Gaslights", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Midge", "Time", 5), ("Owlfly", "Mass", 4), ("Quetzalcoatlus", "Space", 2), ("Yi", "Charge", 4), ("Sagittarius", "Time", 4))]
HIVES = []
