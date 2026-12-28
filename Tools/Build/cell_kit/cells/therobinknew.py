"""It is a door and it has got leaves all over it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therobinknew"
SEED = 3196
NAME = "Nobody Had Been In for Ten Years"
DESCRIPTION = "There was a wall and there was not a door in it. And she had walked right round it. She was a very cross girl, and she had not got anybody, and it was a massive house, and there was somebody crying in it at night and they said that it was the wind. And the gardener said that there was a door, but you are not to go poking your nose in. And the robin was on the other side of it. And it hopped along, and it sat on some earth, and there was a bit of metal sticking up. And it was a key. And then it was days. And then it was windy, and it blew all of the ivy sideways, and there was a doorknob, right there under her hand. And she looked behind her and nobody was coming. And it was all grey inside. It was roses, and they had climbed up over everything and they had let go of the wall and they hung down like curtains, and you could not tell if it was all dead. And she got down on her knees. And there were little green points. And she did not tell anybody, she only moved the grass, so that they could breathe. There is a bit behind the garages, and I am not telling you which garages."
SUBJECT = "The Secret Garden, Frances Hodgson Burnett, key dug up by the robin, door under the ivy, grey climbing roses"
ORIGIN = {
    "maker": "a lady who used to sit in it",
    "today": "there are little green points",
    "needs": "it to be let alone, and somebody who will not",
}
ROSE, WALL, IVY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def cane(a0, tw, y0, r1, ph):                                            # they had climbed up over everything
        pts = []
        for i in range(9):
            t = i / 8
            a = a0 + tw * t
            y = y0 + (980 - y0) * math.sin(math.pi * 0.5 * min(1, t * 1.35)) - 900 * max(0, t - 0.62) ** 1.4 * 1.5
            r = r1 - 250 * math.sin(math.pi * t) + 40 * math.sin(5 * t + ph)
            q = P(math.cos(a) * r, y, math.sin(a) * r)
            n = np.linalg.norm(q)
            pts.append(q * min(1, 1030 / n) if n > 560 else q * 560 / n)
        return pts
    for k in range(9):
        a0 = math.tau * k / 9 + 0.18
        c = cane(a0, 0.95 if k % 2 else -0.8, -860, 800, k)
        tube(w, c, [44, 40, 36, 34, 32, 28, 24, 20, 15], ROSE, "they had climbed up over everything", 7, 48, lambda t, g: W.BLUE if g % 4 == 0 else ROSE)
        for i in range(17):
            t = 1.0 + 6.6 * (i + 0.5) / 17; j = int(t); q = c[j] * (1 - t + j) + c[j + 1] * (t - j)
            v = W.unit(P(math.sin(3 * i + k), 0.4 * math.cos(2 * i), math.cos(3 * i + k)))
            fill(w, q + v * 52, W.tangent_pair(v)[0], v, (14, 14, 40), W.BLUE, "they had climbed up over everything", 446, 1130)
            if i % 4 == 1:                                                   # you could not tell if it was all dead
                for m in range(3):
                    for g in range(5 + m):
                        a = math.tau * g / (5 + m) + m
                        x, y = W.tangent_pair(v); o = x * math.cos(a) + y * math.sin(a)
                        p = q + v * (66 + 10 * m) + o * (12 + 19 * m)
                        if 480 < np.linalg.norm(p) < 1112:
                            fill(w, p, v + o * 0.5 * (2 - m), o, (28, 13, 32), W.BLUE if m == 2 and g % 2 else ROSE, "you could not tell if it was all dead", 446, 1130)
        for i in range(9):                                                   # they hung down like curtains
            q = c[8] + P(24 * math.sin(2 * i), -46 * i, 20 * math.cos(2 * i))
            if 520 < np.linalg.norm(q) < 1112:
                fill(w, q, P(math.cos(i), 0, math.sin(i)), UP, (26, 13, 42), W.BLUE if i % 3 == 0 else ROSE, "they hung down like curtains", 446, 1130)
    R = 880                                                                  # there was a wall and there was not a door in it
    for i in range(72):
        a = math.tau * i / 72
        for m in range(8):
            aa = a + 0.043 * (m % 2)
            d0 = abs((aa + 1.30 + math.pi) % math.tau - math.pi)
            y = -850 + 58 * m
            rr = math.sqrt(max(0, 1095 ** 2 - y * y)) if y < -560 else 930
            rr = min(rr, 900)
            if d0 < 0.15 and y < -560 or (m > 5 and -2.6 < ((aa + math.pi) % math.tau - math.pi) < -0.5 and m > 6):
                continue
            q = P(math.cos(aa) * rr, y, math.sin(aa) * rr)
            if np.linalg.norm(q) < 1118:
                fill(w, q, P(math.cos(aa), 0, math.sin(aa)), UP, (72, 40, 53), W.BLUE if (3 * i + 7 * m) % 12 == 0 or m == 7 else WALL, "there was a wall all the way round", 446, 1130)
    da = -1.30; o = P(math.cos(da), 0, math.sin(da)); tg = P(-math.sin(da), 0, math.cos(da))
    hinge = o * 700 - tg * 118 - UP * 0                                      # and there was a doorknob, right there
    dd = W.unit(tg * 0.45 - o * 0.9); dn = np.cross(UP, dd)
    for i in range(5):
        for m in range(7):
            q = hinge + dd * (26 + 48 * i) + UP * (-850 + 48 * m + (14 * (2 - abs(i - 2)) if m == 6 else 0))
            if np.linalg.norm(q) < 1118:
                fill(w, q, dn, UP, (44, 26, 45), W.BLUE if m in (1, 5) else IVY if i % 2 else WALL, "nobody had been in for ten years", 446, 1130)
    ball(hinge + dd * 210 + UP * -700 + dn * 40, 26, WALL, "nobody had been in for ten years", 18, 12)
    for i in range(330):                                                     # it blew all of the ivy sideways
        a = -1.57 + 2.5 * (((i * 0.7549) % 1) - 0.5) * 2 * 0.8
        t = (i * 0.5698) % 1
        d0 = abs(a - da)
        y = -420 - 420 * t * (0.6 + 0.4 * math.sin(5 * a))
        if d0 < 0.13 and y < -560: continue
        rr = min(900, math.sqrt(max(0, 1095 ** 2 - y * y))) + 34 if y > -640 else math.sqrt(max(0, 1095 ** 2 - y * y)) + 12
        q = P(math.cos(a) * rr, y, math.sin(a) * rr)
        if np.linalg.norm(q) < 1122:
            v = P(math.cos(a), 0.3 + 0.3 * math.sin(i), math.sin(a))
            fill(w, q, v, P(-math.sin(a), 0.5 * math.sin(2 * i), math.cos(a)), (44, 13, 50), W.BLUE if i % 6 == 0 else IVY, "it blew all of the ivy sideways", 446, 1130)
    c = P(-160, -830, -420); f = W.unit(P(0.7, 0, -0.5)); s = np.cross(UP, f)  # she only moved the grass so that they could breathe
    sit(w, c + UP * 60, f, WALL, 1.9, ((0.9, -0.2), (0.7, -0.4)), "she got down on her knees")
    for m in range(4):
        for i in range(14):
            a = math.tau * i / 14; v = f * math.cos(a) + s * math.sin(a); r = 74 + 30 * m
            fill(w, c + UP * (150 - 38 * m) + v * r, v + UP * 0.6, UP - v * 0.6, (math.tau * r / 14 * 0.92, 15, 44), W.BLUE if m == 3 or (i + m) % 4 == 0 else WALL, "she got down on her knees", 446, 1130)
    for i in range(46):                                                      # and there were little green points
        g = i * W.GOLDEN; r = 34 * math.sqrt(i + 0.5)
        q = P(160 + r * math.cos(g), -850, -430 + r * math.sin(g) * 0.8)
        for m in range(2 + i % 2):
            e = P(math.cos(2.1 * m + i), 0, math.sin(2.1 * m + i))
            fill(w, q + e * 16 + UP * 34, e, UP + e * 0.35, (17, 13, 74), IVY if m else W.BLUE, "there were little green points", 446, 1130)
    sp = P(470, -860, -470)                                                  # and the robin was on the other side of it
    rod(sp, sp + UP * 330, 24, W.BLUE, "the robin knew", 44)
    for i in range(-1, 2):
        fill(w, sp + UP * 344 + X * 32 * i, UP, X, (26, 26, 30), WALL, "the robin knew", 446, 1130)
        for m in range(2):
            fill(w, sp + X * 34 * i - UP * (0 - 40 * m), Z, UP, (31, 16, 38), W.BLUE if m else WALL, "the robin knew", 446, 1130)
    rb = sp + UP * 420
    ball(rb, (58, 54, 62), WALL, "the robin knew", 26, 13, lambda q: ROSE if q[2] < -0.15 and q[1] > -0.5 else W.BLUE if q[1] < -0.5 else WALL)
    ball(rb + P(-10, 62, -24), 36, ROSE, "the robin knew", 20, 13)
    fill(w, rb + P(-14, 62, -76), UP, Z, (14, 14, 30), W.BLUE, "the robin knew", 446, 1130)
    for i in range(4):
        fill(w, rb + P(0, 6 + 14 * i, 66 + 28 * i), UP, Z, (26, 13, 30), WALL if i % 2 else W.BLUE, "the robin knew", 446, 1130)
    ky = P(640, -780, -330); d = W.unit(P(0.5, 0.75, -0.2)); n = P(0.2, 0, -1)                    # and it was a key
    for i in range(12):
        a = math.tau * i / 12; e = np.cross(d, W.unit(n - d * (n @ d)))
        fill(w, ky + d * 210 + (d * math.cos(a) + e * math.sin(a)) * 60, d * math.cos(a) + e * math.sin(a), n, (26, 24, 26), W.BLUE if i % 3 == 0 else WALL, "there was a bit of metal sticking up", 446, 1130)
    for i in range(5):
        fill(w, ky + d * (130 - 36 * i), n, d, (28, 26, 33), WALL if i % 2 else W.BLUE, "there was a bit of metal sticking up", 446, 1130)
    for i in range(-15, 16):                                                 # it was all grey inside
        for k in range(-15, 16):
            q = P(60 * i, 0, 60 * k); r = math.hypot(q[0], q[2])
            if r < 640:
                q[1] = -895 + 18 * math.sin(q[0] / 70) * math.cos(q[2] / 90)
                path = abs(q[0] + 0.28 * q[2]) < 62
                fill(w, q, UP, X, (56, 20, 56), WALL if path else W.BLUE if (i * 3 + k) % 5 < 2 else IVY, "it was all grey inside", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were little green points", "the robin knew", "she got down on her knees", "there was a bit of metal sticking up", "limb", "nobody had been in for ten years", "they had climbed up over everything", "you could not tell if it was all dead", "they hung down like curtains", "it blew all of the ivy sideways", "there was a wall all the way round", "it was all grey inside")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([420, -360, -1300], [200, -640, -500], 84),
    "her": eye([160, -300, -1100], [-60, -720, -300], 84),
    "in": eye([-900, 420, -620], [0, 0, 0], 102),
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Ivy", "cytoplasm": ("Rose", "even"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("Lacewing", "Space", 5), ("Squirrel", "Mass", 3), ("Ladybird", "Time", 4), ("Fox", "Time", 2))]
HIVES = []
