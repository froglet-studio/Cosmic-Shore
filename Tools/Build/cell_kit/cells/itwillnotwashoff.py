"""It is a bunch of keys and there is one that she must not use.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwillnotwashoff"
SEED = 3194
NAME = "He Said All of Them but That One"
DESCRIPTION = "He had a very big house, and he had gold plates, and he had a blue beard. And it was really blue. And he had been married before, and nobody knew where they had gone. And he said, I have to go away for six weeks, and here are all of the keys. This one is for the plates, and these are for the boxes with the money in. And this little one is for the little room at the end of the corridor. And you can go in all of them, but you are not to go in there. And why did he tell her, then. She would not have even known. And everybody came round and they were all looking in the cupboards, and she was not listening, she went down the back stairs so fast that she nearly broke her neck. And she opened it. And I know what was in it but I am not supposed to know. And she dropped the key. And it had got a mark on it, and she washed it, and she did it with sand. And it came off of one side, and it came up on the other. And he came home the same night. And her sister was up at the top of the tower, and she said, can you see anybody coming. And it was only the dust. And then it was only some sheep. And I know where my mum keeps the presents. I have only looked once."
SUBJECT = "Bluebeard, Charles Perrault, forbidden chamber, stained key, sister Anne on the tower"
ORIGIN = {
    "maker": "somebody who said not to",
    "today": "she has washed it and it is still there",
    "needs": "somebody coming, and not just the sheep",
}
DOOR, KEYS, BEARD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(-10, 11):                                                 # you are not to go in there
        for m in range(29):
            x = 66 * i; y = -930 + 62 * m
            top = 430 + math.sqrt(max(0, 700 ** 2 - x * x)) * 0.62
            if y > top:
                continue
            hole = math.hypot(x, y - 60) < 420 or (y < 60 and y > -640 and abs(x) < 150 + 0.33 * (60 - y))
            if hole:
                continue
            z = -330 + 0.0002 * x * x
            q = P(x, y, z)
            if 470 < np.linalg.norm(q) < 1112:
                iron = m in (4, 5, 24)
                fill(w, q, -Z, UP, (61, 44, 58), (W.BLUE if i % 2 else KEYS) if iron else (W.BLUE if (i * 7 + (m // 5) * 3) % 11 == 0 else DOOR), "you are not to go in there", 446, 1130)
    ol = [P(math.sin(a) * 430, 60 + math.cos(a) * 430, 0) for a in np.linspace(-2.75, 2.75, 30)]
    ol += [P(165 + (385 - 165) * t, -340 - 310 * t, 0) for t in np.linspace(0.05, 1, 6)] + [P(385 - 770 * t, -668, 0) for t in np.linspace(0.05, 0.95, 11)] + [P(-385 + (385 - 165) * t, -650 + 310 * t, 0) for t in np.linspace(0, 0.95, 6)]
    for i, p in enumerate(ol):                                               # it is the little room at the end
        nx = ol[(i + 1) % len(ol)] - ol[i - 1]
        fill(w, p - Z * 372, P(p[0], p[1] - 60, -400), nx, (60, 46, 66), W.BLUE if i % 4 == 0 else KEYS, "it is the little room at the end", 446, 1130)
    def key(c, d, n, k, dm, bit=3, stain=False):                             # here are all of the keys
        d = W.unit(d); n = W.unit(n - d * (n @ d)); s = np.cross(d, n)
        for i in range(14):
            a = math.tau * i / 14
            fill(w, c + (d * math.cos(a) + s * math.sin(a)) * 62 * k, d * math.cos(a) + s * math.sin(a), n, (26 * k, 24 * k, 25 * k), dm if i % 5 else W.BLUE, "here are all of the keys", 446, 1130)
        L = round(6 + 2 * k)
        for i in range(L):
            red = stain and i > L - 4
            fill(w, c + d * (86 + 36 * i) * k, n, d, (30 * k, 28 * k, 33 * k), BEARD if red else dm if i % 4 else W.BLUE, "it will not wash off" if red else "here are all of the keys", 446, 1130)
        for j in range(bit):
            for m in range(2 + (j % 2)):
                fill(w, c + d * (86 + 36 * (L - 1 - 1.3 * j)) * k + s * (30 + 28 * m) * k, n, s, (28 * k, 22 * k, 27 * k), BEARD if stain and j == 0 else dm, "it will not wash off" if stain and j == 0 else "here are all of the keys", 446, 1130)
    rc = P(-600, 330, -500)
    for i in range(30):
        a = math.tau * i / 30
        fill(w, rc + P(math.cos(a) * 190, math.sin(a) * 190, 24 * math.sin(2 * a)), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (30, 30, 37), W.BLUE if i % 5 == 0 else KEYS, "here are all of the keys", 446, 1130)
    for j, a in enumerate((-2.35, -1.95, -1.57, -1.15, -0.72)):
        d = P(math.cos(a) * 0.55, math.sin(a), 0.10 * (j - 2))
        key(rc + P(math.cos(a) * 190, math.sin(a) * 190, 0) + d * 60, d, P(0.3, 0, -1) if j % 2 else P(1, 0, -0.5), 1.0 + 0.2 * (j % 2), KEYS if j != 3 else DOOR)
    key(P(120, -560, -740), P(0.88, 0.25, -0.1), P(0, 0.2, -1), 1.15, KEYS, 3, True)              # and it had got a mark on it
    c = P(-70, -890, -620); f = W.unit(P(0.55, 0, -0.8)); s = np.cross(UP, f)                     # she dropped it
    man(w, c, UP, f, KEYS, 1.85, ((0.8, 0.9), (0.6, 1.0)), 0.3, part="she did it with sand")
    for m in range(5):
        r = 62 + 21 * m
        for i in range(13):
            a = math.tau * (i + 0.5 * (m % 2)) / 13; v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (190 - 42 * m) + v * r, v, UP, (math.tau * r / 13 * 0.92, 15, 40), W.BLUE if m == 4 or (i + m) % 4 == 0 else KEYS, "she did it with sand", 446, 1130)
    c = P(640, -880, -300); f = W.unit(P(-0.55, 0, -0.8)); s = np.cross(UP, f)                    # and it was really blue
    man(w, c, UP, f, DOOR, 4.3, ((0.5, 0.0), (0.7, 0.5)), 0.15, part="he came home the same night")
    hd = c + UP * 4.3 * 186
    for m in range(10):
        for i in range(-4, 5):
            if abs(i) > 4.4 - 0.40 * m + (0.6 if m < 2 else 0):
                continue
            q = hd + f * (126 + 8 * m - 7 * i * i * 0.5) + s * i * 34 - UP * (46 + 44 * m) + s * 14 * math.sin(m + i)
            if np.linalg.norm(q) < 1112:
                fill(w, q, f + s * 0.2 * i, UP + s * 0.2 * math.sin(m + i), (32, 24, 46), W.BLUE if (i + m) % 5 == 0 else BEARD, "and it was really blue", 446, 1130)
    for e in (-1, 1):
        for i in range(5):
            fill(w, hd + f * 134 + s * e * (22 + 26 * i) - UP * (28 - 8 * i), f, s * e + UP * 0.4, (24, 24, 28), BEARD, "and it was really blue", 446, 1130)
            fill(w, hd + f * 128 + s * e * (18 + 17 * i) + UP * (54 + 4 * i), f, s, (18, 24, 18), BEARD, "and it was really blue", 446, 1130) if i < 4 else None
        fill(w, hd + f * 134 + s * e * 48 + UP * 20, f, UP, (28, 24, 26), W.BLUE, "he came home the same night", 446, 1130)
    for m in range(4):
        for i in range(14):
            a = math.tau * i / 14; v = f * math.cos(a) + s * math.sin(a); r = 124 + 16 * m
            q = hd + UP * (74 + 34 * m) + v * r
            if np.linalg.norm(q) < 1112:
                fill(w, q, v, UP, (math.tau * r / 14 * 0.92, 18, 34), W.BLUE if m == 0 else DOOR, "he came home the same night", 446, 1130)
    for m in range(6):
        for i in range(-4, 5):
            q = c - f * (130 + 12 * m) + s * i * (46 + 8 * m) + UP * (640 - 98 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, -f + s * 0.15 * i, UP, (44 + 7 * m, 16, 92), W.BLUE if abs(i) == 4 or (i + m) % 5 == 0 else BEARD, "he came home the same night", 446, 1130)
    t0 = P(-640, 0, 360)                                                     # her sister was up at the top of the tower
    for m in range(24):
        y = -870 + 62 * m
        for i in range(14):
            a = math.tau * (i + 0.5 * (m % 2)) / 14; r = 150 + (26 if m > 21 else 0)
            q = P(-640 + math.cos(a) * r, y, 360 + math.sin(a) * r)
            if m == 23 and i % 2: continue
            if np.linalg.norm(q) < 1112:
                fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / 14 * 0.92, 24, 57), W.BLUE if (i * 3 + m * 5) % 13 == 0 else BEARD, "can you see anybody coming", 446, 1130)
    man(w, P(-640, 560, 330), UP, P(-0.8, 0, -0.4), KEYS, 1.1, ((0.8, 1.2), (0.4, 0.2)), 0.1, part="can you see anybody coming")
    for n in range(7):                                                       # it was only some sheep
        a = 2.5 + 0.26 * n
        q = P(math.cos(a) * 850, -560 + 30 * math.sin(3 * n), math.sin(a) * 700)
        q = q * min(1, 1050 / np.linalg.norm(q))
        ball(q, (52, 40, 40), W.BLUE, "it was only some sheep", 26, 13)
        fill(w, q + P(-60, 14, 0), X, UP, (30, 24, 34), BEARD, "it was only some sheep", 446, 1130)
        for e in (-1, 1):
            fill(w, q + P(26 * e, -54, 0), X, UP, (14, 14, 34), DOOR, "it was only some sheep", 446, 1130)
    for i in range(-13, 14):
        for k in range(-8, 5):
            q = P(66 * i, -960, 66 * k - 60)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP, X, (62, 14, 62), W.BLUE if (i + k) % 2 else DOOR, "at the end of the corridor", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it will not wash off", "here are all of the keys", "she did it with sand", "and it was really blue", "limb", "can you see anybody coming", "it was only some sheep", "he came home the same night", "it is the little room at the end", "you are not to go in there", "at the end of the corridor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "key": eye([180, -420, -1320], [140, -600, -500], 80),
    "him": eye([560, 200, -1240], [520, -60, -200], 88),
    "ring": eye([-760, 160, -1120], [-420, 60, -200], 88),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Keys", "cytoplasm": ("Key", "even"), "sky": "Galleries"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.65},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Charge", 2), ("Meleagris", "Time", 4), ("Fennec", "Space", 4), ("SandDollar", "Mass", 4), ("DesertLocust", "Mass", 4))]
HIVES = []
