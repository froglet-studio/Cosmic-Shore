"""It is some lemonade and it has got a handle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadleftitonthestepandhehadgoneinforhistea"
SEED = 3694
NAME = "He Was Eleven and He Did Not Tell Anybody Till Later"
DESCRIPTION = "He was eleven, and he had made himself a drink, and you did it with powder. And he was stirring it, and he had a stick for it. And his mother called him. And he put it down on the step, and he went in, and he had his tea, and then it was dark and he forgot. And it never got cold there. And that night it did. And there was a cat, and she came along the rail, and she looked at it, and she put her nose on it, and she went the other way. And there were stars. And the glass went white. And in the morning he remembered. And he had got his pyjamas on. And it was all hard, and the stick was standing up in the middle all on its own. And he pulled it. And it would not come. And he ran it under the tap, and it went, and it was the whole thing, and it was the shape of the glass, and he was holding it. And the sun came through it. And he licked it. And it stuck to his tongue, and he stood there on the step in his feet with it stuck to his tongue. And he was so happy. And he did not do anything about it for eighteen years. And then he had some children. And they said, can we have one of pop's. And he had wanted to call it after himself. And you can snap it in half if there are two of you."
SUBJECT = "The Popsicle, invented by accident by eleven year old Frank Epperson in 1905 when he left soda powder and water with a stirring stick on the porch overnight."
ORIGIN = {
    "maker": "a cat who had put her nose on it",
    "today": "he has got it stuck to his tongue",
    "needs": "eighteen years, and some children",
}
PORCH, BOY, ICE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it was all hard, and it was the whole thing, and he was holding it: the core is the middle of it, and somebody has had a bite out of the corner
    prof = [(-470, 455), (-380, 500), (-280, 520), (-180, 530), (-80, 535), (20, 535), (120, 535), (220, 535), (320, 535), (420, 520), (510, 470), (590, 385), (655, 270), (700, 140)]
    K = 30
    for r in range(len(prof) - 1):
        (y0, r0), (y1, r1) = prof[r], prof[r + 1]; R = (r0 + r1) / 2; y = (y0 + y1) / 2; sl = (r1 - r0) / (y1 - y0); k = K if R > 300 else 16
        for z_ in range(k):
            q = math.tau * z_ / k; rib = 26 if z_ % 5 in (0, 1) else -8; o = P(math.cos(q), 0, math.sin(q)); p = o * (R + rib + 14) + UP * y
            if (p - P(470, 640, -150)) @ (p - P(470, 640, -150)) < 330 ** 2: continue
            if o[2] < -0.74 and -300 < y < 330 and z_ % 5 not in (0, 1): continue
            (fill(w, p, W.unit(o - UP * sl), W.unit(UP + o * sl), (math.tau * R / k * 0.90, 11, math.hypot(y1 - y0, r1 - r0) * 0.92), W.BLUE if z_ % 5 == 0 else BOY if z_ % 5 == 3 else ICE, "it was the whole thing and it was the shape of the glass", 446, 1130) if 505 < np.linalg.norm(p) < 1090 else None)
    # and the stick was standing in it all on its own
    for m in range(8): p = P(0, -530 - 66 * m, 0); [fill(w, p + P(44 * e, 0, 0), -Z, UP, (82, 42, 62), W.BLUE if m == 7 else PORCH, "and the stick had stopped there all on its own", 446, 1130) for e in (-1, 1) if np.linalg.norm(p) < 1096]
    # he was eleven, and he had got his pyjamas on, and he stood there in his feet
    b = P(-300, -860, -470); f = W.unit(P(0.75, 0, -0.5)); man(w, b, W.unit(UP + f * 0.1), f, BOY, 1.9, ((1.9, 1.5), (1.7, 1.3)), 0.1, part="he had got his pyjamas on"); h = b + W.unit(UP + f * 0.1) * 370; hd(h, 68, W.unit(f + UP * 0.5), W.BLUE, PORCH, "he had got his pyjamas on"); [fill(w, b + UP * (190 + 42 * m) + P(math.cos(q), 0, math.sin(q)) * 82, P(math.cos(q), 0, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (15, 11, 50), W.BLUE, "he had got his pyjamas on", 446, 1130) for m in range(3) for q in [math.tau * z_ / 9 for z_ in range(9)]]; tube(w, [h + W.unit(f + UP * 0.5) * 62, h + W.unit(f + UP * 0.5) * 120 + UP * 20, h + f * 170 + UP * 130], [17, 20, 22], BOY, "it stuck to his tongue", 6, 30)
    # he put it down on the step: there is the porch, with the rail, and there was a cat and she came along it
    for i in range(-7, 8):
        for v in range(3): p = P(108 * i, -880 - 0 * v, -560 + 108 * v); (fill(w, p, UP, Z, (102, 15, 103), W.BLUE if (i + v) % 5 == 0 else PORCH, "he had left it on the step and he had gone in for his tea", 446, 1130) if np.linalg.norm(p) < 1096 else None)
    for n in range(25):
        a = math.radians(-18 + 216 * n / 24); o = P(math.cos(a), 0, math.sin(a)); b_ = o * 900
        rod(b_ - UP * 470, b_ - UP * 250, 20, W.BLUE if n % 4 == 0 else PORCH, "he had left it on the step and he had gone in for his tea", 72, 0) if np.linalg.norm(b_ - UP * 470) < 1070 else None
        fill(w, b_ - UP * 226, UP, P(-o[2], 0, o[0]), (62, 24, math.radians(216) * 900 / 25 * 0.94), PORCH if n % 3 else W.BLUE, "he had left it on the step and he had gone in for his tea", 446, 1130)
    for e in (-1, 1): [(fill(w, P(860 * e, -200 + 92 * m, -330), P(0, 0, -1), UP, (70, 60, 86), W.BLUE if m % 4 == 0 else PORCH, "he had left it on the step and he had gone in for his tea", 446, 1130) if np.linalg.norm(P(860 * e, -200 + 92 * m, -330)) < 1090 else None) for m in range(9)]
    c = P(800, -120, 120); a = 0.15; f = W.unit(P(0.35, 0, -1)); c = P(880, -130, -80); tube(w, [c - f * 100, c, c + f * 90], [46, 54, 44], ICE, "there was a cat and she put her nose on it", 9, 40, lambda t, k: W.BLUE if k % 2 else ICE); h = c + f * 130 + UP * 56; ball(h, 48, ICE, "there was a cat and she put her nose on it", 24, 13, lambda q: W.BLUE if q[2] < -0.75 else ICE); sd = np.cross(UP, f); [rod(h + UP * 36 + sd * 28 * e, h + UP * 86 + sd * 34 * e, 17, BOY, "there was a cat and she put her nose on it", 26, 0) for e in (-1, 1)]; [rod(c + f * 66 * g + sd * 24 * e - UP * 40, c + f * 66 * g + sd * 10 * e - UP * 84, 17, ICE, "there was a cat and she put her nose on it", 30, 0) for g in (-1, 1) for e in (-1, 1)]; tube(w, [c - f * 100 + UP * 20, c - f * 170 + UP * 120, c - f * 130 + UP * 230], [17, 15, 11], ICE, "there was a cat and she put her nose on it", 6, 34)
    # and there were stars, and it never got cold there, and that night it did
    for n in range(17):
        a = math.radians(-20 + 220 * ((n * 0.618) % 1)); y = 120 + 640 * ((n * 0.7549) % 1); R = min(900, math.sqrt(1010 ** 2 - y * y)); c = P(math.cos(a) * R, y, math.sin(a) * R); nn = W.unit(-c); u, v = W.tangent_pair(nn); S = 58 + 40 * ((n * 0.5698) % 1)
        for z_ in range(6): q = math.tau * z_ / 6 + n; d = u * math.cos(q) + v * math.sin(q); e2 = u * math.cos(q + 0.9) + v * math.sin(q + 0.9); e3 = u * math.cos(q - 0.9) + v * math.sin(q - 0.9); fill(w, c + d * (S * 0.62 + 12), nn, d, (13, 13, S), (ICE, BOY)[n % 2], "it never got cold there and that night it did", 446, 1130); [fill(w, c + d * S * 0.86 + ee * S * 0.36, nn, ee, (10, 11, S * 0.38), W.BLUE, "it never got cold there and that night it did", 446, 1130) for ee in (e2, e3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a cat and she put her nose on it", "it stuck to his tongue", "he had got his pyjamas on", "it never got cold there and that night it did")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ice": eye([0, 60, -2050], [0, 0, 0], 88),
    "boy": eye([-160, -260, -1650], [-140, -480, -260], 58),
    "side": eye([1250, 420, -1100], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecocystus", "Charge", 4), ("Wolf", "Mass", 2), ("Orycteropus", "Time", 4), ("Monitor", "Space", 4), ("SeaAngel", "Space", 4))]
HIVES = []
