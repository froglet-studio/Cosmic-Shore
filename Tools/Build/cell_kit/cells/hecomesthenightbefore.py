"""He comes the day before and he has got a basket.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecomesthenightbefore"
SEED = 3272
NAME = "Everybody Has Been Good, Have They Not"
DESCRIPTION = "The nice one comes on the sixth of December, and he has got a big hat and a stick and a book with your name in it, and he brings nuts and oranges. But the night before that it is the other one. You can hear him first. He has got bells on, great big cow bells, on his belt, and some chains. And he has got horns, and he is all over fur, and one of his feet is a foot and the other one is not. And his tongue comes right down to here. And he has got a bundle of sticks. And he has got a basket on his back, and there is room in it. And everybody comes out to look at him, and there is not just one, there are a hundred, and they run down the street, and they have got fire. And all of the big boys pretend that they do not mind. And the grown ups give them a drink. And he comes right up close, and he looks at you, and he smells of goat. And you think of all of the things that you have done, all at once, very fast. And there was the biscuit. But nobody saw that. And he goes on to the next one."
SUBJECT = "Krampus, the horned Alpine companion of Saint Nicholas: the hairy goat-legged figure with long curled horns, a lolling tongue, cowbells, chains, birch switches and a basket on its back, Krampusnacht run by torchlight, 5 December"
ORIGIN = {
    "maker": "somebody's grandad, he does it every year",
    "today": "he has gone on to the next one",
    "needs": "somebody who has never had a biscuit",
}
BASKET, NIGHT, FUR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for m in range(12):                                                      # he has got a basket on his back and there is room in it
        z = -430 + 66 * m; R = 560 - 12 * max(0, m - 3) - (0 if m < 9 else 60 * (m - 8)); n = 42
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0); over = (i + m) % 2; fill(w, v * (R + (16 if over else -9)) + Z * z, v, Z if (i % 3 == 0) else P(-v[1], v[0], 0), (62 if i % 3 == 0 else 58, 20, 62 if i % 3 == 0 else math.tau * R / n * 0.95), W.BLUE if (i % 6 == 0 and m % 2) else BASKET, "he has got a basket on his back and there is room in it", 446, 1130)
    for i in range(46): a = math.tau * i / 46; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (556 + 40 * math.cos(b)) + Z * (-480 + 40 * math.sin(b)), v * math.cos(b) + Z * math.sin(b), P(-v[1], v[0], 0) + (v * math.sin(b) - Z * math.cos(b)) * 0.6, (40, 22, 74), W.BLUE if (i + j) % 5 == 0 else BASKET, "he has got a basket on his back and there is room in it", 446, 1130) for j, b in enumerate([math.tau * k / 6 for k in range(6)])]
    for (a, dm) in ((-1.9, NIGHT), (-1.2, FUR), (-0.4, NIGHT), (3.7, FUR)):      # you think of all of the things that you have done
        v = P(math.cos(a), math.sin(a), 0); c = v * 470 - Z * 440; ball(c + UP * 26, 48, W.BLUE, "you think of all of the things that you have done", 24, 14, lambda q: dm if q[1] > 0.35 else W.BLUE); [fill(w, c + P(17 * g, 24, -48), -Z, UP, (13, 13, 13), NIGHT, "you think of all of the things that you have done", 446, 1130) for g in (-1, 1)]; [fill(w, c + P(46 * g, -26, -44), -Z, UP, (24, 20, 36), dm, "you think of all of the things that you have done", 446, 1130) for g in (-1, 1)]
    for i in range(330):                                                     # he is all over fur
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < 0.02: continue
        p = q * P(660, 640, 420) + Z * 260 - UP * 20; fill(w, p, q, -UP + q * q[1] + X * 0.3 * math.sin(i), (52, 22, 104), W.BLUE if i % 12 == 0 else FUR, "he is all over fur", 446, 1130) if np.linalg.norm(p) < 1096 else None
    for e in (-1, 1):                                                        # and one of his feet is a foot and the other one is not
        lg = [P(e * 300, -520, 260), P(e * 380, -720, 60), P(e * 330, -880, 200)]
        tube(w, lg, [170, 120, 74], FUR, "one of his feet is a foot and the other one is not", 15, 56, lambda t, k: W.BLUE if (k * 3 + int(t * 9)) % 11 == 0 else FUR)
        for m in range(3): [fill(w, lg[2] + P(math.cos(b) * (70 + 14 * m), -30 - 38 * m, math.sin(b) * (70 + 14 * m) - (0 if e > 0 else 30)), P(math.cos(b), 0, math.sin(b)), UP, (50, 20, 36), NIGHT if e > 0 else W.BLUE, "one of his feet is a foot and the other one is not", 446, 1130) for b in [math.tau * j / 9 for j in range(9)]]
        bd = [P(e * 560, 330, 200), P(e * 790, 120, 60), P(e * 760, -160, -230)]; tube(w, bd, [130, 100, 76], FUR, "he is all over fur", 13, 54, lambda t, k: W.BLUE if (k * 5 + int(t * 9)) % 13 == 0 else FUR); ball(P(e * 750, -230, -290), (66, 72, 66), NIGHT, "he is all over fur", 34, 14)
        ho = [P(e * 130, 850, -300), P(e * 290, 930, -290), P(e * 520, 900, -300), P(e * 720, 740, -320), P(e * 740, 540, -350), P(e * 620, 470, -390)]; tube(w, ho, [62, 58, 50, 40, 30, 15], NIGHT, "and he has got horns", 10, 42, lambda t, k: W.BLUE if int(t * 26) % 4 == 0 else NIGHT)
        ey = P(e * 74, 776, -478); [fill(w, ey + P(math.cos(b) * 30, math.sin(b) * 22, 0), -Z, P(-math.sin(b), math.cos(b), 0), (15, 26, 21), BASKET, "and he looks at you", 446, 1130) for b in [math.tau * j / 7 for j in range(7)]]; fill(w, ey, -Z, UP, (20, 20, 20), W.BLUE, "and he looks at you", 446, 1130); fill(w, ey + P(e * 4, 46, 6), -Z, X - UP * 0.5 * e, (22, 28, 72), NIGHT, "and he looks at you", 446, 1130)
        er = P(e * 190, 770, -330); [fill(w, er + P(e * 44 * m, 13 * m, 0), -Z, X, (40, 20, 54 - 13 * m), FUR if m else W.BLUE, "and he has got horns", 446, 1130) for m in range(3)]
    tube(w, [P(0, 560, 300), P(0, 740, 60), P(0, 800, -200)], [190, 160, 150], FUR, "he is all over fur", 15, 56, lambda t, k: W.BLUE if (k * 5 + int(t * 9)) % 13 == 0 else FUR)
    ball(P(0, 770, -330), (165, 150, 140), FUR, "and he looks at you", 44, 20, lambda q: W.BLUE if abs(q[1] + 0.28) < 0.06 and q[2] < 0 else FUR); ball(P(0, 722, -490), (44, 34, 40), NIGHT, "and he looks at you", 24, 14)
    for m in range(8): [fill(w, P(29 * k, 660 - 44 * m, -520 - 16 * math.sin(0.5 * m)), -Z, UP, (28 - 2.4 * max(0, m - 4), 22, 41), BASKET if k else W.BLUE, "his tongue comes right down to here", 446, 1130) for k in (-1, 0, 1)]
    for j in range(9): a = -math.pi / 2 + 0.17 * (j - 4); [fill(w, P(750 + 170 * math.sin(0.17 * (j - 4)) * (m / 6) + 6 * j - 24, -160 + 62 * m, -330 - 13 * (j % 3)), -Z, UP + X * 0.17 * (j - 4), (17, 17, 60), W.BLUE if m == 0 else BASKET, "he has got a bundle of sticks", 446, 1130) for m in range(7)]      # sticks
    for i in range(23): t = i / 22; fill(w, P(-750 + 40 * math.sin(4 * t), -290 - 520 * t, -330 + 60 * math.sin(3 * t)), X if i % 2 else -Z, UP, (36, 14, 38), NIGHT if i % 3 else W.BLUE, "and some chains", 446, 1130)
    for i in range(9):                                                       # he has got bells on, great big cow bells
        a = math.pi * (1.10 + 0.80 * i / 8); c = P(math.cos(a) * 640, math.sin(a) * 640 - 10, -60 - 130 * abs(math.sin(a))); [[fill(w, c + P(math.cos(b) * (24 + 13 * m), -34 * m, math.sin(b) * (20 + 9 * m)), P(math.cos(b), 0.2, math.sin(b)), UP, (32 + 3 * m, 14, 34), W.BLUE if m == 2 else NIGHT, "he has got bells on, great big cow bells", 446, 1130) for b in [math.tau * j / 7 for j in range(7)]] for m in range(3)]
    for n in range(15):                                                      # they run down the street and they have got fire
        a = -math.pi / 2 + math.tau * (n + 0.5) / 15; c = P(math.cos(a) * 700, -960, math.sin(a) * 640); c = c * min(1, 1085 / np.linalg.norm(c)); c = P(math.cos(a) * 640, -850, math.sin(a) * 600) if np.linalg.norm(c) < 1 else c
        c = P(math.cos(a) * 660, -820, math.sin(a) * 600); man(w, c, UP, W.unit(P(math.sin(a), 0, -math.cos(a) - 0.3)), FUR if n % 2 else NIGHT, 0.95, ((1.3, 0.9), (0.6, 0.9)), 0.4, hat=None, part="there are a hundred and they have got fire"); [fill(w, c + UP * 190 + X * e * (24 + 16 * m) + UP * 34 * m, -Z, UP + X * e * (0.7 - 0.5 * m), (15, 15, 34), W.BLUE, "there are a hundred and they have got fire", 446, 1130) for e in (-1, 1) for m in range(2)]
        tc = c + P(math.sin(a) * 70, 210, -math.cos(a) * 70 - 20); rod(tc - UP * 90, tc, 13, BASKET, "there are a hundred and they have got fire", 40); [fill(w, tc + UP * (24 + 36 * m) + X * 9 * (-1) ** m, -Z if m % 2 else X, UP, (40 - 11 * m, 22, 38), W.BLUE if m == 0 else BASKET, "there are a hundred and they have got fire", 446, 1130) for m in range(3)]
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(68 * i, -870, 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (64, 18, 64), W.BLUE if (i + 2 * k) % 5 == 0 else NIGHT, "everybody comes out to look at him", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he looks at you", "his tongue comes right down to here", "you think of all of the things that you have done", "he has got a bundle of sticks", "and some chains", "he has got bells on, great big cow bells", "there are a hundred and they have got fire", "and he has got horns", "limb", "he has got a basket on his back and there is room in it", "one of his feet is a foot and the other one is not", "he is all over fur", "everybody comes out to look at him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "basket": eye([-420, 360, -1200], [0, 60, 0], 84),
    "crowd": eye([560, -520, -1180], [160, -560, -200], 84),
    "face": eye([300, 760, 1000], [0, 300, 0], 92),
}
PARTS = {"nucleus": "Bells", "membrane": "Cliffmonastery", "cytoplasm": ("Ash", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Bee", "Mass", 3), ("Lantern", "Charge", 4))]
HIVES = []
