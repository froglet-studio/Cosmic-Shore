"""It is a field and there are people coming up in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hethrewastone"
SEED = 3199
NAME = "They Did Not Know Who Had Done It"
DESCRIPTION = "He wanted the gold wool, and the king said, all right, you can have it, only you have to do some jobs. And they were not proper jobs. There were two bulls and they had brass feet and fire came out of their noses, and he had to plough a field with them. And he did, because a girl had given him some cream, and it did not burn. And then he had to plant it. And it was a helmet full of teeth. And they were a dragon's. And he went along and he dropped them in the lines like when we did the beans. And he looked behind him. And there was a point sticking up, and it was a spear. And there was a helmet, and there were shoulders, and they were all coming up at once, they were shaking the mud off, there was a whole field of them and they had got swords. And they were looking at him. And he remembered what she said. And he picked up a stone, and he threw it, right in the middle. And one of them said, who threw that. And another one said, well it was not me. And they had a fight, and it was all of them, and some of them were only up to their knees. That happened at my cousin's, with a bread roll."
SUBJECT = "Jason and the dragon's teeth, armed men growing out of the ploughed field, fire-breathing bronze bulls, Medea's ointment"
ORIGIN = {
    "maker": "a helmet full of teeth",
    "today": "they are up to their knees",
    "needs": "to know who threw that",
}
HELM, EARTH, MEN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for m in range(25):                                                      # there was a helmet and it was coming up
        y = 760 - 58 * m
        t = m / 24
        rx = 520 * math.sqrt(max(0.04, 1 - max(0, (y - 120) / 660) ** 2)) + (0 if y > -300 else 0.16 * (-300 - y))
        rz = rx * 1.06
        n = max(8, round(math.tau * rx / 80))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            v = P(math.cos(a), 0, math.sin(a))
            q = P(v[0] * rx, y, v[2] * rz)
            if q[2] < -120:
                ey = math.hypot((abs(q[0]) - 205) / 200, (y - 60) / 175) < 1
                slit = abs(q[0]) < 78 + 0.10 * (60 - y) and y < -110
                if ey or slit: continue
            if q[2] > 0 and y < -640: continue
            if 465 < np.linalg.norm(q) < 1112:
                fill(w, q, P(v[0], 0.6 * max(0, y - 120) / 660, v[2]), UP, (math.tau * rx / n * 0.94, 13, 54), W.BLUE if (i * 5 + m * 3) % 17 == 0 else HELM, "there was a helmet and there was a point sticking up", 446, 1130)
    for e in (-1, 1):                                                        # and they were looking at him
        for i in range(26):
            a = math.tau * i / 26
            q = P(e * 205 + math.cos(a) * 205, 60 + math.sin(a) * 180, 0)
            q[2] = -math.sqrt(max(0.05, 1 - (q[0] / 540) ** 2)) * 565 - 6
            fill(w, q, P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1), P(-math.sin(a), 0.88 * math.cos(a), 0), (34, 38, 46), W.BLUE if i % 4 == 0 else MEN, "they were all looking at him", 446, 1130)
        for m in range(10):
            q = P(e * (100 + 7 * m), -170 - 54 * m, -590 + 4 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, P(e * 0.3, 0, -1), UP, (34, 40, 50), W.BLUE if m % 3 == 0 else MEN, "they were all looking at him", 446, 1130)
    for m in range(8):
        fill(w, P(0, 250 - 52 * m, -590 - 8 * m), -Z, UP, (54 + 3 * m, 44, 48), W.BLUE if m == 7 else HELM, "there was a helmet and there was a point sticking up", 446, 1130)
    for i in range(27):                                                      # with a brush on the top
        a = -1.15 + 2.55 * i / 26
        d = P(0, math.cos(a), math.sin(a))
        r0 = 1 / math.sqrt((math.cos(a) / 790) ** 2 + (math.sin(a) / 620) ** 2)
        for m in range(4):
            q = d * (r0 + 40 + 52 * m)
            if np.linalg.norm(q) < 1112:
                fill(w, q, X, d, (52, 58 - 9 * m, 49), W.BLUE if m == 0 else MEN if i % 3 else HELM, "it had got a brush on the top", 446, 1130)
    def half(c, k, f, dm, depth, up=1.4):                                    # and there were shoulders, and they were all coming up at once
        f = W.unit(f); s = np.cross(UP, f)
        g = lambda y: c + UP * (y - depth) * k
        for y in range(96, 176, 22):
            if y > depth:
                for i in range(8):
                    a = math.tau * i / 8; v = f * math.cos(a) * 0.75 + s * math.sin(a)
                    fill(w, g(y) + v * (30 + 0.12 * (y - 96)) * k, v, UP, (23 * k, 14, 20 * k), W.BLUE if y == 140 and i % 2 else dm, "they were all coming up at once", 446, 1130)
        h = g(202)
        for q in W.fibonacci(34):
            if not (q @ f > 0.62 and abs(q[1]) < 0.45):
                fill(w, h + q * 30 * k, q, W.tangent_pair(q)[0], (19 * k, 13, 19 * k), HELM if q[1] > -0.1 else dm, "they were all coming up at once", 446, 1130)
        for i in range(6):
            a = -0.8 + 1.8 * i / 5
            fill(w, h + (UP * math.cos(a) - f * math.sin(a)) * 47 * k, s, UP * math.cos(a) - f * math.sin(a), (17 * k, 13, 24 * k), W.BLUE if i % 2 else MEN, "they were all coming up at once", 446, 1130)
        T.limb(w, [g(168) + s * 40 * k, g(176) + s * 58 * k + f * 24 * k, g(168 + 40 * up) + s * 56 * k + f * 34 * k], 14 * k, dm, 22 * k)
        T.limb(w, [g(168) - s * 40 * k, g(140) - s * 58 * k + f * 24 * k, g(136) - s * 40 * k + f * 56 * k], 14 * k, dm, 22 * k)
        p = g(168 + 40 * up) + s * 56 * k + f * 34 * k
        rod(p - UP * 90 * k, p + UP * 170 * k, 14, W.BLUE, "there was a point sticking up", 44)
        fill(w, p + UP * 194 * k, f, UP, (28, 14, 52), HELM, "there was a point sticking up", 446, 1130)
        for i in range(12):                                                  # they were shaking the mud off
            a = math.tau * i / 12; v = P(math.cos(a), 0, math.sin(a))
            fill(w, c + v * (62 + 14 * (i % 2)) * k + UP * 10, v + UP * 0.9, UP - v, (32 * k, 20, 36 * k), W.BLUE if i % 4 == 0 else EARTH, "they were shaking the mud off", 446, 1130)
    men = [(-640, -380, 1.35, 60), (-400, -620, 1.45, 100), (-110, -720, 1.2, 150), (620, -420, 1.35, 90), (760, -60, 1.3, 40), (-790, 0, 1.3, 80), (-600, 430, 1.4, 60), (560, 480, 1.4, 100), (0, 700, 1.4, 60)]
    for n, (x, z, k, dp) in enumerate(men):
        q = P(x, -800, z); q = q * min(1, 1040 / np.linalg.norm(q))
        half(q, k, P(-x * 0.4 + 330, 0, -500 - z * 0.3), MEN, dp, 1.3 - 0.3 * (n % 2))
    js = P(330, -850, -600); f = W.unit(P(-0.6, 0, 0.5))                       # and he picked up a stone and he threw it
    man(w, js, UP, f, HELM, 1.7, ((0.2, 1.5), (0.8, 0.2)), 0.7, part="he threw it right in the middle")
    st = js + UP * 520 + f * 60
    ball(st, 52, W.BLUE, "he threw it right in the middle", 24, 14, lambda q: EARTH if q[0] > 0 else W.BLUE)
    for i in range(7):
        a = math.tau * i / 7                                                 # and there was a spare one
        fill(w, js - f * 60 + P(math.cos(a) * 20, 1.7 * 120, math.sin(a) * 20), P(math.cos(a), 0, math.sin(a)), UP, (22, 13, 60), W.BLUE if i % 3 else HELM, "he threw it right in the middle", 446, 1130)
    for e in (-1, 1):                                                        # there were two bulls and fire came out of their noses
        c = P(e * 790, -560, 330) if e > 0 else P(-770, -560, 330)
        f = W.unit(P(-e * 0.35, 0, -1)); s = np.cross(UP, f)
        for i in range(5):
            fill(w, c + P(0, -110 + 0 * i, -80 + 62 * i), UP, Z, (150, 60, 58), W.BLUE if i % 2 else EARTH, "there were two bulls", 446, 1130)
        beast(w, c - UP * 70, UP, f, EARTH, 2.0, legs=62, neck=(54, 24), ears=20, nose=44, tail=((-22, -10), (-26, -60)), horns=None, trim=HELM, part="there were two bulls", head_turn=0.0)
        h = c + UP * 2.0 * (110 + 24) - UP * 70 + f * 2.0 * 104
        for g in (-1, 1):
            for i in range(5):
                q = h + s * g * (44 + 28 * i) + UP * (40 + 9 * i * i)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, f, s * g + UP * 0.35 * i, (26 - 4 * i, 20, 34), W.BLUE, "there were two bulls", 446, 1130)
        for i in range(24):
            t = (i + 0.5) / 24; a = i * W.GOLDEN; r = 14 + 84 * t
            q = h + f * (110 + 280 * t) - UP * 30 + (s * math.cos(a) + UP * math.sin(a)) * r
            if 480 < np.linalg.norm(q) < 1112:
                fill(w, q, s * math.cos(a) + UP * math.sin(a), f, (28, 14, 60), W.BLUE if i % 5 == 0 else HELM, "fire came out of their noses", 446, 1130)
    for i in range(-15, 16):                                                 # in the lines, like when we did the beans
        for k in range(-15, 16):
            q = P(60 * i, 0, 60 * k)
            ph = q[0] / 34 + 0.002 * q[2]
            q[1] = -905 + 30 * math.sin(ph * 0.9)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP - X * 0.7 * math.cos(ph * 0.9), Z, (54, 24, 56), W.BLUE if math.sin(ph * 0.9) > 0.75 else EARTH, "in the lines, like when we did the beans", 446, 1130)
    for i in range(16):                                                      # and they were a dragon's
        q = P(-330 + 60 * (i % 8), -846, -480 - 150 * (i // 8))
        fill(w, q, P(0.2, 0, -1), UP + X * 0.2, (24, 20, 48), W.BLUE, "they were a dragon's", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were a dragon's", "he threw it right in the middle", "there was a point sticking up", "they were all coming up at once", "limb", "they were all looking at him", "it had got a brush on the top", "fire came out of their noses", "there were two bulls", "there was a helmet and there was a point sticking up", "they were shaking the mud off", "in the lines, like when we did the beans")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([420, -480, -1290], [240, -640, -400], 84),
    "men": eye([-760, -420, -1010], [-360, -660, -200], 90),
    "bull": eye([1010, -120, -640], [560, -420, 200], 92),
}
PARTS = {"nucleus": "Shattered", "membrane": "Swords", "cytoplasm": ("Tooth", "even"), "sky": "Somewhereelse"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 5), ("Ant", "Mass", 4), ("Swift", "Space", 3))]
HIVES = []
