"""It is a tortoise and it is on its way down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadwantedaniceroundrock"
SEED = 3567
NAME = "He Had Gone Outside So That Nothing Would Fall on Him"
DESCRIPTION = "He wrote plays, and they were sad ones, and he had done about eighty. And he had got no hair left at all. And somebody who could tell the future had said to him, something is going to fall on your head. And he thought, it will be a roof. So he did not go indoors any more. He went and sat in a field, and there was nothing over him, it was only sky. And he had got his pen. And he was having a lovely time. And there was an eagle, and it had got a tortoise. And you cannot get into a tortoise. You have to take it up as high as you can go, and you have to find a rock, and it has to be a nice smooth one, and you let go. And it had been round twice, and it was all grass. And then it saw one, and the sun was on it, and it was very shiny. And it thought, that will do. And the tortoise had never been up there before, and it could see the sea. And it was not worried, because it did not know. And it was all right, it had got its shell on. And it walked off afterwards, and it did not look back. And they put on his gravestone that he had been in a battle, and they did not say about the tortoise."
SUBJECT = "The death of Aeschylus at Gela in Sicily, 456 BC, by a tortoise dropped by an eagle that took his bald head for a stone; told by Valerius Maximus and Pliny; the prophecy of a falling house."
ORIGIN = {
    "maker": "somebody who could tell the future",
    "today": "it has let go",
    "needs": "a nice round rock somewhere else",
}
EAGLE, FIELD, MAN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for e in (-1, 1):                                                         # and there was an eagle
        for j in range(9):
            for m in range(5 - (j > 6)):
                x = e * (170 + 92 * j); y = 860 - 0.00052 * x * x * 0.62 + 70 * math.sin(j * 0.42); p = P(x, y - 66 * m * (1 + 0.05 * j), -40 + 40 * m + 16 * j); ln = 74 if m < 3 else 104
                if 480 < np.linalg.norm(p) < 1108: fill(w, p, P(0.12 * e, 0.45, -1), P(-0.16 * e * m, 1, 0.3), (84, 13, ln), W.BLUE if m == 1 and j % 2 or m == 4 else EAGLE, "there was an eagle", 446, 1130)
    ball(P(0, 850, -40), (110, 92, 170), EAGLE, "there was an eagle", 40, 15, lambda q: W.BLUE if (int(q[0] * 5) + int(q[2] * 5)) % 4 == 0 else EAGLE); hc = P(0, 880, -260); ball(hc, (74, 74, 80), W.BLUE, "there was an eagle", 28, 13); tube(w, [hc + P(0, -10, -70), hc + P(0, -20, -120), hc + P(0, -62, -132)], [34, 26, 9], EAGLE, "there was an eagle", 8, 26); [disc(hc + P(44 * e, 22, -62), P(0.5 * e, 0.1, -1), 17, MAN, "there was an eagle", 14, 14) for e in (-1, 1)]
    [[tube(w, [P(70 * e, 770, -120), P(80 * e, 700, -150), P((80 + 30 * g) * e, 650, -170 - 20 * g)], [26, 20, 9], W.BLUE if g else EAGLE, "it let go", 7, 32) for g in (-1, 0, 1)] for e in (-1, 1)]
    tc = P(30, 545, -330)                                                     # and it had got a tortoise
    for r in range(4): ph = math.radians(8 + 24 * r); k = max(1, round(9 * math.cos(ph))); [fill(w, tc + P(math.sin(a) * math.cos(ph) * 118, math.sin(ph) * 82, math.cos(a) * math.cos(ph) * 104), P(math.sin(a) * math.cos(ph), math.sin(ph) * 1.3, math.cos(a) * math.cos(ph)), P(math.cos(a), 0, -math.sin(a)), (44, 24, 70), W.BLUE if (z + r) % 3 == 0 else FIELD, "it had got a tortoise", 446, 1130) for z in range(k) for a in [math.tau * z / k]]
    disc(tc - UP * 6, P(0, -1, 0), 104, W.BLUE, "it had got a tortoise", 40, 16, lambda t: FIELD if t > 0.8 else W.BLUE); ball(tc + P(-146, 20, -30), 33, FIELD, "it had got a tortoise", 18, 12, lambda q: W.BLUE if q[0] < -0.75 else FIELD); [tube(w, [tc + P(92 * a, -20, 78 * b), tc + P(130 * a, -58, 104 * b)], [22, 16], FIELD, "it had got a tortoise", 7, 26) for a in (-1, 1) for b in (-1, 1)]
    for e in (-1, 1):                                                         # and he had got no hair left at all: the core is his head
        tube(w, [P(e * 470, 30, 60), P(e * 540, 110, 40), P(e * 590, 10, 50), P(e * 540, -110, 60), P(e * 470, -130, 70)], [26, 44, 42, 38, 24], MAN, "he had got no hair left at all", 9, 40, lambda t, k: W.BLUE if k == 2 else MAN)
        [fill(w, P(e * (70 + 62 * j), 232 - 16 * abs(j - 1), -430 + 26 * j), P(0.3 * e, 0.3, -1), P(e, 0.1 * (1 - j), 0), (40, 24, 56), W.BLUE, "he had got no hair left at all", 446, 1130) for j in range(4)]
        tube(w, [P(e * 260, -600, 60), P(e * 560, -620, 40), P(e * 760, -700, -80), P(e * 700, -760, -330), P(e * 420, -740, -520)], [170, 178, 132, 92, 66], MAN, "he had got his pen", 17, 58, lambda t, k: W.BLUE if (k * 5 + int(t * 19)) % 13 == 0 or t > 0.93 else MAN)
    for r in range(5):
        for j in range(-6 + r, 7 - r): a = j * 0.17; R = 500 + 6 * r; p = P(math.sin(a) * R * 0.98, -290 - 62 * r + 0.0004 * (math.sin(a) * R) ** 2, -math.cos(a) * R * 0.86); p = p * max(1, 490 / np.linalg.norm(p)); fill(w, p, P(math.sin(a), 0.2, -math.cos(a)), P(-0.12 * j * 0.3, -1, 0), (62, 22, 78), W.BLUE if (j + r) % 2 else MAN, "he wrote plays", 446, 1130)
    rod(P(330, -700, -560), P(560, -420, -650), 26, W.BLUE, "he had got his pen", 46, 3); [fill(w, P(560 + 22 * m, -400 + 34 * m, -650), P(0, 0, -1), P(0.5, 1, 0), (52 - 8 * abs(m - 1), 11, 40), EAGLE if m % 2 else W.BLUE, "he had got his pen", 446, 1130) for m in range(4)]
    [fill(w, P(-60 + 70 * i, -700 - 22 * m * 0 - 0 * i, -560 - 62 * m), P(0, 1, -0.3), X, (56, 13, 64), W.BLUE if (i + m) % 2 else EAGLE, "he wrote plays", 446, 1130) for i in range(-2, 3) for m in range(3)]
    for r in range(12):                                                       # and he went and sat in a field
        for i in range(-11, 12):
            x = i * 92; z = -800 + 142 * r; p = P(x, -880 + 20 * math.sin(i * 1.1 + r * 0.9), z)
            if np.linalg.norm(p) < 1110: fill(w, p, P(-0.2 * math.cos(i * 1.1 + r * 0.9), 1, 0.1), X, (126, 12, 84), W.BLUE if (i * 3 + r) % 9 == 0 else EAGLE if (i * 5 + r * 3) % 17 == 0 else FIELD, "he went and sat in a field", 446, 1130)
    for n in range(54): a = 2.399 * n; R = 480 + 330 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, -850, math.sin(a) * R); [rod(c + P(14 * e, 0, 0), c + P(40 * e, 80 + 30 * (n % 3), 10 * e), 12, FIELD if e else W.BLUE, "he went and sat in a field", 36) for e in (-1, 0, 1)] if np.linalg.norm(c) < 1090 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got a tortoise", "it let go", "he had got his pen", "he wrote plays", "there was an eagle", "he had got no hair left at all")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whole man": eye([0, 140, -2050], [0, 20, 0], 78),
    "tortoise": eye([-420, 620, -1450], [0, 330, -40], 70),
    "pen": eye([620, -300, -1500], [160, -200, -40], 72),
}
PARTS = {"nucleus": "Tortoises", "membrane": "Plumage", "cytoplasm": ("Feather", "even"), "sky": "Wildflowers"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
