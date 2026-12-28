"""It is a parrot and it has been asked to leave.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasaverygreatmanandtheyhadcomefromeverywhere"
SEED = 3699
NAME = "It Had Learned All of Them From Him and It Did Them All"
DESCRIPTION = "He had been the president, and before that he had been a soldier, and he had been cross for most of it. And he had bought a parrot, and it was for his wife. And she had died, and so it was only him and the parrot. And it used to sit there and listen to him while he read the paper. And it lived a very long time, they do. And then he was old, and he was in bed. And then there was the funeral. And they had come from everywhere, and there were three thousand, and they were all in black, and they were all up the drive and they were in the garden. And there was a minister, and he was on the porch, and he had got a very soft voice. And it was the quiet bit. And everybody had got their heads down. And then somebody said a word. And they all thought, who said that. And it was quite a bad one. And it said another one, and it was worse. And it was coming from the cage. And it had got started. And it did all the ones about the bank, and it did the ones about the senate, and it did the one for when you shut your finger in a drawer. And there were people there who had been in the navy and they had not heard some of them. And the minister looked at his book. And somebody had to pick up the cage and walk all the way out with it, past everybody, and it was still going. And there was an old soldier at the back, and he was crying, and he said, that is him, that is him to the life."
SUBJECT = "Andrew Jackson's African grey parrot Poll, removed from the funeral at the Hermitage in June 1845 for swearing."
ORIGIN = {
    "maker": "a very cross man, for years and years",
    "today": "it has just got started",
    "needs": "the one for when you shut your finger in a drawer",
}
MOURNERS, PARROT, CAGE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is all round the core, and the little door is open
    K = 24
    for n in range(K):
        q = math.tau * n / K + 0.13; o = P(math.cos(q), 0, math.sin(q)); door = 0.955 < -o[2]
        pr = [(-500, 600), (-380, 640), (-230, 655), (-80, 655), (70, 655), (220, 645), (360, 600), (480, 510), (580, 380), (660, 220), (700, 60)]
        for m in range(len(pr) - 1):
            (y0, r0), (y1, r1) = pr[m], pr[m + 1]; a, b = o * r0 + UP * y0, o * r1 + UP * y1; d = W.unit(b - a); nn = W.unit(o - UP * (o @ d) if False else np.cross(np.cross(d, o), d))
            if door and m in (1, 2, 3, 4): continue
            if m > 7 and n % 2: continue
            fill(w, (a + b) / 2, nn, d, (22, 22, np.linalg.norm(b - a) * 0.90), W.BLUE if n % 4 == 0 else CAGE, "it was coming from the cage", 446, 1130)
    for y, R in ((-520, 610), (-80, 676), (366, 620)): k = round(math.tau * R / 78); [fill(w, P(math.cos(q) * R, y, math.sin(q) * R), P(math.cos(q), 0, math.sin(q)), UP, (math.tau * R / k * 0.92, 18, 34), W.BLUE if z_ % 5 == 0 else CAGE, "it was coming from the cage", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k] if not (y == -80 and -math.sin(q) > 0.955)]
    for r in range(3): R = 500 + 80 * r - 60; k = round(math.tau * R / 90); [fill(w, P(math.cos(q) * R, -560, math.sin(q) * R), UP, P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 13, 75), W.BLUE if (z_ + r) % 4 == 0 else CAGE if z_ % 2 else MOURNERS, "it was coming from the cage", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k]]
    # it was whistling, and it was his: the starling is on the top, and it has got its beak open, and it is all over little spots
    c = P(20, 830, -130); f = W.unit(P(-0.72, 0.42, -0.55)); up = W.unit(UP - f * (UP @ f)); sd = np.cross(up, f)
    tube(w, [c - f * 170 - up * 60, c - f * 60, c + f * 50 + up * 14, c + f * 140 + up * 40], [34, 98, 104, 64], PARROT, "and it did all the ones about the bank", 13, 40, lambda t, k: W.BLUE if (k * 5) % 7 == 2 else PARROT); h = c + f * 178 + up * 74; ball(h, 66, PARROT, "it had learned all of them from him", 26, 14); [ball(h + f * 34 + sd * 50 * e + up * 16, 17, W.BLUE, "it had learned all of them from him", 15, 9) for e in (-1, 1)]; tube(w, [h + f * 60 + up * 24, h + f * 124 + up * 18, h + f * 140 - up * 40, h + f * 112 - up * 78], [34, 30, 20, 9], CAGE, "it had learned all of them from him", 7, 26); tube(w, [h + f * 52 - up * 40, h + f * 84 - up * 88], [22, 12], CAGE, "it had learned all of them from him", 6, 24); [fill(w, c - f * (200 + 52 * m) - up * (74 + 14 * m) + sd * 30 * e, up, f, (48 - 3 * m, 13, 60), W.BLUE if m == 1 else PARROT, "and it did all the ones about the bank", 446, 1130) for m in range(3) for e in (-1, 1) if np.linalg.norm(c - f * (200 + 52 * m) - up * 74) < 1100]
    for e in (-1, 1): [fill(w, c + sd * (108 + 4 * m) * e - f * (10 + 44 * m) + up * (18 - 16 * m), W.unit(sd * e + up * 0.3), W.unit(-f - up * 0.25), (88 - 13 * m, 13, 60), W.BLUE if m == 1 else PARROT, "and it did all the ones about the bank", 446, 1130) for m in range(4)]
    # they all had to wear black, and there was a procession, and it goes all the way round
    for n in range(26):
        a = math.radians(-90 + 360 * n / 26); o = P(math.cos(a), 0, math.sin(a)); f = P(-o[2], 0, o[0]); b = o * (820 + 14 * (n % 2)) + UP * -640
        if np.linalg.norm(b) > 1100: continue
        if n == 0:
            for i in range(-2, 3): fill(w, b + f * 60 * i + UP * 150, UP, f, (92, 40, 56), W.BLUE if i % 2 else PARROT, "he had been the president and it was his funeral", 446, 1130)
            [rod(b + f * 110 * e + o * 40 * g + UP * 124, b + f * 110 * e + o * 40 * g, 15, CAGE, "he had been the president and it was his funeral", 40, 0) for e in (-1, 1) for g in (-1, 1)]; [ball(b + f * 40 * g + UP * 190, 24, (MOURNERS, CAGE, PARROT)[g + 1], "he had been the president and it was his funeral", 18, 11) for g in (-1, 0, 1)]; continue
        for m in range(4): Rr = 64 - 8 * m; [fill(w, b + UP * (24 + 46 * m) + P(math.cos(q), 0, math.sin(q)) * Rr, W.unit(P(math.cos(q), 0.2, math.sin(q))), UP, (math.tau * Rr / 7 * 0.92, 12, 44), W.BLUE if m == 3 and z_ % 2 else MOURNERS, "they had come from everywhere and they were all in black", 446, 1130) for z_ in range(7) for q in [math.tau * z_ / 7]]
        hh = b + UP * 234; ball(hh, 38, W.BLUE, "they had come from everywhere and they were all in black", 21, 12, lambda q, f=f: MOURNERS if q @ f < 0.0 else W.BLUE); [fill(w, hh + UP * (44 + 32 * m) + P(math.cos(q), 0, math.sin(q)) * (26 if m else 50), P(math.cos(q), 0.0, math.sin(q)) if m else UP, UP if m else P(math.cos(q), 0, math.sin(q)), (24, 12, 30), MOURNERS, "they had come from everywhere and they were all in black", 446, 1130) for m in range(3) for q in [math.tau * z_ / 6 for z_ in range(6)]]; tb = b + UP * 150 + f * 84; rod(tb - UP * 20, tb + UP * 60, 11, W.BLUE, "and it was the quiet bit", 36, 0); fill(w, tb + UP * 84, f, UP, (15, 13, 28), CAGE, "and it was the quiet bit", 446, 1130)
    for z_ in range(48): q = math.tau * z_ / 48; [(fill(w, P(math.cos(q) * R, -656, math.sin(q) * R), UP, P(math.cos(q), 0, math.sin(q)), (math.tau * R / 48 * 0.92, 13, 82), W.BLUE if (z_ + v) % 6 == 0 else PARROT if (z_ // 2 + v) % 2 else CAGE, "he had been the president and it was his funeral", 446, 1130) if np.linalg.norm(P(R, -656, 0)) < 1090 else None) for v, R in ((0, 770), (1, 858))]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had learned all of them from him", "and it did all the ones about the bank", "he had been the president and it was his funeral", "and it was the quiet bit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cage": eye([0, 160, -2050], [0, 60, 0], 88),
    "bird": eye([-560, 900, -1350], [-60, 640, 0], 58),
    "funeral": eye([300, -260, -1700], [0, -560, -200], 62),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Tracery", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zeus", "Space", 4), ("Wisp", "Time", 4), ("Chauliodus", "Charge", 4), ("Acherontia", "Mass", 4), ("Owl", "Space", 2))]
HIVES = []
