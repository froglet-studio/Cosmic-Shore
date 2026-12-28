"""Good evening. Do sit down. Do not put your elbows on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheputthelampsinthetableclothandtheyhadsoup"
SEED = 4000
NAME = "The Tablecloth Was Electric and Somebody Spilt the Gravy"
DESCRIPTION = "It is a dinner party and all of the lights are stuck in the tablecloth. And it was a very big house, and they had just had the electric put in, and it was made by the river, with a wheel. And there was no wires on the table. And that was because there was a special cloth, and it was electric underneath, all of it. And you had a little lamp with two pins on the bottom, and you just stuck it in, anywhere you liked, and it went on. And you could move it next to the salt. And everybody said, oh. And then a footman was reaching over, and he had a spoon, it was a metal one. And he jumped. And there was a splash of gravy, and it went fizz. And all the lights went out in the whole house. And everybody sat in the dark, and nobody said anything, they could hear it dripping. And he had a policy after that and it was candles."
SUBJECT = "Electric tablecloth with pin lamps, late Victorian country house hydroelectric dining, silver candle lamps, short circuit"
ORIGIN = {
    "maker": "a lady at a very big dinner, she has got gravy on her",
    "today": "do not anybody move, and do not touch the salt",
    "needs": "a candle, just an ordinary one",
}
GUEST, CLOTH, LAMP = W.TEAMS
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
    # that is the table and it is ever so big, and the core is the thing in the middle, and the cloth is electric
    PT_ = "you could stick a lamp in it anywhere and it went on"; FY = -840; TY = -470
    for r in range(8):
        R = 210 + 84 * r; k = round(math.tau * R / 90)
        for n in range(k): a = math.tau * n / k; q = P(math.cos(a) * R, TY, math.sin(a) * R); fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (79, 13, math.tau * R / k * 0.92), W.BLUE if (n + r) % 2 else CLOTH, "that is the tablecloth and it was electric", 446, 1130) if np.linalg.norm(q) > 495 else None
    for n in range(48): a = math.tau * n / 48; [fill(w, P(math.cos(a) * (850 + 14 * math.sin(n * 1.57) * (m + 1)), TY - 50 - 76 * m, math.sin(a) * (850 + 14 * math.sin(n * 1.57) * (m + 1))), W.unit(P(math.cos(a), 0.1, math.sin(a))), UP, (math.tau * 850 / 48 * 0.92, 13, 72), LAMP if m == 2 else W.BLUE if n % 4 == 0 else CLOTH, "that is the tablecloth and it was electric", 446, 1130) for m in range(3)]
    # and those are the lamps, they have got little shades on, and you can move them next to the salt
    for (R, k, s0) in ((560, 11, 0.1), (740, 15, 0.25)):
        for n in range(k):
            a = math.tau * n / k + s0; o = P(math.cos(a) * R, TY, math.sin(a) * R); off = (n + k) % 5 == 0
            [fill(w, o + UP * (34 + 46 * m), P(math.cos(a), 0, math.sin(a)), UP, (17, 17, 42), W.BLUE if m % 2 else CLOTH, PT_, 446, 1130) for m in range(3)]
            for m in range(2): Rm = 58 - 20 * m; [fill(w, o + UP * (170 + 40 * m) + P(math.cos(b), 0, math.sin(b)) * Rm, W.unit(P(math.cos(b), 0.5, math.sin(b))), W.unit(P(-math.cos(b) * 0.5, 1, -math.sin(b) * 0.5)), (math.tau * Rm / 7 * 0.9, 13, 44), W.BLUE if (j_ + m) % 4 == 0 else CLOTH if off else LAMP, PT_, 446, 1130) for j_ in range(7) for b in [math.tau * j_ / 7]]
    # there they all are, and they have got their best things on, and their hair has gone up
    PG = "they all sat ever so still and they did not say anything"
    for i in range(14):
        a = math.radians(-64 + 24.2 * i - 12); c = P(math.cos(a) * 930, FY + 180, math.sin(a) * 930); f = W.unit(P(-math.cos(a), 0, -math.sin(a)))
        if abs(math.cos(a)) < 0.3 and math.sin(a) < 0: continue
        C = (GUEST, LAMP, GUEST)[i % 3]; sit(w, c, f, C, 1.6, ((0.8, 0.4), (0.7, 0.5)), PG); h = c + UP * 196; hd(h, 48, f, W.BLUE, (LAMP, CLOTH, CLOTH)[i % 3], PG, i % 2 == 0); s = P(-f[2], 0, f[0]); [fill(w, h + UP * (74 + 34 * g) + s * 0, f, UP, (22, 13, 50 + 10 * g), LAMP if C is GUEST else GUEST, PG, 446, 1130) for g in range(2)] if i % 2 == 0 else [fill(w, h + (UP + s * e_) * 58, f, W.unit(UP + s * e_), (17, 12, 54), CLOTH, PG, 446, 1130) for e_ in (-0.7, 0, 0.7)]
    # that is the man, he was only passing the gravy, and he has got a metal spoon
    PM = "he had got a metal spoon and he jumped and it was gravy"; c = P(90, -830, -760); f = W.unit(P(-0.35, 0, 0.9)); man(w, c + UP * 60, W.unit(UP - f * 0.1), f, GUEST, 1.95, ((1.0, 1.9), (0.8, 2.1)), 0.8, part=PM); H = c + UP * 60 + W.unit(UP - f * 0.1) * 382; hd(H, 54, W.unit(f + P(-0.6, 0, -0.9)), W.BLUE, W.BLUE, PM, False)
    g0 = P(-330, -330, -650)
    for i in range(34): a = i * W.GOLDEN; t = (i * 0.7549) % 1; d = W.unit(P(math.cos(a) * 0.8, 1.1, math.sin(a) * 0.8)); q = g0 + d * (30 + 190 * t); (ball(q, P(18, 24, 18), LAMP if i % 3 else W.BLUE, PM, 12, 11) if i % 2 else fill(w, q, W.unit(np.cross(d, Z) + P(0, 0.001, 0)), d, (24, 13, 54), LAMP if i % 4 else GUEST, PM, 446, 1130)) if np.linalg.norm(q) > 520 else None
    [fill(w, g0 + P(math.cos(b) * 74, -34, math.sin(b) * 54), W.unit(P(math.cos(b), 0, math.sin(b))), UP, (44, 13, 58), W.BLUE if n % 3 == 0 else GUEST, PM, 446, 1130) for n in range(9) for b in [math.tau * n / 9]]
    # and all the rest of the lights went out, in the whole house, and that is the big one in the ceiling
    PC = "and all of the lights went out in the whole house"
    for (R, y, k) in ((520, 560, 20), (400, 700, 15), (240, 830, 10)): [fill(w, P(math.cos(b) * R, y, math.sin(b) * R), UP, P(-math.sin(b), 0, math.cos(b)), (30, 24, math.tau * R / k * 0.93), CLOTH if n % 3 else W.BLUE, PC, 446, 1130) for n in range(k) for b in [math.tau * n / k]]; [fill(w, P(math.cos(b) * R, y - 56 - 50 * m, math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), W.unit(UP + P(math.cos(b), 0, math.sin(b)) * 0.01), (28 - 6 * m, 14, 46), GUEST if m else W.BLUE, PC, 446, 1130) for n in range(k) for b in [math.tau * n / k] for m in range(2)]; [fill(w, P(math.cos(b) * R, y + 50, math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), UP, (30, 13, 66), LAMP if n % 2 else GUEST, PC, 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    [fill(w, P(0, 760 + 62 * m, 0), Z, UP, (30, 30, 56), CLOTH if m % 2 else W.BLUE, PC, 446, 1130) for m in range(5)]
    for i in range(21):
        for j_ in range(21):
            x, z = (i - 10) * 88, (j_ - 10) * 88; q = P(x, FY - 10, z)
            if np.linalg.norm(q) < 1104: fill(w, q, UP, Z, (83, 12, 83), W.BLUE if (i + j_) % 7 == 0 else LAMP if (i + j_) % 2 else GUEST, "you could hear it dripping on the carpet", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a metal spoon and he jumped and it was gravy", "you could stick a lamp in it anywhere and it went on", "they all sat ever so still and they did not say anything")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "table": eye([0, 350, -1950], [0, 0, 0], 82),
    "gravy": eye([-500, 150, -1750], [-130, -400, -640], 46),
    "guests": eye([950, 100, -1600], [250, -500, -100], 56),
}
PARTS = {"nucleus": "Candles", "membrane": "Chandeliers", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Time", 4), ("Waterscorpion", "Mass", 4), ("Argyroneta", "Space", 4), ("Cygnus", "Charge", 4), ("Dytiscus", "Time", 4))]
HIVES = []
