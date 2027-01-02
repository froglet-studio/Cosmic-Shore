"""They are allowed one day and it had better not rain.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonlyonceayear"
SEED = 3221
NAME = "If It Rains They Have to Wait Until Next Year"
DESCRIPTION = "She was the one who made all the cloth for the sky and he looked after the cows. And they were ever so good at it. And then they met, and they stopped doing it. She did not do any weaving and the cows were everywhere, they were all over the sky. So her dad was cross, and he put a river in between. And it is that white bit, that you can see when there are no lights. And she cried. And he said, all right, once a year, on the seventh of July, if you have done your work. And they went, and there was not a bridge. And she stood on her side and he stood on his side, and they could see each other. And then all the magpies came. All of them, from everywhere. And they made a bridge, they held on to each other, and she walked over on their backs. And that is why they have not got any feathers on their heads. And you write what you want on a bit of paper and you tie it on to a tree. And I put, I hope that it does not rain."
SUBJECT = "Tanabata, the weaver princess Orihime and the cowherd Hikoboshi parted by the Milky Way, bridge of magpies, wishes tied to bamboo"
ORIGIN = {
    "maker": "two people who had stopped doing their work",
    "today": "they are allowed until it gets light",
    "needs": "it not to rain",
}
RIVER, HER, BIRDS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def riv(t, k):                                                           # he put a river in between
        a = -math.pi / 2 + 2.1 * (t - 0.5) * 0.0; y = 920 - 1840 * t
        r = math.sqrt(max(0, 1000 ** 2 - y * y)) * 0.98
        b = math.pi / 2 + 0.75 * math.sin(3.1 * t) + (k - 5) * 0.145
        return P(math.cos(b) * max(r, 200), y, math.sin(b) * max(r, 200))
    for k in range(11):
        for i in range(44):
            t = (i + 0.5 * (k % 2)) / 44; p = riv(t, k); q = np.linalg.norm(p)
            if (i * 3 + k * 5) % 13 == 0 or not 500 < q < 1112: continue
            d = W.unit(riv(min(1, t + 0.01), k) - riv(max(0, t - 0.01), k)); fill(w, p, W.unit(p), d, (64, 7, 44), W.BLUE if (i + 2 * k) % 4 == 0 or k in (0, 10) else RIVER, "he put a river in between", 446, 1130)
    for k in range(5):                                                       # and it comes out underneath, at the front
        for i in range(30):
            t = i / 29; x = (k - 2) * 78 * (1 + 0.5 * t) + 70 * math.sin(4 * t); z = 560 - 1360 * t; p = P(x, -640 - 130 * t + 16 * math.sin(i * 0.9 + k) - (0 if abs(z) > 0 else 0), z)
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, UP + Z * 0.3 * math.cos(i * 0.9 + k), Z, (72, 8, 45), W.BLUE if (i + k) % 4 == 0 else RIVER, "it is that white bit that you can see when there are no lights", 446, 1130)
    for i in range(70):
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; p = riv(t, 10 * ((i * 0.5698) % 1)) * 0.93
        for g in range(4): fill(w, p, W.unit(p), W.tangent_pair(W.unit(p))[0] * math.cos(g * math.pi / 4) + W.tangent_pair(W.unit(p))[1] * math.sin(g * math.pi / 4), (13, 13, 64 if g % 2 else 40), W.BLUE if i % 2 else HER, "it is that white bit that you can see when there are no lights", 446, 1130) if np.linalg.norm(p) > 480 else None
    def arch(t): a = math.pi * (1.0 - t); return P(math.cos(a) * 800, -330 + 860 * math.sin(a), -330 - 60 * math.sin(a))      # and then all the magpies came
    def pie(c, f, up, k, part, op):
        s = W.unit(np.cross(up, f)); u = np.cross(f, s)
        ball(c, (34 * k, 34 * k, 52 * k), BIRDS, part, 17, 13, lambda q: W.BLUE if q @ u < -0.35 else BIRDS); ball(c + f * 58 * k + u * 16 * k, 25 * k, BIRDS, part, 10, 13)
        fill(w, c + f * 96 * k + u * 14 * k, u, f, (14, 14, 28 * k), HER, part, 446, 1130)
        for i in range(3): fill(w, c - f * (66 + 40 * i) * k, u, f, (22 * k, 13, 39 * k), BIRDS if i % 2 == 0 else W.BLUE, part, 446, 1130)
        for g in (-1, 1):
            for i in range(3): fill(w, c + s * g * (44 + 34 * i) * k + u * (12 + op * 15 * i) * k - f * 10 * i * k, u, -f + s * g * 0.5, (33 * k, 13, (74 - 12 * i) * k), W.BLUE if i == 1 else BIRDS, part, 446, 1130)
    n = 19
    for i in range(n):
        for lane in range(3):
            t = (i + 0.5 * (lane % 2)) / (n - 0.5); c = arch(t); d = W.unit(arch(t + 0.01) - arch(t - 0.01)); o = P(0, 0, 1)
            nn = W.unit(np.cross(d, o)); nn = nn if nn[1] > 0 or abs(d[1]) > 0.9 else -nn
            if nn @ P(c[0], c[1] + 330, 0) < 0: nn = -nn
            pie(c + o * (lane - 1) * 122 - nn * 20 * (lane == 1), d if (i + lane) % 2 else d, nn, 1.0, "they made a bridge, they held on to each other", 0.0)
    for i in range(12):                                                      # all of them, from everywhere
        a = i * W.GOLDEN; p = P(math.cos(a) * 760, 620 * (((i * 0.7549) % 1) - 0.3), math.sin(a) * 700)
        if 560 < np.linalg.norm(p) < 1000 and p[2] > -330: pie(p, W.unit(P(0, 640, -330) - p), W.unit(p), 0.95, "from everywhere", 1.0)
    c = arch(0.36) + P(0, 62, 0); f = W.unit(P(0.9, 0, -0.5)); k = 1.55       # she walked over on their backs
    man(w, c, UP, f, HER, k, ((0.95, 0.85), (0.9, 0.75)), 0.3, part="she was the one who made all the cloth for the sky")
    s = np.cross(UP, f)
    for m in range(5):
        r = (34 + 11 * m) * k * 0.8
        for i in range(12):
            a = math.tau * (i + 0.5 * (m % 2)) / 12; v = f * math.cos(a) + s * math.sin(a); p = c + UP * (108 - 21 * m) * k + v * r
            if np.linalg.norm(p) < 1112: fill(w, p, v, UP, (math.tau * r / 12 * 0.92, 13, 31), W.BLUE if m == 4 or i % 4 == 0 else HER, "she was the one who made all the cloth for the sky", 446, 1130)
    for g in (-1, 1):
        for j in range(8):
            p = c + UP * (300 - 14 * j + 20 * math.sin(j)) - f * (40 + 44 * j) + s * g * (50 + 12 * j)
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, UP, -f + UP * 0.4 * math.cos(j), (38, 13, 44), W.BLUE if j % 3 == 0 else HER, "she was the one who made all the cloth for the sky", 446, 1130)
    for g in (-1, 1): ball(c + UP * 1.55 * 212 + s * 26 * g, 20, HER, "she was the one who made all the cloth for the sky", 8, 13)
    c = arch(0.66) + P(0, 62, 0); f = W.unit(P(-0.9, 0, -0.5))
    man(w, c, UP, f, RIVER, 1.6, ((0.95, 0.85), (0.9, 0.75)), 0.3, hat=W.BLUE, part="he looked after the cows")
    for (x, z, tt) in ((700, -430, 0.3), (560, -650, -0.4), (820, -170, 0.0)):      # the cows were everywhere
        p = P(x, -640, z); p = p * min(1, 1030 / np.linalg.norm(p))
        beast(w, p, UP, W.unit(P(-0.8, 0, tt - 0.3)), W.BLUE, 1.35, legs=44, neck=(34, 8), ears=12, nose=28, tail=((-14, -14), (-18, -46)), horns=None, trim=HER, part="the cows were everywhere", head_turn=0.0)
    lm = P(-690, -700, -420)                                                  # she did not do any weaving
    for g in (-1, 1): 
        for m in range(6): fill(w, lm + P(130 * g, 46 * m - 60, 0), X * g, UP, (40, 34, 44), W.BLUE if m % 3 == 0 else HER, "she did not do any weaving", 446, 1130) if np.linalg.norm(lm + P(130 * g, 46 * m - 60, 0)) < 1100 else None
    for i in range(-3, 4):
        for m in range(5): fill(w, lm + P(34 * i, 170 - 42 * m, -6 - 14 * m), -Z, UP, (31, 13, 40), RIVER if (i + m) % 2 else W.BLUE, "she did not do any weaving", 446, 1130)
    for (x, z, n0) in ((-420, -700, 0), (330, -820, 1)):                      # you write what you want on a bit of paper
        b = P(x, -800, z); b = b * min(1, 1060 / np.linalg.norm(b))
        for m in range(8): fill(w, b + P(3 * m * m * (1 if n0 else -1) * 0.5, 56 * m, 0), Z, UP, (26, 26, 52), W.BLUE if m % 2 else BIRDS, "you tie it on to a tree", 446, 1130)
        for m in range(3, 8):
            for g in (-1, 1):
                q = b + P(3 * m * m * (1 if n0 else -1) * 0.5 + g * 34, 56 * m + 14, 0)
                for j in range(3): fill(w, q + P(g * 34 * j, 12 * j - 5 * j * j, 0), UP, X * g + UP * (0.3 - 0.3 * j), (18, 13, 38), BIRDS, "you tie it on to a tree", 446, 1130)
                fill(w, q + P(g * 74, -62, 0), -Z, UP, (28, 13, 84), (HER, W.BLUE, RIVER)[(m + g) % 3], "you write what you want on a bit of paper", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you write what you want on a bit of paper", "she was the one who made all the cloth for the sky", "he looked after the cows", "limb", "they made a bridge, they held on to each other", "from everywhere", "the cows were everywhere", "she did not do any weaving", "you tie it on to a tree", "it is that white bit that you can see when there are no lights", "he put a river in between")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([120, 640, -1160], [0, 420, -200], 82),
    "under": eye([-260, -420, -1290], [0, -60, 0], 94),
    "river": eye([420, 420, 1060], [0, 0, 0], 100),
}
PARTS = {"nucleus": "Overitwent", "membrane": "Bamboo", "cytoplasm": ("Star", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Space", 5), ("Snakefly", "Charge", 4), ("Sagittarius", "Mass", 4), ("Samara", "Space", 4), ("Quetzalcoatlus", "Time", 2))]
HIVES = []
