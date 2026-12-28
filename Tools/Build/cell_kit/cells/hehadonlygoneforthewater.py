"""It is a pond and they have all come up to have a look.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadonlygoneforthewater"
SEED = 3489
NAME = "He Had Only Gone to Fill the Jug and They Liked His Face"
DESCRIPTION = "They had stopped for the night, and somebody had got to go and get the water. And he was only a boy, and he was very good looking, and he did not know that he was. And he had got the big jug, it was the bronze one. And he went through some trees, and there was a pond, and it had got rushes all round it and there was not a sound. And he knelt down. And he put the jug in, and it went glug. And there was a hand. And it had got hold of his wrist. And he looked, and there was a girl, and she was under the water, and she was smiling at him. And there was another one. And then there were lots, and they all came up through the lilies, and they had got flowers in their hair. And they were not horrible. They only wanted to keep him. And he said oh. And there was a splash, and the water went flat again. And his friend was enormous, and he had got a club, and he had been to look for a tree. And he heard it. And he ran up and down and he shouted, and he shouted his name three times. And somebody did answer. And it was ever so faint, and it sounded as if it was a long way off. And it was right by his foot. And the boat went without him."
SUBJECT = "Hylas, squire and beloved of Heracles on the voyage of the Argo, pulled into the spring of Pegae in Mysia by the water nymphs, naiads, as he fills his pitcher; Apollonius, Theocritus, Waterhouse."
ORIGIN = {
    "maker": "some girls who lived in it",
    "today": "one of them has got hold of his wrist",
    "needs": "him to have gone with a friend",
}
BOY, GIRLS, POND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for r in range(9):                                                        # there was a pond, and there was not a sound
        t = r / 8; R = 250 + 600 * t; z = 560 - 620 * t ** 2.2; k = round(math.tau * R / 92)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, math.sin(a) * R * 0.94, z + 16 * math.sin(3 * a + r))
            if np.linalg.norm(p) < 480 or np.linalg.norm(p) > 1080: continue
            fill(w, p, P(-0.5 * t * math.cos(a), -0.5 * t * math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (76, 11, 86), W.BLUE if r % 3 == 1 and i % 2 else GIRLS if r > 6 and i % 7 == 0 else POND, "there was not a sound", 446, 1130)
    for i in range(64):                                                       # and it had got rushes all round it
        a = math.tau * i / 64; h_ = 90 + 70 * ((i * 0.7549) % 1); b = P(math.cos(a) * 880, math.sin(a) * 830, -60 + 60 * (i % 3)); o = P(math.cos(a + 0.12 * math.sin(i)), math.sin(a + 0.12 * math.sin(i)), 0)
        if 52 < math.degrees(a) < 128: continue
        fill(w, b + o * h_ * 0.5, P(0, 0, -1), o, (18, 13, h_), POND, "it had got rushes all round it", 446, 1130); fill(w, b + o * (h_ + 40), P(0, 0, -1), o, (34, 26, 70), W.BLUE if i % 4 == 0 else BOY, "it had got rushes all round it", 446, 1130) if np.linalg.norm(b + o * (h_ + 80)) < 1110 else None
    for n in range(8):                                                        # and then there were lots, and they all came up through the lilies
        a = math.radians((-90, -48, -8, 30, 150, 188, 228, 270)[n]) if n < 7 else None
        if a is None: continue
        c = P(math.cos(a) * 655, math.sin(a) * 600, -230); o = P(math.cos(a), math.sin(a), 0); f = W.unit(P(-0.45 * math.cos(a), 0.5 - 0.35 * math.sin(a), -1))
        hd(c, 116, f, GIRLS, BOY, "they were all smiling at him", 1.9)
        tube(w, [c - UP * 90, c - UP * 150 + Z * 40], [46, 96], GIRLS, "they were all smiling at him", 11, 40, lambda t, k: W.BLUE if k % 5 == 0 else GIRLS)
        for e in (-1, 1): s_ = X * e; tube(w, [c - UP * 160 + s_ * 100, c - UP * 140 + s_ * 190 - Z * 30, c + UP * 20 + s_ * 215 - Z * 50], [30, 26, 18], GIRLS, "they were all smiling at him", 7, 38, lambda t, k: W.BLUE if t > 0.85 else GIRLS)
        [fill(w, c + UP * 70 + P(math.cos(q) * 70, 24 * math.sin(3 * q), math.sin(q) * 70), P(math.cos(q), 0.6, math.sin(q)), UP, (30, 13, 34), W.BLUE if i % 2 else BOY, "they had got flowers in their hair", 446, 1130) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]
    for n in range(17): a = n * W.GOLDEN + 0.4; r = 560 + 260 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, math.sin(a) * r * 0.94, -90 - 130 * ((n * 0.5698) % 1)); (disc(c, P(-0.3 * math.cos(a), 0.25, -1), 60 + 18 * (n % 3), POND, "they came up through the lilies", 34, 13, lambda t: W.BLUE if t > 0.95 else POND), [fill(w, c - Z * 34 + P(math.cos(q) * 24, math.sin(q) * 24, 0), P(math.cos(q), math.sin(q), -0.6), P(math.cos(q), math.sin(q), -1), (22, 11, 40), W.BLUE if i % 2 else BOY, "they came up through the lilies", 446, 1130) for i, q in enumerate([math.tau * z / 6 for z in range(6)])]) if 500 < np.linalg.norm(c) < 1000 else None
    for i in range(13): x = -420 + 70 * i; [fill(w, P(x, 640 + 24 * math.sin(i * 1.4) - 70 * v, -30 + 70 * u - 30 * v), P(0, 1 - 0.7 * v, -0.4 - v), X, (72, 20, 66), W.BLUE if (i + u) % 5 == 0 else BOY if (i + u + v) % 3 else POND, "he knelt down", 446, 1130) for u in range(4) for v in (0, 1) if u == 0 or v == 0]
    K = lambda x, y, z=0: P(-70 + x, 680 + y, -90 + z)                         # and he knelt down
    tube(w, [K(-110, 190, 40), K(-20, 200, -40), K(80, 170, -110)], [74, 80, 66], BOY, "he had got hold of the big jug", 12, 42, lambda t, k: W.BLUE if (k * 3 + int(t * 8) * 4) % 7 == 0 else BOY); [tube(w, [K(-110, 170, 40 + 50 * g), K(-20, 60, -10 + 60 * g), K(-190, 40, 60 + 50 * g)], [46, 42, 26], BOY, "he had got hold of the big jug", 9, 38) for g in (-1, 1)]
    hd(K(150, 250, -150), 78, P(0.3, -0.5, -0.9), BOY, GIRLS, "he was very good looking")
    tube(w, [K(70, 160, -150), K(150, 40, -200), K(190, -110, -220)], [32, 28, 22], BOY, "he had got hold of the big jug", 8, 38, lambda t, k: W.BLUE if t > 0.86 else BOY); tube(w, [K(30, 140, -140), K(-60, 20, -210), K(-130, -60, -230)], [32, 28, 22], BOY, "he had got hold of the big jug", 8, 38)
    j_ = K(-190, -130, -240); tube(w, [j_ + UP * 80, j_ + UP * 40, j_, j_ - UP * 70, j_ - UP * 130], [44, 32, 66, 84, 40], W.BLUE, "it went glug", 12, 38, lambda t, k: BOY if int(t * 8) % 2 else W.BLUE)
    tube(w, [K(230, -330, -190), K(250, -220, -230), K(200, -130, -232)], [34, 28, 24], GIRLS, "there was a hand", 8, 36); [fill(w, K(196 + 28 * math.cos(q), -112, -222 + 34 * math.sin(q)), P(math.cos(q), 0, math.sin(q)), UP, (18, 13, 46), W.BLUE if i % 2 else GIRLS, "there was a hand", 446, 1130) for i, q in enumerate([math.tau * z / 6 for z in range(6)])]
    fr = P(640, 470, 330); man(w, fr, UP, W.unit(P(-0.7, 0, -0.7)), POND, 1.9, ((1.2, 2.4), (1.2, 2.0)), 0.5, part="he shouted his name three times") if np.linalg.norm(fr) < 900 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were all smiling at him", "he was very good looking", "he had got hold of the big jug", "there was a hand", "it went glug", "they had got flowers in their hair", "he shouted his name three times", "they came up through the lilies")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pond": eye([0, 40, -1900], [0, 40, 0], 72),
    "boy": eye([520, 940, -1080], [-20, 560, -40], 70),
    "girls": eye([-420, -620, -1300], [0, -140, 0], 76),
}
PARTS = {"nucleus": "Waterlilies", "membrane": "Lilypads", "cytoplasm": ("Bubbles", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heron", "Time", 4), ("Swan", "Mass", 3), ("Aix", "Space", 4), ("Catfish", "Charge", 4), ("Manatee", "Space", 2))]
HIVES = []
