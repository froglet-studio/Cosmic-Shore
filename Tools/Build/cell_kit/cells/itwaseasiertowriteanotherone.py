"""It is under the bed, and it is warm in here.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwaseasiertowriteanotherone"
SEED = 3846
NAME = "It Was Cold So He Wrote Another One and Did Not Get Up"
DESCRIPTION = "It is a bed and there is somebody in it, and there is a bit of paper on the floor. Rossini. He was a young man and he did three or four operas in a year, and he did them all at the last minute, and he did them in bed. And it was winter, and he had not got any money for a fire. And he had just done a song for two people, and it was nearly finished, and it went. It slid off the blanket, and it went under. And he put his arm down. And he could not reach it. And he looked at the floor, and it was a very cold floor. And he thought about it. And he got another bit of paper and he started again. But he could not remember how it went, so he did a different one. And his friend came in, with a big coat on, and he said can you get that for me. And his friend got down there with a stick. And they sang them both. And they were both good, so he put the other bit in and he made it a song for three. He did the one about the barber in thirteen days, and he said that he did not shave. When he was thirty seven he stopped. He had got enough. And he had forty years off, and he had his dinner, and they called a steak after him."
SUBJECT = "rossini composing in bed, dropping a duet and writing another rather than getting up, barber of seville, tournedos rossini"
ORIGIN = {
    "maker": "a man who wrote operas in bed",
    "today": "it has gone under and it is a very cold floor",
    "needs": "somebody with a stick",
}
CAP, QUILT, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # he has got his night cap on, and he is not getting up
    tl = W.unit(P(0.34, 1, -0.12)); a0 = W.unit(np.cross(tl, Z)); b0 = np.cross(a0, tl)
    for m in range(3): R = 456 + 12 * (m == 1); k = 40; [fill(w, d * R * 0.93 + tl * (150 + 58 * m), d, W.unit(-a0 * math.sin(a) + b0 * math.cos(a)), (54, 30, math.tau * R * 0.93 / k * 0.92), W.BLUE if n % 2 else CAP, "he had his night cap on", 446, 1130) for n in range(k) for a in [math.tau * n / k] for d in [a0 * math.cos(a) + b0 * math.sin(a)]]
    pts = [tl * 330, tl * 480 + X * 10, tl * 610 + X * 60, tl * 700 + X * 170, tl * 700 + X * 320, tl * 600 + X * 450, tl * 420 + X * 540, tl * 250 + X * 560]; tube(w, pts, [408, 340, 262, 190, 140, 98, 62, 34], CAP, "he had his night cap on", 26, 62, lambda t, k: W.BLUE if int(t * 15) % 3 == 2 else CAP, th=11)
    ball(tl * 190 + X * 570, P(76, 76, 76), W.BLUE, "he had his night cap on", 34, 15)
    # the pillow, and the top of the bed
    for e in (-1, 1):
        for r in range(6):
            for i in range(8): u, v = (i - 3.5) / 4, (r - 2.5) / 3; q = P(e * 330 + u * 330, -120 + v * 270, 540 - 90 * (1 - u * u) * (1 - v * v)); (fill(w, q, W.unit(P(0.5 * u, 0.5 * v, -1)), X, (84, 13, 78), W.BLUE if r in (0, 5) or i in (0, 7) else ROOM, "it was warm in there", 446, 1130) if 470 < np.linalg.norm(q) < 1090 else None)
    for i in range(17):
        x = -760 + 95 * i; top = 330 + 250 * math.cos(x / 760 * 1.4) ** 2; [fill(w, P(x, y, 640), -Z, UP, (88, 14, 80), W.BLUE if y + 86 > top else QUILT if (i // 2) % 2 else ROOM, "it was a big bed", 446, 1130) for y in range(-420, int(top), 86) if np.linalg.norm(P(x, y, 640)) < 1090]
    for e in (-1, 1): tube(w, [P(e * 800, -560, 560), P(e * 800, 0, 560), P(e * 800, 420, 560)], [40, 34, 38], QUILT, "it was a big bed", 7, 58) ; ball(P(e * 800, 480, 520), P(58, 58, 58), W.BLUE, "it was a big bed", 32, 13)
    # the blanket comes up to his chin, and it is all squares
    for r in range(13):
        for i in range(17):
            u = (i - 8) / 8; x = 700 * u; v = r / 12
            if v < 0.66: z = 420 - 1050 * v / 0.66 * 0.92; hump = 170 * math.exp(-(x / 330) ** 2) * math.exp(-((z + 100) / 420) ** 2); y = -560 + hump * 0.9 + 14 * math.sin(i * 1.7 + r); n = W.unit(P(0.7 * (x / 330) * math.exp(-(x / 330) ** 2), 1, 0.25 * (z + 100) / 420)); al = Z
            else: w_ = (v - 0.66) / 0.34; z = -556 - 26 * math.sin(i * 1.4) * w_; y = -575 - 130 * w_; n = W.unit(P(0.2 * math.cos(i * 1.4), 0.1, -1)); al = UP
            q = P(x, y, z)
            if np.linalg.norm(q) < 455 or np.linalg.norm(q) > 1110: continue
            fill(w, q, n, al, (82, 12, 74 if v < 0.66 else 68), W.BLUE if (i + 2 * r) % 5 == 0 else QUILT if (i // 2 + r // 2) % 2 else CAP, "he was in bed", 446, 1130)
    # there is his arm, and there is the page
    tube(w, [P(-430, -520, -480), P(-520, -570, -600), P(-560, -680, -640), P(-540, -770, -610)], [48, 44, 36, 30], QUILT, "he could not reach it", 8, 42, lambda t, k: W.BLUE if t > 0.4 and t < 0.52 else QUILT); [rod(P(-540, -770, -610) + P(-24 + 16 * i, 0, 0), P(-552 + 24 * i, -826, -590), 14, W.BLUE, "he could not reach it", 28) for i in range(4)]
    def page(c, n, al, k, part):
        n = W.unit(n); al = W.unit(al - n * (al @ n)); s_ = np.cross(n, al)
        [fill(w, c + s_ * 34 * k * i + al * 44 * k * (j_ - 1), n, al, (32 * k, 8, 41 * k), W.BLUE, part, 446, 1130) for i in (-1, 0, 1) for j_ in range(3)]; [fill(w, c + n * 14 + s_ * 28 * k * (i - 1) + al * (-34 + 34 * i) * k * 0.9, n, s_, (12 * k, 9, 17 * k), CAP, part, 446, 1130) for i in range(3)]
    page(P(-250, -826, -600), P(0.1, 1, -0.2), P(0.5, 0, 1), 1.15, "it went under")
    for i, (c, n, al) in enumerate(((P(640, 160, -560), P(0.3, 0.3, -1), P(0.4, 1, 0)), (P(-700, 260, -440), P(-0.3, 0.2, -1), P(-0.5, 1, 0)), (P(-560, 620, -300), P(-0.2, -0.4, -1), P(0.2, 1, 0)), (P(780, -160, -380), P(0.6, 0.2, -1), P(-0.3, 1, 0)))): page(c, n, al, 1.25, "he did a different one")
    # his friend came in with a big coat on, and it was a very cold floor
    for r in range(7):
        for i in range(15): x = -700 + 100 * i; z = -720 + 100 * r; q = P(x, -865, z); (fill(w, q, UP, X, (94, 9, 94), W.BLUE if (i * 3 + r) % 7 == 0 else ROOM, "it was a very cold floor", 446, 1130) if np.linalg.norm(q) < 1130 else None)
    c = P(390, -838, -600); f = W.unit(P(-1, 0, -0.1)); man(w, c, W.unit(P(-0.9, 0.42, 0)), W.unit(P(-0.4, -0.9, -0.2)), ROOM, 1.35, ((1.0, 2.7), (0.6, 1.6)), 0.5, part="can you get that for me"); hd(c + W.unit(P(-0.9, 0.42, 0)) * 265, 38, W.unit(P(-1, 0, -0.3)), W.BLUE, CAP, "can you get that for me", False); rod(P(70, -780, -620), P(-150, -812, -610), 14, CAP, "can you get that for me", 46)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had his night cap on", "he could not reach it", "it went under", "can you get that for me", "he did a different one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "rossini": eye([0, 100, -1950], [0, 20, 0], 64),
    "page": eye([-200, -420, -1750], [-120, -760, -500], 42),
    "bed": eye([1100, 500, -1300], [0, -150, 0], 56),
}
PARTS = {"nucleus": "Druse", "membrane": "Icicles", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Time", 2), ("Narwhal", "Charge", 2), ("YetiCrab", "Mass", 4), ("Owl", "Space", 2), ("Elasmotherium", "Charge", 2))]
HIVES = []
