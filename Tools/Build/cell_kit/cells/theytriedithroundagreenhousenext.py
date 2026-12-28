"""It was going to be wallpaper, and it is all bumps.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytriedithroundagreenhousenext"
SEED = 3806
NAME = "They Thought That People Would Like It on the Wall"
DESCRIPTION = "There were two men in a garage in New Jersey. And they had thought of some wallpaper. And it was going to be modern, and you could wipe it, and it was plastic. And they got two shower curtains, and they stuck them together, with a hot roller. And it had gone wrong. It had got air in it, in little lumps, in rows. And they looked at it. And one of them said, it is sort of three dimensions. And they put it up in the hall. And nobody liked it. People leaned on it. And you could hear them, all along the wall, on the way to the lavatory. So then they said that it was for greenhouses, to keep the tomatoes warm. And nobody wanted it for that. And it was three years, and they had got a machine as big as a bus, and it only made this, and there was a mile of it, out in the yard. And there was a company, and they were sending out a computer, and it was as big as four fridges, and it was all glass inside, and they had been packing it in newspaper. And somebody said, what about those two with the wallpaper. And it came, and they undid it, and there was not a crack in it. And they were rich. And that was not the thing, though. The thing was that there was a boy, and he had got the piece that was left over. And he was only holding it. And he pressed one. And he looked up. And he did another one. And his mother said, do not do them all at once. And he had already twisted it."
SUBJECT = "Alfred Fielding and Marc Chavannes' textured wallpaper of 1957 that became bubble wrap."
ORIGIN = {
    "maker": "two men in a garage in New Jersey",
    "today": "there is one left, it is up in the corner",
    "needs": "something to pack",
}
MEN, COMPUTER, WRAP = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it was wallpaper, and it had got air in it, in little lumps in rows, and you are in the roll
    for m in range(11):
        y = -540 + 118 * m
        for n in range(25):
            a = math.radians(-46 + 272 * (n + 0.5 * (m % 2)) / 24.5); o = P(math.cos(a), 0, math.sin(a)); R = 850 - 90 * ((n + 0.5 * (m % 2)) / 24.5) ** 2; c = o * R + UP * y
            if np.linalg.norm(c) > 1020: continue
            pop = (n * 7 + m * 11) % 9 == 0; t = P(-math.sin(a), 0, math.cos(a)); fill(w, c + o * 16, -o, UP, (math.radians(272 / 24.5) * R * 0.86, 7, 112), MEN if (n + m) % 6 == 0 else WRAP, "it had got air in it in little lumps in rows", 446, 1130)
            if pop: [fill(w, c - o * 12 + (t * math.cos(v) + UP * math.sin(v)) * 30, W.unit(-o + (t * math.cos(v) + UP * math.sin(v)) * 0.4), t * math.cos(v) + UP * math.sin(v), (14, 9, 40), W.BLUE, "he pressed one", 446, 1130) for v in np.linspace(0, math.tau, 5, endpoint=False)]
            else: [fill(w, c - o * (10 + 26 * j_), -o if j_ == 1 else W.unit(-o * 0.6), t, ((74, 44)[j_], 22, (74, 44)[j_]), W.BLUE if j_ else WRAP, "it had got air in it in little lumps in rows", 446, 1130) for j_ in range(2)]
    # they stuck them together with a hot roller, and it had gone wrong
    rl = P(0, -560, -560); 
    for i in range(-5, 6):
        for n in range(13): v = math.tau * (n + 0.5 * (i % 2)) / 13; fill(w, P(82 * i, -640 + 92 * math.sin(v), -640 + 92 * math.cos(v)), P(0, math.sin(v), math.cos(v)), X, (math.tau * 92 / 13 * 0.9, 13, 77), W.BLUE if (n + i) % 6 == 0 else COMPUTER, "they stuck them together with a hot roller", 446, 1130)
    for i in range(-5, 6):
        for j_ in range(5): q = P(82 * i, -760 - 6 * j_, -760 + 88 * j_); fill(w, q, UP, X, (82, 10, 77), WRAP, "they stuck them together with a hot roller", 446, 1130); (ball(q + UP * 20, P(28, 22, 28), W.BLUE if (i + j_) % 2 else WRAP, "they stuck them together with a hot roller", 17, 9, None, lambda q_: q_[1] > -0.2) if j_ > 1 and np.linalg.norm(q) < 1080 else None)
    for e in (-1, 1): tube(w, [P(470 * e, -640, -640), P(540 * e, -640, -640)], [30, 30], MEN, "they stuck them together with a hot roller", 7, 34); disc(P(556 * e, -640, -640), X * e, 74, COMPUTER, "they stuck them together with a hot roller", 28, 14, lambda t: W.BLUE if t < 0.4 else COMPUTER)
    for e, C_ in ((-1, MEN), (1, MEN)): b = P(640 * e, -860, -500); g = W.unit(P(-0.75 * e, 0, -0.6)); man(w, b, UP, g, C_, 1.65, ((1.2, 1.5), (1.1, 1.6 if e < 0 else 2.6)), 0.4, part="there were two men in a garage"); h = b + UP * 323; hd(h, 52, g, W.BLUE, COMPUTER, "there were two men in a garage"); [fill(w, h + g * 54 + np.cross(UP, g) * 20 * z + UP * 8, g, UP, (30, 10, 24), COMPUTER, "there were two men in a garage", 446, 1130) for z in (-1, 1)]; [fill(w, b + g * 62 + UP * (290 - 32 * m), g, UP, (20 + 4 * m, 13, 29), W.BLUE, "there were two men in a garage", 446, 1130) for m in range(4)]
    # there was a company, and they were sending out a computer, as big as four fridges
    for c in (P(-560, 90, 480), P(560, 90, 480)):
        for d_, e_ in ((-Z, X), (X, Z), (-X, Z)): [fill(w, c + d_ * 120 + e_ * 60 * z + UP * (-330 + 84 * m), d_, UP, (110, 11, 79), W.BLUE if m == 5 or (m + z) % 4 == 0 else COMPUTER, "they were sending out a computer and it was all glass inside", 446, 1130) for z in (-1, 1) for m in range(8) if np.linalg.norm(c + UP * (-330 + 84 * m)) > 470]
        [disc(c - Z * 138 + P(58 * z, 210, 0), -Z, 44, MEN, "they were sending out a computer and it was all glass inside", 20, 11, lambda t: W.BLUE if t < 0.5 else MEN) for z in (-1, 1)]; [ball(c - Z * 136 + P(-80 + 32 * i, 60 - 40 * j_, 0), 8, (W.BLUE, WRAP)[(i + j_) % 2], "they were sending out a computer and it was all glass inside", 8, 8) for i in range(6) for j_ in range(3)]
    # there was a boy, and he had got the piece that was left over, and he pressed one
    b = P(-40, -520, -560); b = P(-230, -1010, -400) if False else P(0, -505, -590); g = P(0, 0, -1); [fill(w, b + P(62 * i, -16, 62 * j_), UP, X, (58, 14, 58), MEN if (i + j_) % 2 else W.BLUE, "he had got the piece that was left over", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0)]; sit(w, b + UP * 30, g, MEN, 1.35, ((1.0, 1.5), (1.0, 1.5)), "he had got the piece that was left over"); h = b + UP * 195; hd(h, 44, W.unit(g - UP * 0.15), W.BLUE, COMPUTER, "he had got the piece that was left over"); q = b + g * 136 + UP * 96; [(fill(w, q + P(44 * i, 44 * j_, 6 * abs(i)), W.unit(P(0.15 * i, 0.25, -1)), X, (41, 9, 41), WRAP, "he had got the piece that was left over", 446, 1130), ball(q + P(44 * i, 44 * j_, -14), 15, W.BLUE if (i, j_) != (1, 0) else COMPUTER, "he pressed one", 12, 9)) for i in range(-2, 3) for j_ in (-1, 0, 1)]
    for r in range(5): R = 380 + 118 * r; k = round(math.tau * R / 118); [fill(w, P(math.cos(a) * R, -870 if math.sin(a) < 0.1 else -640, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (112, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 5 == 0 else COMPUTER if r % 2 else MEN, "they were rich", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 870 if math.sin(a) < 0.1 else 640) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got the piece that was left over", "he pressed one", "there were two men in a garage", "they stuck them together with a hot roller")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([50, -250, -1650], [0, -420, -620], 40),
    "roller": eye([-400, -450, -1700], [-120, -680, -620], 50),
    "wall": eye([-300, 500, -1500], [100, 150, 600], 70),
}
PARTS = {"nucleus": "Gears", "membrane": "Gaslights", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.32},
    {"species": "DesertRose", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Space", 2), ("Orycteropus", "Charge", 4), ("Moloch", "Mass", 2), ("Vulture", "Time", 2), ("Myrmecocystus", "Time", 4))]
HIVES = []
