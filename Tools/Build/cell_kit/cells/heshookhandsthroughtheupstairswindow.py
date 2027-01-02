"""Hello up there! What is the weather? It is raining, up here.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heshookhandsthroughtheupstairswindow"
SEED = 4155
NAME = "He Was Eight Foot Eleven and His Shoes Were Free"
DESCRIPTION = "It is a shoe and you could have a bath in it, and he had two. And there was a baby and he was an ordinary baby, and then he did not stop. And when he was eight he could carry his daddy up the stairs. And when he was in the scouts it was fourteen yards for his tent, no, for his shorts. And he had a desk, and they had to put it on blocks, and he could dust the top of the door with his nose. And he was ever so polite. And his voice was quiet. And a shoe shop said, we will give you your shoes, and they were as long as my arm, and he said thank you, and he went to eight hundred towns to say hello from the shop. And they took the seat out of the front of the car and he sat in the back and his feet were in the front. And people said, is it cold up there? And he laughed, every time, and he had heard it before. And he could not feel his feet very well, they were such a long way off, and that was not good. And he liked stamps, and he liked taking photographs. And they all looked down. And there is a statue in his town and it is the right size, and you can stand by it, and you come up to his pocket."
SUBJECT = "Robert Wadlow the Alton giant, tallest man in history, size 37 shoes, International Shoe Company tour"
ORIGIN = {
    "maker": "the light on the landing, he can see right in",
    "today": "good morning, mind the wires, stomp, thank you",
    "needs": "a bed that is long enough",
}
GIANT, HOUSE, TOWN = W.TEAMS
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
    # that is him, he is as tall as the house, he is leaning over the core to shake hands, and those are his shoes
    FY = -860; PG = "that is him and he is ever so polite"
    for (e, x0) in ((-1, -640), (1, -430)):
        tube(w, [P(x0, -700, -40 + 60 * e), P(x0 - 6, -440, -30 + 50 * e), P(x0 - 40, -180, -20 + 44 * e), P(x0 - 40 - 40 * e, 60, 0)], [96, 92, 100, 108], GIANT, PG, 9, 88, lambda t, k: W.BLUE if k == 2 else GIANT, th=13) if e < 0 else tube(w, [P(-560, -700, -330), P(-580, -440, -280), P(-620, -180, -200), P(-660, 40, -120)], [96, 92, 100, 108], GIANT, PG, 9, 88, lambda t, k: W.BLUE if k == 2 else GIANT, th=13)
    tube(w, [P(-690, 130, -40), P(-690, 330, -40), P(-620, 520, -40), P(-520, 640, -40)], [178, 190, 180, 120], TOWN, PG, 13, 88, lambda t, k: W.BLUE if k in (3,) else TOWN, th=14)
    tube(w, [P(-470, 560, -210), P(-250, 590, -280), P(0, 590, -300), P(190, 560, -290)], [70, 62, 56, 46], TOWN, "that is his arm and it goes all the way across", 8, 80, lambda t, k: W.BLUE if t > 0.86 else TOWN, th=13)
    h = P(-420, 800, -60); ball(h, P(112, 128, 116), W.BLUE, PG, 36, 14); [fill(w, h + P(math.cos(b) * 104, 74, math.sin(b) * 104), W.unit(P(math.cos(b), 0.7, math.sin(b))), UP, (64, 16, 70), GIANT, PG, 446, 1130) for n in range(10) for b in [math.tau * n / 10]]; fill(w, h + UP * 142, UP, X, (150, 18, 150), GIANT, PG, 446, 1130); [fill(w, h + P(56 + 0 * e, 10, 0) + P(math.cos(e) * 70, 0, math.sin(e) * 100), W.unit(P(math.cos(e), 0, math.sin(e))), UP, (34, 16, 26), GIANT, PG, 446, 1130) for e in (-0.5, 0.5)]
    PS = "and those are his shoes and you could have a bath in one"
    for (x, z) in ((-650, -160), (-560, -470)):
        for g in range(6):
            c = P(x + 20 + 0 * g, FY + 70, z - 84 * (g - 1)); R = (92, 96, 88, 92, 98, 84)[g]; tl = (150, 130, 96, 80, 76, 56)[g]
            if np.linalg.norm(c) > 1085: continue
            [fill(w, c + P(e * R, tl * 0.36, 0), X, UP, (78, 16, tl), W.BLUE if g % 3 == 1 else HOUSE, PS, 446, 1130) for e in (-1, 1)]; fill(w, c + UP * (tl * 0.86), W.unit(P(0, 1, -0.25)), Z, (R * 1.7, 16, 78), HOUSE if g > 1 else GIANT, PS, 446, 1130) if g else None; fill(w, c - UP * 24, UP, Z, (R * 2.1, 20, 80), W.BLUE, PS, 446, 1130)
    # that is the house, that is the upstairs window, that is the lady, she is shaking hands, and that is the front door
    PH = "that is the house and that is the upstairs window"
    def wall(o, u, n, nu, nv, hole):
        for i in range(nu):
            for j in range(nv):
                a, y = (i - (nu - 1) / 2) * 88, FY + 60 + 88 * j; q = P(o[0], y, o[2]) + u * a
                if hole(a, y) or not 505 < np.linalg.norm(q) < 1094: continue
                fill(w, q, n, UP, (83, 16, 83), W.BLUE if (i + 2 * j) % 11 == 0 else HOUSE if (i + j) % 4 else TOWN, PH, 446, 1130)
    wall(P(560, 0, 0), Z, P(-1, 0, 0), 9, 17, lambda a, y: abs(a + 250) < 90 and abs(y - 500) < 130 or abs(a - 60) < 60 and abs(y - 500) < 100 or abs(a + 200) < 60 and y < -620)
    wall(P(740, 0, -390), X, P(0, 0, -1), 5, 16, lambda a, y: abs(a) < 60 and abs(y - 380) < 90 or abs(a) < 50 and y < -600 or abs(a) < 60 and abs(y + 180) < 90)
    [fill(w, P(600 + 70 * g, 690 + 44 * g * 0, (i - 4) * 88), W.unit(P(-0.4, 1, 0)), Z, (84, 16, 83), GIANT if (i + g) % 2 else W.BLUE, "that is the roof", 446, 1130) for g in range(4) for i in range(9) if np.linalg.norm(P(600 + 70 * g, 690, (i - 4) * 88)) < 1080]
    PL = "that is the lady upstairs and she has got her curlers in"; c = P(500, 330, -280); [fill(w, c + UP * (60 + 44 * g), X, UP, (84, 50, 42), GIANT, PL, 446, 1130) for g in range(3)]; ball(c + UP * 234, P(44, 50, 44), W.BLUE, PL, 23, 12); [fill(w, c + UP * 286 + Z * (n - 1.5) * 24, UP, X, (22, 30, 60), GIANT, PL, 446, 1130) for n in range(4)]; [fill(w, c + P(-60 - 56 * g, 176 + 14 * g, 0), UP, X, (28, 28, 52), W.BLUE if g == 3 else GIANT, PL, 446, 1130) for g in range(4)]

    for i in range(15):
        a = math.radians(28 + (176 - (28)) * i / max(1, 15 - 1)); c = P(math.cos(a) * 770, FY + 10, math.sin(a) * 770); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TOWN, GIANT, HOUSE)[i % len((TOWN, GIANT, HOUSE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 0.95, ((0.8, 2.6), (0.5, 0.7)), 0.15, part="those are the people and they come up to his knee"); hd(c + UP * 0.95 * 196, 27 * 0.95, W.unit(f + UP * 0.3), W.BLUE, (TOWN, GIANT, HOUSE)[(i + 1) % len((TOWN, GIANT, HOUSE))], "those are the people and they come up to his knee", i % 3 == 0)

    for (i, x) in enumerate((-280, -130, 20, 170, 320)): c = P(x, FY + 14, -790 + 30 * abs(i - 2)); f = W.unit(P(-0.8, 0, 0.5)); man(w, c, W.unit(UP - f * 0.1), f, GIANT if i % 2 else TOWN, 0.95, ((0.8, 2.6), (0.4, 0.4)), 0.0, part="those are the people and they come up to his knee"); ball(c + UP * 200, P(26, 30, 26), W.BLUE, "those are the people and they come up to his knee", 15, 11)

    floors.lay(w, "scales", FY - 6, "that is the street and there is a dent in it", TOWN, GIANT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the lady upstairs and she has got her curlers in", "that is his arm and it goes all the way across", "and those are his shoes and you could have a bath in one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, 160, -1950], [0, 40, 0], 92),
    "hello": eye([100, 700, -1750], [80, 540, -200], 44),
    "shoes": eye([-900, -300, -1750], [-520, -700, -400], 46),
}
PARTS = {"nucleus": "Candles", "membrane": "Telegraph", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Mass", 2), ("Chameleon", "Time", 3), ("Tapirus", "Space", 2), ("Axolotl", "Mass", 2), ("Harvestman", "Charge", 4))]
HIVES = []
