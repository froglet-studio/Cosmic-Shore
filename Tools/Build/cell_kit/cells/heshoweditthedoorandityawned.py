"""It is a lion and he can not be bothered.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heshoweditthedoorandityawned"
SEED = 3520
NAME = "It Had a Look at Him and Then It Turned Round Again"
DESCRIPTION = "There was a cart, and it had got flags on, and it was coming down the road. And there were two lions in it, and they were for the king, and they were a present. And they had not had their dinner. And there was a thin man on a thin horse, and he had read too many books. And he said, open it. And the man on the cart said, no. And he said, they are the biggest ones that have ever come over. And the thin man said, lion cubs, to me. So everybody ran up a hill, and they took the donkey. And he had got some cheese in his hat, only he did not know, and it was running down his face, and he thought that it was his brains. And they opened the door. And it was enormous. And it stretched, and it had a yawn, and it washed its face with its tongue, and it was half a yard long. And it put its head out and it looked all round. And its eyes were like hot coals. And he stood there with his sword, and he was not even shaking. And it looked at him. And then it turned round and it showed him its bottom. And it lay down. And he said, right, you all saw that. And after that he was called the Knight of the Lions."
SUBJECT = "Don Quixote and the adventure of the lions, Cervantes part two chapter seventeen: the cage on the cart, the keeper opening the door, curds in the helmet, Sancho Panza, the Knight of the Lions."
ORIGIN = {
    "maker": "somebody a long way off, and it was a present",
    "today": "it has had a look and it has gone back to bed",
    "needs": "its dinner",
}
CAGE, DON, LION = W.TEAMS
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
    for i in range(21):                                                       # there was a cart
        for v in range(14):
            x, z = -800 + 80 * i, -520 + 80 * v
            for y, th in ((-600, 24), (650, 20)):
                p = P(x, y, z)
                if np.linalg.norm(p) < 1110 and (y < 0 or abs(x) < 700): fill(w, p, UP, Z if y > 0 else X, (74, th, 74), W.BLUE if (i * 3 + v * 5) % 13 == 0 else DON if y > 0 and v % 2 else CAGE, "there was a cart", 446, 1130)
    for n, (x, z) in enumerate([(-700, 440 - 130 * i) for i in range(7)] + [(700, 440 - 130 * i) for i in range(7)] + [(-580 + 116 * i, 540) for i in range(11)]): rod(P(x, -570, z), P(x, 630, z), 32, CAGE, "it was for the king", 62, 5)
    for i in range(7): x = -760 - 34 * i; z = -500 - 58 * i; (rod(P(x, -540, z), P(x, 560, z), 28, CAGE, "they opened the door", 60, 4) if np.linalg.norm(P(x, 540, z)) < 1150 and np.linalg.norm(P(x, 0, z)) < 1100 else None)
    for y in (-520, 20, 540): a_, b_ = P(-740, y, -470), P(-900, y, -760 if abs(y) < 300 else -640); rod(a_, b_, 38, CAGE, "they opened the door", 50, 3)
    for x in (-560, 560):                                                     # it was coming down the road
        c = P(x, -770, -600); [fill(w, c + P(math.cos(a) * 190, math.sin(a) * 190, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (52, 34, 58), W.BLUE if i % 4 == 0 else DON, "it was coming down the road", 446, 1130) for i, a in enumerate([math.tau * z / 19 for z in range(19)])]; [rod(c + P(math.cos(a), math.sin(a), 0) * 40, c + P(math.cos(a), math.sin(a), 0) * 166, 20, DON, "it was coming down the road", 44) for a in [math.tau * z / 8 for z in range(8)]]; ball(c, 40, W.BLUE, "it was coming down the road", 26, 13)
    pts = [P(math.cos(a) * 590, -400 + 26 * math.sin(a * 2), math.sin(a) * 500 + 0) for a in [math.radians(212 - 262 * z / 9) for z in range(10)]]
    tube(w, pts, [150, 158, 162, 162, 166, 172, 176, 168, 130, 90], LION, "it lay down", 20, 56, lambda t, k: W.BLUE if (k * 5 + int(t * 38) * 3) % 29 == 0 else LION)
    h = P(-430, -170, -560)                                                   # and it had a yawn
    ball(h, (170, 160, 150), LION, "it had a yawn", 48, 14); mz = h + P(20, -44, -150); ball(mz, (92, 66, 60), W.BLUE, "it had a yawn", 32, 13); ball(mz + P(0, 40, -50), (32, 22, 24), DON, "it had a yawn", 18, 12); [ball(h + P(74 * e, 46, -128), 28, DON, "it had a yawn", 18, 12) for e in (-1, 1)]; [ball(h + P(130 * e, 150, -20), 50, LION, "it had a yawn", 26, 12, lambda q: W.BLUE if q[2] < -0.6 else LION) for e in (-1, 1)]
    [fill(w, h + P(math.cos(a) * (190 + 62 * v), math.sin(a) * (180 + 62 * v), 10 + 34 * v), P(0, 0, -1) + P(math.cos(a), math.sin(a), 0) * 0.35, P(math.cos(a + 0.15 * v), math.sin(a + 0.15 * v), 0), (50 + 8 * v, 18, 66), W.BLUE if (i + v * 2) % 7 == 0 else DON if v == 1 and i % 2 else LION, "its eyes were like hot coals", 446, 1130) for v in range(3) for i, a in enumerate([math.tau * z / 22 for z in range(22)])]
    tube(w, [mz + P(0, -50, -10), mz + P(10, -110, -50), mz + P(16, -180, -50)], [40, 38, 30], DON, "it was half a yard long", 8, 34)
    [tube(w, [P(x, -470, -520), P(x + 20, -520, -690)], [64, 56], LION, "it stretched", 11, 44, lambda t, k: W.BLUE if t > 0.8 else LION) for x in (-160, 20)]
    tube(w, [pts[-1], pts[-1] + P(120, 170, -120), pts[-1] + P(230, 420, -180), pts[-1] + P(130, 600, -200)], [34, 28, 26, 24], LION, "it showed him its bottom", 7, 46); ball(pts[-1] + P(120, 640, -200), (62, 84, 62), DON, "it showed him its bottom", 32, 13)
    d0 = P(430, -770, -640); f = W.unit(P(-0.6, 0.1, -0.3)); man(w, d0, UP, f, DON, 2.6, ((1.5, 1.7), (0.6, 0.7)), 0.4, hat=W.BLUE, part="he stood there with his sword"); g_ = d0 + P(-260, 420, -110); rod(g_, g_ + P(-190, 250, 0), 22, W.BLUE, "he stood there with his sword", 54); rod(g_ + P(-50, -30, 0), g_ + P(40, 60, 0), 16, LION, "he stood there with his sword", 40); tube(w, [d0 + P(6, 560, 0), d0 + P(-50, 520, -50), d0 + P(-62, 440, -62)], [26, 22, 10], LION, "it was running down his face", 6, 30)
    for n, x in enumerate((-640, -210, 210, 640)): rod(P(x, 680, -420), P(x, 900 - 60 * (n in (0, 3)), -420), 16, W.BLUE, "it had got flags on", 50); [fill(w, P(x + 40 + 50 * i, 850 - 60 * (n in (0, 3)) + 12 * math.sin(i * 1.6), -420), P(0.2 * math.cos(i * 1.6), 0, -1), X, (100 - 24 * i, 13, 46), LION if n % 2 else CAGE, "it had got flags on", 446, 1130) for i in range(4)]
    for x in range(-12, 13): [fill(w, P(x * 92, -990, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else LION if (x + z) % 2 else CAGE, "they all ran up a hill", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -990, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he stood there with his sword", "it was running down his face", "it was half a yard long", "it had a yawn", "its eyes were like hot coals", "it had got flags on", "it showed him its bottom", "it stretched")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cage": eye([0, 120, -2050], [0, -60, 0], 76),
    "lion": eye([-520, 60, -1550], [-180, -120, -100], 66),
    "him": eye([820, -160, -1600], [60, -160, 0], 74),
}
PARTS = {"nucleus": "Crowns", "membrane": "Cartwheels", "cytoplasm": ("Shield", "even"), "sky": "Windmills"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Watusi", "Space", 2), ("Ceratotherium", "Mass", 2), ("Geococcyx", "Charge", 4), ("Chlamyphorus", "Mass", 4))]
HIVES = []
