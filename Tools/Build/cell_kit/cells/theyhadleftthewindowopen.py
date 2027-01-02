"""It is a hall and somebody has opened a box.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadleftthewindowopen"
SEED = 3518
NAME = "Somebody Shouted for Proof So He Took the Lid Off"
DESCRIPTION = "There were four of them, and they had been to see a big flat hill, and there was not any way up it. And they had got up it. And they said that there were dinosaurs on the top. And nobody believed them. There was a meeting, and there were five thousand people, and they were sitting on each other. And a man got up and he had got a beard, and he said it all nicely. And somebody shouted, prove it. And everybody was stamping. So he said, all right. And they brought a big box in, and it was a packing case, and it had got a rope round it. And he took the lid off, and he said, come on then, pretty, pretty. And there was a scratching noise. And it put its head out. It was horrible. It had got a beak full of teeth, and two little red eyes, and a shawl on. And there was a duke in the front row and he fell in the orchestra. And then it got up on the edge, and it opened its wings, and they were twenty foot. And it went round and round the hall over everybody, and it smelled. And he shouted, shut the window. And it was a bit late for that."
SUBJECT = "Professor Challenger's pterodactyl let loose in the Queen's Hall, London, in The Lost World by Arthur Conan Doyle, 1912: the packing case, the Zoological Institute meeting, the open window, Summerlee, Lord John Roxton."
ORIGIN = {
    "maker": "it came off the top of a flat hill",
    "today": "it is on its second time round",
    "needs": "a window that shuts",
}
BEAST, SEATS, BOX = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r in range(5):                                                        # there were five thousand people, and they were sitting on each other
        for i in range(34):
            a = math.radians(-58 + 296 * i / 33); d = P(math.cos(a), 0, math.sin(a)); R = 780 + 44 * r; y = -560 + 200 * r
            p = d * R + UP * y
            if np.linalg.norm(p) > 1100: p = p * 1100 / np.linalg.norm(p)
            fill(w, p, -d + UP * 0.2, UP, (R * 0.142, 26, 96), W.BLUE if (i + r) % 5 == 0 else SEATS, "there was a meeting", 446, 1130); fill(w, p + UP * 62 - d * 34, UP, d, (R * 0.140, 17, 70), BOX if i % 4 else W.BLUE, "there was a meeting", 446, 1130) if np.linalg.norm(p + UP * 62) < 1110 else None
            if (i * 3 + r) % 2 == 0: h = p + UP * 112 - d * 50; ball(h, 34, BOX if (i + r) % 3 else SEATS, "they were sitting on each other", 25, 12, lambda q, d=d: W.BLUE if q @ d < -0.93 else BOX if (i + r) % 3 else SEATS) if np.linalg.norm(h) < 1100 else None
    th_ = math.radians(17); ax = P(math.cos(th_), math.sin(th_), 0); dn = P(math.sin(th_), -math.cos(th_), 0); o = P(-60, 590, -330)   # it opened its wings, and they were twenty foot
    for e in (-1, 1):
        top = lambda t, e=e: o + ax * e * (90 + 760 * t) + dn * (-150 * math.sin(min(1, t * 1.9) * math.pi / 2) + 330 * max(0, t - 0.5) ** 1.3) + P(0, 0, 130 * t)
        tube(w, [top(z / 6) for z in range(7)], [54, 52, 48, 44, 34, 26, 12], BEAST, "it opened its wings", 9, 48, lambda t, k: W.BLUE if (k + int(t * 20)) % 13 == 0 else BEAST); [rod(top(0.5) - dn * 30 + ax * e * 16 * m, top(0.5) - dn * 110 + ax * e * (20 + 40 * m), 13, W.BLUE, "it opened its wings", 40) for m in (-1, 0, 1)]
        for i in range(10):
            t = (i + 0.5) / 10; L_ = 2 + round(5.2 * math.sin(math.pi * (0.16 + 0.80 * t)))
            for m in range(L_):
                p = top(t) + dn * (76 + 76 * m) + P(0, 0, 14 * m); 
                if np.linalg.norm(p) > 470: fill(w, p, P(0.14 * math.sin(i * 1.6), 0.15, -1), dn, (74, 12, 72), W.BLUE if m == L_ - 1 else BOX if i % 3 == 1 else BEAST, "it opened its wings", 446, 1130)
    tube(w, [o - dn * 40 + P(0, 0, 60), o + P(0, 0, -30), o + dn * 90 + P(-40, 0, -110), o + dn * 40 + P(-90, 0, -190)], [70, 118, 100, 60], BEAST, "it went round and round the hall", 17, 46, lambda t, k: W.BLUE if 5 < k < 10 and int(t * 24) % 2 else BEAST)
    for e in (-1, 1): tube(w, [o + ax * 70 * e + dn * 90, o + ax * 130 * e + dn * 190 + P(0, 0, -60), o + ax * 120 * e + dn * 250 + P(0, 0, -110)], [30, 22, 18], BEAST, "it went round and round the hall", 7, 36)
    hp = o + P(-120, 70, -260); ball(hp, (100, 84, 88), BEAST, "it put its head out", 34, 13); tube(w, [hp + P(50, 70, 20), hp + P(150, 170, 50), hp + P(230, 200, 80)], [46, 32, 10], BOX, "it put its head out", 8, 40)
    for e in (-1, 1): tube(w, [hp + P(-70, 14 * e, -40), hp + P(-210, -60 + 52 * e, -80), hp + P(-350, -130 + 72 * e, -100)], [48, 32, 10], BOX, "it had got a beak full of teeth", 9, 42, lambda t, k: BOX); [fill(w, hp + P(-110 - 46 * m, -22 - 20 * m + (12 + 8 * m) * e, -112), P(0, 0, -1), P(0, -e, 0), (17, 12, 34), W.BLUE, "it had got a beak full of teeth", 446, 1130) for m in range(5)]; ball(hp + P(-34 + 40 * e, 52, -84), 24, SEATS, "two little red eyes", 15, 12, lambda q: W.BLUE if q[2] < -0.7 else SEATS)
    c0 = P(280, -720, -430)                                                   # and they brought a big box in, and it was a packing case
    for f_, u_, r_ in ((P(0, 0, -1), UP, X), (P(-1, 0, 0), UP, Z), (P(1, 0, 0), UP, Z), (P(0, 0, 1), UP, X)): [fill(w, c0 + f_ * 190 + r_ * (92 * (i - 1.5)) + u_ * (76 * (m - 1.5) + 0), f_, r_, (70, 26, 86), W.BLUE if i in (0, 3) and m % 2 else SEATS if m == 1 and i in (1, 2) else BOX, "it was a packing case", 446, 1130) for i in range(4) for m in range(4)]
    [fill(w, c0 + P(290 + 70 * i, 40 + 60 * i, 40 * 0 + 86 * v), P(-0.7, 0.7, 0), P(0.7, 0.7, 0), (82, 24, 86), W.BLUE if (i + v) % 3 == 0 else BOX, "he took the lid off", 446, 1130) for i in range(4) for v in (-1, 0, 1)]
    ch = P(-120, -860, -620); man(w, ch, UP, W.unit(P(0.4, 0.5, -0.8)), SEATS, 2.6, ((0.9, 2.5), (1.1, 1.7)), 0.2, part="he had got a beard"); [fill(w, ch + P(30 + 22 * x, 420 - 34 * m, -66 - 12 * m), P(0.3, 0.1, -1), UP, (22, 13, 36), W.BLUE if (x + m) % 3 == 0 else BEAST, "he had got a beard", 446, 1130) for m in range(4) for x in range(-2 + m // 2, 3 - m // 2)]
    dk = P(-480, -700, -640); man(w, dk + UP * 190, W.unit(P(0.2, -1, 0)), P(0, 0, -1), SEATS, 1.8, ((1.0, 0.4), (1.0, 0.8)), 1.0, part="he fell in the orchestra"); tube(w, [P(-560, -830, -560), P(-560, -720, -560)], [96, 104], BOX, "he fell in the orchestra", 13, 40, lambda t, k: W.BLUE if t > 0.7 else BOX)
    wn = P(250, 1020, 60)
    for x in range(-12, 13): [fill(w, P(x * 92, -878, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else SEATS if (x + z) % 2 else BEAST, "somebody shouted, prove it", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -878, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "two little red eyes", "it had got a beak full of teeth", "it put its head out", "he had got a beard", "he fell in the orchestra", "he took the lid off", "it was a packing case", "it opened its wings", "it went round and round the hall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hall": eye([0, 100, -2000], [0, 0, 0], 78),
    "head": eye([-420, 560, -1550], [-80, 260, -120], 66),
    "box": eye([520, -260, -1600], [60, -220, 0], 74),
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Theatre", "cytoplasm": ("Ticket", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Time", 4), ("Tiger", "Mass", 2), ("Rhamphorhynchus", "Space", 4), ("SugarGlider", "Space", 3), ("Owlfly", "Charge", 4))]
HIVES = []
