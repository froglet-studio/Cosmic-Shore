"""It is a staircase, and it goes up by itself, and a man has got some brandy.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aladysaidthatshewouldwalkthankyou"
SEED = 3767
NAME = "They Gave You a Drink at the Top for Being So Brave"
DESCRIPTION = "There was a shop, and it was a very grand one, and they had put in a new sort of stairs. And you did not have to do anything. You stood on it. And it was a long bit of leather, and it was going up, and there was a wooden rail with silver on it. And everybody stood at the bottom. And nobody wanted to be first. And there was a man in a tall hat, and he put his foot on, and he took it off, and he said that he had only been looking at it. And then a lady went, and she shut her eyes. And she went up, and she got smaller, and all the people underneath went, oh. And at the top there was a man in a white coat, and he had a tray. And it had brandy on it, and it had smelling salts on it, and that was for people who had come over funny. And they thought that it would be one or two. And everybody had come over funny. And there was a colonel, and he had come over funny four times, and it was not half past eleven. And he went down by the ordinary stairs, and he held on to the wall, and he got in the queue. And there was a boy who could go up it backwards. And there was a dog, and it sat down, and it went up like that, looking about. And a lady said that it was against nature. And she got off at the top, and she looked at the tray. And she said, well, perhaps just the one."
SUBJECT = "England's first moving staircase, installed at Harrods in Knightsbridge in November 1898, with brandy and smelling salts offered at the top."
ORIGIN = {
    "maker": "a shop that wanted people to go upstairs",
    "today": "a lady has shut her eyes and got on",
    "needs": "a bit more brandy, the colonel is back",
}
STAIRS, PEOPLE, SHOP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # it was a long bit of leather and it was going up, and it goes round from the front of the shop to the top
    def at(u, dr=0.0, up=0.0): a = math.radians(-146 + 172 * u); return P(math.cos(a) * (650 + dr), -640 + 1010 * u + up, math.sin(a) * (650 + dr)), P(math.cos(a), 0, math.sin(a)), W.unit(P(-math.sin(a) * 1951, 1010, math.cos(a) * 1951))
    N = 38
    for n in range(N):
        q, o, d = at((n + 0.5) / N); fl = W.unit(np.cross(d, o)); fl = fl if fl[1] > 0 else -fl; [fill(w, q + o * 66 * j_, fl, d, (62, 13, 52), W.BLUE if n % 4 == 0 else STAIRS, "a long bit of leather and it was going up", 446, 1130) for j_ in (-1, 0, 1)]
        for e in (-1, 1): fill(w, q + o * 118 * e + UP * 52, o * e, d, (92, 8, 52), SHOP if n % 5 else W.BLUE, "a wooden rail with silver on it", 446, 1130); fill(w, q + o * 118 * e + UP * 112, UP, d, (26, 16, 52), STAIRS, "a wooden rail with silver on it", 446, 1130)
        fill(w, q - fl * 46, -fl, d, (150, 8, 50), SHOP, "a wooden rail with silver on it", 446, 1130) if n % 2 else None
    # everybody came over funny, and there was a dog who sat down
    for i, u in enumerate((0.07, 0.2, 0.31, 0.44, 0.56, 0.68, 0.8, 0.91)):
        q, o, d = at(u); b = q + UP * 16 + o * (30 if i % 2 else -30); g = W.unit(P(d[0], 0, d[2])); C_ = (PEOPLE, PEOPLE, SHOP)[i % 3]
        if i == 3: ball(b + UP * 50, P(40, 52, 40), W.BLUE, "there was a dog and it sat down", 26, 9); ball(b + UP * 122 + g * 22, P(30, 28, 32), PEOPLE, "there was a dog and it sat down", 16, 8); [fill(w, b + UP * 124 + np.cross(UP, g) * 30 * e, np.cross(UP, g), UP, (22, 9, 48), STAIRS, "there was a dog and it sat down", 446, 1130) for e in (-1, 1)]; continue
        man(w, b, UP, g, C_, 1.05, ((0.9, 1.5), (0.8, 2.4 if i == 1 else 1.2)), 0.0, part="she shut her eyes and she went up"); h = b + UP * 206; hd(h, 36, g, W.BLUE, C_, "she shut her eyes and she went up"); disc(h + UP * 32, UP, 58 if i % 2 else 48, STAIRS if C_ is SHOP else SHOP, "she shut her eyes and she went up", 28, 9); (tube(w, [h + UP * 40, h + UP * 92], [32, 34], PEOPLE if C_ is SHOP else SHOP, "she shut her eyes and she went up", 7, 30) if i % 2 == 0 else ball(h + UP * 48, P(26, 18, 26), W.BLUE, "she shut her eyes and she went up", 12, 8))
    # at the top there was a man in a white coat, and he had a tray
    q, o, d = at(1.0); T = q + W.unit(P(d[0], 0, d[2])) * 60; disc(T, UP, 170, SHOP, "a man in a white coat and he had a tray", 58, 12, lambda t: W.BLUE if t > 0.85 else SHOP); g = W.unit(-o - Z * 0.6); b = T + UP * 14; man(w, b, UP, g, W.BLUE, 1.5, ((1.4, 1.5), (0.4, 0.5)), 0.0, part="a man in a white coat and he had a tray"); hd(b + UP * 294, 48, g, PEOPLE, STAIRS, "a man in a white coat and he had a tray"); tr = b + g * 124 + UP * 190; disc(tr, UP, 82, STAIRS, "a man in a white coat and he had a tray", 30, 10); [tube(w, [tr + P(math.cos(v) * 44, 10, math.sin(v) * 44), tr + P(math.cos(v) * 44, 34, math.sin(v) * 44), tr + P(math.cos(v) * 44, 66, math.sin(v) * 44)], [15, 6, 20], PEOPLE, "a man in a white coat and he had a tray", 6, 26) for v in np.linspace(0, math.tau, 5, endpoint=False)]
    # it was a very grand shop: the floor, and everybody at the bottom, and nobody wanted to be first
    for r in range(6): R = 420 + 104 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -690, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (96, 7, math.tau * R / k * 0.92), W.BLUE if (n + r) % 2 else SHOP, "a shop and it was a very grand one", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 690) < 1105]
    for n, (x, z, C_) in enumerate(((-330, -740, PEOPLE), (-180, -640, SHOP), (-60, -780, PEOPLE), (90, -660, STAIRS), (230, -760, PEOPLE), (380, -640, SHOP))): b = P(x, -680, z); g = W.unit(P(-0.7, 0, 0.5 - 0.2 * (n % 3))); man(w, b, UP, g, C_, 1.05 + 0.1 * (n % 2), ((0.6, 0.8), (0.9, 1.6 if n % 2 else 0.7)), 0.0, part="everybody stood at the bottom"); h = b + UP * 206 * (1 + 0.1 * (n % 2)); hd(h, 37, g, W.BLUE, C_, "everybody stood at the bottom"); disc(h + UP * 32, UP, 60, STAIRS if C_ is not STAIRS else PEOPLE, "everybody stood at the bottom", 28, 9)
    # and hats on stands and big lamps
    for n in range(7): a = math.radians(40 + 25 * n); q = P(math.cos(a) * 860, -676, math.sin(a) * 860); rod(q, q + UP * (150 + 60 * (n % 3)), 12, STAIRS, "a shop and it was a very grand one", 50); t = q + UP * (170 + 60 * (n % 3)); disc(t, UP, 74, PEOPLE if n % 2 else SHOP, "a shop and it was a very grand one", 30, 10); ball(t + UP * 26, P(44, 36, 44), PEOPLE if n % 2 else SHOP, "a shop and it was a very grand one", 20, 9)
    for x, z in ((-430, 200), (0, 480), (-120, -420)): q = P(x, 760, z); rod(q + UP * 40, q + UP * 160, 10, STAIRS, "a shop and it was a very grand one", 50); [fill(w, q + P(math.cos(v), 0, math.sin(v)) * R - UP * (R * 0.2), P(math.cos(v), 0.6, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (26, 11, math.tau * R / 14 * 0.88), STAIRS if n % 2 else W.BLUE, "a shop and it was a very grand one", 446, 1130) for R in (70, 126) for n, v in enumerate(np.linspace(0, math.tau, 14, endpoint=False))]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she shut her eyes and she went up", "a man in a white coat and he had a tray", "everybody stood at the bottom", "there was a dog and it sat down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottom": eye([-150, -300, -1800], [-50, -520, -640], 52),
    "tray": eye([150, 500, -1500], [560, 460, 280], 50),
    "going": eye([1700, 0, -900], [450, -200, -300], 52),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Chandeliers", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pteridophora", "Time", 4), ("Beaver", "Mass", 2), ("Shoebill", "Charge", 4), ("Apalone", "Space", 4), ("Anhinga", "Charge", 4))]
HIVES = []
