"""It is two trees and they have got their arms round each other.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "neverranout"
SEED = 3167
NAME = "They Asked If It Could Be the Same Time"
DESCRIPTION = "Two men came and they were all wet, and they had knocked on a thousand doors. And everybody said no. And there was a little house at the end with a straw roof, and there were two old people in it, and they had got married in it. And they said, mind your heads. And she blew on the fire. And the table had a short leg, and she put a bit of pot under it. And they had cabbage and one egg each, and wine that was not very good. And they had got a goose, and it was their only one, and they went to catch it for them, and they are old, and it is a goose, and it ran all round the kitchen, and it hid behind the men. And they poured the wine out, and they looked, and the jug was still full. And they looked at each other. And one of the men said, we are not really men. And he said, what would you like? You can have anything. And they went off in the corner and they whispered. And they said, we do not want one of us to have to see the other one's funeral. And that was all. And then ever so long after, they were on the step, and he saw that she had got leaves. And she saw that he had. And they said goodbye, and they both said it at once. And there is a bench in the park, and it has got two names on it and only one of them has got a second number. And he sits on it. He does the crossword and he leaves her side."
SUBJECT = "Baucis and Philemon, oak and linden growing from one trunk, Zeus and Hermes in disguise, wine jug that never empties"
ORIGIN = {
    "maker": "a wish, and it was the only one",
    "today": "she saw that he had got leaves",
    "needs": "somebody to sit under it",
}
OAK, LIME, GOOSE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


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
    def trunk(ph, dm, sg):                                                   # they had got their arms round each other
        pts = []
        for i in range(15):
            t = i / 14
            a = ph + 1.35 * math.pi * t
            r = 575 - 60 * math.sin(math.pi * t)
            pts.append(P(math.cos(a) * r, -880 + 1330 * t, math.sin(a) * r * 0.92))
        tube(w, pts, [150, 122, 104] + [96 - 2.2 * i for i in range(12)], dm, "it is two trees", 13, 52, lambda t, g: W.BLUE if (g * 3 + int(t * 3)) % 11 == 0 else dm)
        for k in range(6):
            a = ph + math.tau * k / 6
            v = P(math.cos(a), 0, math.sin(a))
            tube(w, [pts[0] + UP * 60 + v * 90, pts[0] + v * 200 - UP * 10, pts[0] + v * 300 - UP * 44], [44, 32, 16], dm, "it is two trees", 7, 46, lambda t, g: W.BLUE if t > 1.6 else dm)
        return pts
    a = trunk(math.pi * 0.93, OAK, 1); b = trunk(-0.07 * math.pi, LIME, -1)
    def face(c, n, dm, sm):                                                  # and they said goodbye
        n = W.unit(n); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
        for e in (-1, 1):
            for i in range(3):
                fill(w, c + s * e * (28 + 16 * i) + u * (52 + 8 * (i == 1)) + n * 20, n, s, (15, 22, 18), GOOSE, "they both said it at once", 446, 1130)
            fill(w, c + s * e * 42 + u * 22 + n * 20, n, s, (17, 24, 17), W.BLUE, "they both said it at once", 446, 1130)
        for m in range(2):
            fill(w, c - u * (4 + 24 * m) + n * (30 + 9 * m), n, u, (22 + 8 * m, 26, 23), W.BLUE, "they both said it at once", 446, 1130)
        for i in range(5):
            fill(w, c + s * (22 * i - 44) - u * (64 - (abs(i - 2) ** 2) * 6) + n * 22, n, s, (13, 22, 20), GOOSE, "they both said it at once", 446, 1130)
    face(a[3] * 1.0 + P(0.35, 0, -0.95) * 100, P(0.35, 0, -0.95), OAK, 1)
    face(b[9] * 1.0 + P(-0.2, 0, -1.0) * 78, P(-0.2, 0, -1), LIME, 1)
    def bough(p, q, r, dm):
        tube(w, [p, (p + q) / 2 + UP * 60, q], [r, r * 0.75, r * 0.45], dm, "it is two trees", 8, 48, lambda t, g: W.BLUE if g == 0 else dm)
    for (T0, dm, oth) in ((a, OAK, b), (b, LIME, a)):
        tp = T0[-1]
        for k in range(5):
            g = math.atan2(tp[2], tp[0]) + (k - 2) * 0.55
            bough(tp, P(math.cos(g) * (690 + 60 * (k % 2)), 520 + 60 * (k % 3), math.sin(g) * 640), 60, dm)
        bough(tp, P(-tp[0] * 0.15, 690, -tp[2] * 0.15), 64, dm)
    for k in range(420):                                                     # and she had got leaves, and he had
        g = k * W.GOLDEN; t = (k * 0.7549) % 1; h = (k * 0.5698) % 1
        r = 180 + 650 * math.sqrt(t)
        q = P(math.cos(g) * r, 500 + 330 * h * (1 - (r / 960) ** 2) + 130 * (1 - r / 830), math.sin(g) * r * 0.92)
        n = np.linalg.norm(q)
        if n > 1085 or n < 500:
            continue
        side = math.cos(math.atan2(q[2], q[0]) - math.atan2(a[-1][2], a[-1][0])) > 0
        dm = OAK if side else LIME
        v = W.unit(P(math.cos(g), 0.8, math.sin(g)))
        fill(w, q, v + 0.5 * P(math.sin(k), 0, math.cos(k)), P(-math.sin(g), -0.4, math.cos(g)), (50, 13, 74) if side else (58, 13, 58), W.BLUE if k % 6 == 0 else dm, "she had got leaves", 446, 1130)
    c = P(20, -640, 560)                                                     # there was a little house with a straw roof
    c = P(330, -690, -420)
    for i in range(-3, 4):
        for j in range(4):
            for e in (-1, 1):
                if not (e < 0 and i in (0, 1) and j < 3):
                    fill(w, c + P(44 * i, -130 + 44 * j, 100 * e), Z * e, UP, (41, 18, 41), W.BLUE if j == 0 else GOOSE, "a straw roof", 446, 1130)
    for k in range(-2, 3):
        for j in range(4 + (2 if abs(k) < 2 else 0)):
            for e in (-1, 1):
                fill(w, c + P(154 * e, -130 + 44 * j, 42 * k), X * e, UP, (39, 18, 41), W.BLUE if j == 0 else GOOSE, "a straw roof", 446, 1130)
    for i in range(-4, 5):
        for m in range(4):
            for e in (-1, 1):
                fill(w, c + P(44 * i, 172 - 38 * m, e * (16 + 38 * m)), P(0, 1, e), P(0, -1, e), (41, 24, 50), W.BLUE if (i + m) % 4 == 0 else OAK, "a straw roof", 446, 1130)
    t0 = P(-330, -720, -590)                                                 # and the jug was still full
    for i in range(14):
        g = i * W.GOLDEN; r = 128 * math.sqrt((i + 0.5) / 14)
        fill(w, t0 + P(r * math.cos(g), 0, r * math.sin(g)), UP, X, (54, 20, 54), OAK if i % 4 else W.BLUE, "she put a bit of pot under it", 446, 1130)
    for k in range(3):
        g = math.tau * k / 3 + 0.5
        rod(t0 + P(90 * math.cos(g), -16, 90 * math.sin(g)), t0 + P(100 * math.cos(g), -132, 100 * math.sin(g)), 22, OAK, "she put a bit of pot under it", 36)
    for m in range(7):
        r = (34, 52, 60, 54, 36, 27, 34)[m]
        for i in range(10):
            g = math.tau * i / 10
            v = P(math.cos(g), 0, math.sin(g))
            fill(w, t0 + UP * (30 + 29 * m) + v * r, v, UP, (math.tau * r / 10 * 0.88, 13, 27), W.BLUE if m == 3 or (m == 6 and i % 2) else LIME, "the jug was still full", 446, 1130)
    for i in range(6):
        g = -math.pi / 2 + math.pi * i / 5
        fill(w, t0 + P(62 + 40 * math.cos(g), 130 + 60 * math.sin(g), 0), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (15, 13, 34), LIME, "the jug was still full", 446, 1130)
    gs = P(-20, -740, -720); f = W.unit(P(0.95, 0, -0.25)); s = np.cross(UP, f)                  # and they had got a goose
    ball(gs, (110, 68, 66), GOOSE, "they had got a goose", 32, 14, lambda q: W.BLUE if q[1] < -0.55 else GOOSE)
    tube(w, [gs + f * 76 + UP * 30, gs + f * 130 + UP * 110, gs + f * 130 + UP * 180], [32, 23, 24], GOOSE, "they had got a goose", 8, 36, lambda t, g: GOOSE)
    ball(gs + f * 146 + UP * 206, 36, GOOSE, "they had got a goose", 22, 12)
    for m in range(3):
        fill(w, gs + f * (190 + 23 * m) + UP * (200 - 4 * m), UP, f, (26 - 6 * m, 16, 22), W.BLUE, "they had got a goose", 446, 1130)
    for e in (-1, 1):
        for i in range(5):
            fill(w, gs + s * e * (62 + 28 * i) + UP * (40 + 22 * i) - f * (10 + 14 * i), UP * 1 - s * e * 0.6, -f + s * e * 0.4, (30, 13, 84 - 8 * i), W.BLUE if i % 2 else GOOSE, "they had got a goose", 446, 1130)
        T.limb(w, [gs + s * e * 26 - UP * 60, gs + s * e * 28 - UP * 100 - f * 40 * e, gs + s * e * 28 - UP * 130 + f * 10 * e], 10, W.BLUE, 22)
    for (p, dm, k, f) in ((P(640, -870, -330), LIME, 1.5, P(-0.8, 0, -0.5)), (P(610, -870, -500), OAK, 1.3, P(-0.9, 0, -0.2))):      # we are not really men
        man(w, p, UP, W.unit(f), dm, k, ((0.4, -0.1), (0.6, 0.5)), 0.2, hat=W.BLUE, part="we are not really men")
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(64 * i, -896 + 12 * math.sin(i * 0.7) * math.cos(k * 0.6), 64 * k)
            if np.linalg.norm(q) < 1105 and (i * i + 3 * k) % 5:
                fill(w, q, UP, X, (59, 15, 59), W.BLUE if (2 * i + k) % 11 == 0 else (LIME if (i // 3 + k // 3) % 2 else GOOSE), "the grass", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they both said it at once", "the jug was still full", "she put a bit of pot under it", "they had got a goose", "we are not really men", "limb", "a straw roof", "it is two trees", "she had got leaves", "the grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-360, -380, -1200], [-380, -480, -420], 90),
    "her": eye([460, 420, -1120], [200, 160, -300], 88),
    "table": eye([20, -500, -1280], [-80, -700, -560], 84),
}
PARTS = {"nucleus": "Grove", "membrane": "Autumn", "cytoplasm": ("Clover", "even"), "sky": "Tenpaces"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Gallus", "Time", 4), ("Tapirus", "Charge", 2), ("Musca", "Mass", 4), ("Goose", "Mass", 3))]
HIVES = []
