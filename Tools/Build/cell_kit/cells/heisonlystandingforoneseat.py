"""It is a horse and he has been asked to dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heisonlystandingforoneseat"
SEED = 3391
NAME = "He Had His Own Front Door and a Man to Answer It"
DESCRIPTION = "He was the emperor and he had a horse, and the horse was very fast. And the night before a race there were soldiers all round the stable, and nobody in the whole street was allowed to cough. And he had a stall and it was marble. And he had a bowl to eat out of and it was ivory, and there were bits of gold in with his oats. And he had a purple blanket, and he had a necklace with real stones on it. And then the emperor gave him a house. And there was some furniture in it, and some people to do the dusting. And he used to have people round. So you got a letter, and it said, please come to dinner, it is from the horse. And you went. You did not say, I am washing my hair. And there you were and you had to lie down on a couch, because that was how they did it, and there was a horse at the top of the table. And everybody said how well he was looking. And the emperor held up his cup and he said, I think he would be good in the government. And nobody laughed. And they did not know if it was a joke. And they went home and they talked about it with the door shut. And some of them said, he could not be worse than the last two. And he never got round to it, because of what happened to the emperor. And the horse went to live in a field. He had never asked for any of it."
SUBJECT = "Incitatus, Caligula's favourite racehorse: marble stall, ivory manger, purple blankets, jewelled collar, a house where guests were invited in his name, the plan to make him consul, Suetonius."
ORIGIN = {
    "maker": "an emperor, and nobody liked to say",
    "today": "he has been put down for the government",
    "needs": "a field",
}
BLANKET, HORSE, MARBLE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    rows(P(60, 0, 40), (690, 520, 520), 82, 22, "everybody said how well he was looking", lambda q, m, i: (W.BLUE if m in (3, 14) or (i + m) % 7 == 0 else BLANKET) if abs(q[1]) < 0.50 else W.BLUE if (i * 2 + m) % 9 == 0 else HORSE, lambda q: not (q[2] > 0.1 and (q[0] / 0.80) ** 2 + (q[1] / 0.66) ** 2 < 1), ax=X, sx=UP)
    for i in range(30): a = math.tau * i / 30; e = P(math.cos(a), math.sin(a), 0); fill(w, P(40, 0, 0) + e * P(468, 446, 0) + Z * -300, -Z, e, (62, 30, 86), W.BLUE if i % 3 == 0 else MARBLE if i % 3 == 1 else BLANKET, "a necklace with real stones on it", 446, 1130); ball(P(40, 0, 0) + e * P(500, 478, 0) + Z * -350, 24, HORSE if i % 2 else MARBLE, "a necklace with real stones on it", 20, 14) if i % 2 == 0 else None
    nk = [P(-430, 200, -60), P(-560, 360, -170), P(-560, 500, -300), P(-480, 590, -390)]; tube(w, nk, [210, 160, 126, 108], HORSE, "there was a horse at the top of the table", 15, 56, lambda t, k: BLANKET if k in (2, 3) and 1 else HORSE, 18)
    for m in range(13): t = m / 12; p = nk[0] * (1 - t) ** 2 + P(-600, 440, -80) * 2 * t * (1 - t) + P(-430, 690, -330) * t * t; o = W.unit(P(0.75, 0.55, 0.45)); [fill(w, p + o * (150 + 36 * q - 40 * t) , P(-0.3, 0, -1), o, (26, 20, 46), W.BLUE if (m + q) % 4 == 0 else BLANKET, "there was a horse at the top of the table", 446, 1130) for q in range(3)]
    hd = P(-460, 610, -420); f = W.unit(P(-0.78, -0.56, -0.28)); s = W.unit(np.cross(UP, f)); up = np.cross(f, s)
    tube(w, [hd - f * 40, hd + f * 70, hd + f * 190, hd + f * 360], [112, 104, 68, 58], HORSE, "he has been asked to dinner", 13, 38, lambda t, k: W.BLUE if t > 0.93 else HORSE, 16); disc(hd + f * 372, f, 54, W.BLUE, "he has been asked to dinner", 26, 14); [fill(w, hd + f * (20 + 52 * m) + up * (122 - 9 * m), up, f, (26, 14, 48), W.BLUE, "he has been asked to dinner", 446, 1130) for m in range(5)]
    for g in (-1, 1): ball(hd + f * 72 + s * g * 106 + up * 44, 30, W.BLUE, "he has been asked to dinner", 18, 12); ball(hd + f * 84 + s * g * 124 + up * 46, 14, MARBLE, "he has been asked to dinner", 12, 10); [fill(w, hd - f * 30 + s * g * (58 + 7 * m) + up * (112 + 56 * m), f, up, (76 - 24 * m, 20, 57), BLANKET if m == 1 else HORSE, "he has been asked to dinner", 446, 1130) for m in range(3)]; ball(hd + f * 382 + s * g * 26 + up * 12, 13, MARBLE, "he has been asked to dinner", 10, 10)
    for g, zz in ((-1, -330), (1, -330)):                                     # you had to lie down on a couch
        x = -400 if g < 0 else 520; tube(w, [P(x, -400, -230), P(x + g * 90 - 60, -560, -390), P(x - 120, -590, -560), P(x - 260, -600, -640)], [104, 74, 54, 50], HORSE, "he had never asked for any of it", 10, 46, lambda t, k: MARBLE if t > 0.86 else W.BLUE if t > 0.76 else HORSE)
    tl = P(720, 60, 60); [tube(w, [tl + Z * 26 * (q - 1), tl + P(150, 60, 26 * (q - 1)), tl + P(240, -120, 50 * (q - 1)), tl + P(230, -400, 70 * (q - 1))], [22, 34, 36, 12], BLANKET, "he had never asked for any of it", 7, 46, lambda t, k, q=q: W.BLUE if (k + q) % 4 == 0 else BLANKET) for q in range(3)]
    for m in range(18): [fill(w, P(-800 + 94 * m, -660 - 62 * r, -470 - 26 * r), -Z, X, (56, 24, 88), W.BLUE if (m + r) % 4 == 0 else MARBLE if r else BLANKET, "a stall and it was marble", 446, 1130) for r in range(3) if np.linalg.norm(P(-800 + 94 * m, -660 - 62 * r, -470)) < 1080]; [fill(w, P(-800 + 94 * m, -642, -400 + 86 * q), UP, X, (80, 24, 88), W.BLUE if (m * 2 + q) % 5 == 0 else BLANKET, "a stall and it was marble", 446, 1130) for q in range(9) if np.linalg.norm(P(-800 + 94 * m, -642, -400 + 86 * q)) < 1080]
    for g in (-1, 1):                                                         # marble
        for d in range(2):
            c = P(g * (880 - 60 * d), 0, 250 + 230 * d); [fill(w, c + UP * (-560 + 84 * h) + P(math.cos(q), 0, math.sin(q)) * 58, P(math.cos(q), 0, math.sin(q)), UP, (40, 16, 80), W.BLUE if (h + int(q * 1.3)) % 6 == 0 else MARBLE, "a stall and it was marble", 446, 1130) for h in range(13) for q in [math.tau * z / 8 for z in range(8)] if np.linalg.norm(c + UP * (-560 + 84 * h)) < 1070]; [fill(w, c + UP * (y) , UP, X, (170, 30, 170), HORSE, "a stall and it was marble", 446, 1130) for y in (-620,) if np.linalg.norm(c + UP * y) < 1080]
    bw = P(-560, -520, -760); [fill(w, bw + P(math.cos(a) * (60 + 22 * h), 34 * h, math.sin(a) * (60 + 22 * h)), P(math.cos(a), -0.6, math.sin(a)), UP, (math.tau * (60 + 22 * h) / 14 * 0.94, 13, 36), W.BLUE if h == 2 else MARBLE, "bits of gold in with his oats", 446, 1130) for h in range(3) for a in [math.tau * z / 14 for z in range(14)]]; [fill(w, bw + P(math.cos(i * 2.4) * 70 * math.sqrt(i / 22), 78 + 10 * (i % 3), math.sin(i * 2.4) * 70 * math.sqrt(i / 22)), UP, X, (24, 22, 20), HORSE, "bits of gold in with his oats", 446, 1130) for i in range(22)]
    for n in range(6):                                                        # nobody laughed
        a = math.radians(-160 + 28 * n) if n < 3 else math.radians(-76 + 28 * (n - 3)); c = P(math.cos(a) * 860, -760 - 30 * (n % 2), math.sin(a) * 860 * 0.72 - 40); 
        if np.linalg.norm(c) > 1075: c = c * 1070 / np.linalg.norm(c)
        sit(w, c, W.unit(P(-c[0], 0, -500 - c[2])), (MARBLE, HORSE)[n % 2], 1.1, ((0.9, 0.9), (0.6, 0.2)), "nobody laughed"); fill(w, c + P(0, 120, -80), UP, X, (30, 34, 30), HORSE if n % 2 == 0 else MARBLE, "nobody laughed", 446, 1130); [fill(w, c + P(40 * m, -24, 0), UP, X, (80, 20, 38), W.BLUE if m == 0 else BLANKET, "nobody laughed", 446, 1130) for m in (-1, 0, 1)]
    for x in range(-12, 13): [fill(w, P(x * 84, -930, z * 84), UP, X, (79, 14, 79), W.BLUE if (x + z * 2) % 5 == 0 else MARBLE if (x + z) % 2 else HORSE, "a purple blanket and a marble floor", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 84, -930, z * 84)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he has been asked to dinner", "there was a horse at the top of the table", "limb", "a necklace with real stones on it", "bits of gold in with his oats", "nobody laughed", "everybody said how well he was looking")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-240, 420, -1640], [-420, 340, -200], 56),
    "guests": eye([300, -420, -1600], [0, -640, -300], 62),
    "side": eye([1160, 100, -900], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Horseshoes", "cytoplasm": ("Coronation", "streams"), "sky": "Domes"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Cockroach", "Time", 3), ("Goose", "Mass", 3), ("Badger", "Charge", 4), ("Tiger", "Charge", 2))]
HIVES = []
