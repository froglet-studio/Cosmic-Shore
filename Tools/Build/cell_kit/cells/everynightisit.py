"""It is a very good dinner and somebody is coming.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everynightisit"
SEED = 3118
NAME = "He Said You Get Used to the Cat"
DESCRIPTION = "He came to stay. He was from the town and he had very good whiskers. And his cousin gave him what there was, it was a bean and a bit of bacon and some of a pea. And he said, how do you live like this. You come to me. So they went, it was dark, and they went in under the door. And it was a big house and they had just had a party and nobody had cleared up. And there was jelly. There was cake as big as a church, and there was a whole cheese, and they sat on the cloth. And there was a noise. And he said, quick. And it was dogs, or it was a cat, it depends who is reading it. And they were in a hole and their hearts were going like anything. And the country one got her hat on. And he said, you have not had any pudding! And she said, does that happen every night? And he said, well yes. And she said, I will have my bean. And they did look. They got some mice out of the park in New York and they got some from the country. And they were not the same any more, not inside. The town ones had got better at chips. They really had, they had got better at fat, it was in the part of them that says how to be a mouse. So he was not showing off. It had been so long that he could not have gone back to a bean. And I think about her going home in the dark, all that way with her little bag."
SUBJECT = "The Town Mouse and the Country Mouse, Aesop, feast on a table, urban evolution of white-footed mice in New York"
ORIGIN = {
    "maker": "a party, and nobody had cleared up",
    "today": "there has been a noise",
    "needs": "a hole, quite near",
}
TOWN, CAT, CHEESE = W.TEAMS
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

    H = 330                                                                  # there was a whole cheese
    n = 62
    for i in range(n):
        a = math.tau * i / n
        v = P(math.cos(a), 0, math.sin(a))
        cut = -2.15 < math.atan2(v[2], v[0]) < -0.98
        if cut:
            continue
        for j in range(9):
            y = -H + 60 * j
            hole = (math.sin(3.1 * i / n * 9 + 1) * math.sin(j * 1.35 + 0.5)) > 0.72
            if hole:
                continue
            fill(w, v * 655 + UP * (y - 4), v, UP, (62, 15, 57), W.BLUE if j in (0, 8) else CHEESE, "a whole cheese", 446, 1130)
    for i in range(-11, 12):
        for k in range(-11, 12):
            x, z = 58 * i, 58 * k
            r = math.hypot(x, z)
            if r > 640:
                continue
            cut = -2.15 < math.atan2(z, x) < -0.98 and r > 60
            for y in (-H - 40,):
                if cut and y > 0 or (y > 0 and (math.sin(x * 0.013 + 2) * math.sin(z * 0.015) > 0.6)):
                    continue
                q = P(x, y, z)
                if np.linalg.norm(q) > 462:
                    fill(w, q, UP * np.sign(y), X, (55, 15, 55), W.BLUE if (i + 2 * k) % 9 == 0 else CHEESE, "a whole cheese", 446, 1130)
    for a in (-2.15, -0.98):                                                 # and somebody had had some
        v = P(math.cos(a), 0, math.sin(a))
        t = np.cross(UP, v)
        for i in range(12):
            for j in range(9):
                q = v * (40 + 54 * i) + UP * (-H + 60 * j)
                if np.linalg.norm(q) > 470 and math.sin(i * 1.7 + j) * math.sin(j * 1.1) < 0.7:
                    fill(w, q, t, UP, (51, 14, 57), W.BLUE if (i * j) % 7 == 0 else CHEESE, "a whole cheese", 446, 1130)
    for i in range(-17, 18):                                                 # and they sat on the cloth
        for k in range(-13, 14):
            x, z = 60 * i, 60 * k - 60
            if (x / 1000) ** 2 + (z / 800) ** 2 < 1 and np.linalg.norm(P(x, -450, z)) < 1090:
                fill(w, P(x, -450, z), UP, X, (56, 11, 56), W.BLUE if (i + k) % 2 else TOWN, "the cloth", 446, 1130)
    for i in range(64):
        a = math.tau * i / 64
        q = P(985 * math.cos(a), -500, -60 + 790 * math.sin(a))
        o = W.unit(P(math.cos(a), 0, math.sin(a) * 1.2))
        for h in range(2):
            fill(w, q - UP * 52 * h + o * 10 * math.sin(i * 1.6), o, UP, (74, 11, 49), TOWN if (i + h) % 3 else W.BLUE, "the cloth", 446, 1130)
    h = P(90, 590, 330)                                                      # and there was a noise
    f = W.unit(P(-0.06, -0.52, -0.85)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in W.fibonacci(230):
        d = q @ f
        fill(w, h + (f * d * 250 + s * (q @ s) * 300 + u * (q @ u) * 235), q, u + s * 0.01, (62, 15, 62), W.BLUE if d > 0.45 and q @ u < -0.35 else CAT, "a cat", 446, 1130)
    for e in (-1, 1):
        for m in range(5):
            wd = 150 - 30 * m
            for i in range(-1, 2):
                fill(w, h + s * e * (190 + 14 * m) + s * i * wd * 0.32 + u * (190 + 46 * m), f, u, (max(14, wd * 0.32), 18, 44), TOWN if i == 0 and m < 3 else CAT, "a cat", 446, 1130)
        for m, rr in enumerate((74, 26)):
            nn = (15, 6)[m]
            for i in range(nn):
                a = math.tau * i / nn
                fill(w, h + f * (238 + 14 * m) + s * e * 122 + u * 52 + (s * math.cos(a) + u * math.sin(a)) * rr, f, s * -math.sin(a) + u * math.cos(a), (30, 15, math.tau * rr / nn * 0.95), CHEESE, "a cat", 446, 1130)
        for i in range(4):
            fill(w, h + f * 262 + s * e * 122 + u * (4 + 32 * i), f, u, (16, 14, 30), W.BLUE, "a cat", 446, 1130)
        for k in range(3):
            for i in range(5):
                fill(w, h + f * (240 - 14 * i) + s * e * (110 + 60 * i) - u * (60 + 26 * k - 9 * (1 - k) * i), f, s * e + u * 0.16 * (1 - k), (8, 9, 56), W.BLUE, "a cat", 446, 1130)
        pw = P(e * 560 + 40, -300, -420)
        tube(w, [P(e * 700 + 40, 330, 260), P(e * 830 + 20, 160, 60), P(e * 800, -140, -180), P(e * 690 + 20, -330, -330)], [130, 116, 96, 86], CAT, "its paws", 12, 54, lambda t, g: W.BLUE if t > 2.2 or int(t * 4) % 4 == 2 else CAT)
        for k in range(-1, 3):
            ball(P(e * 640 + 46 * (k - 0.5) * 1.1, -372, -400 - 14 * (k in (0, 1))), (32, 40, 56), W.BLUE, "its paws", 27, 13)
            fill(w, P(e * 640 + 46 * (k - 0.5) * 1.1, -392, -470), -Z, UP, (12, 34, 24), CHEESE, "its paws", 446, 1130)
    for i in range(3):
        fill(w, h + f * (262 + 4 * i) - u * (26 + 17 * i), f, s, (17, 16, 58 - 20 * i), TOWN, "a cat", 446, 1130)
    def mouse(c, f, dom, k, part):
        f = W.unit(f); s = np.cross(UP, f)
        for q in W.fibonacci(84):
            fill(w, c + (f * q[0] * 62 + UP * q[1] * 84 + s * q[2] * 60) * k, f * q[0] / 62 + UP * q[1] / 84 + s * q[2] / 60, UP + f * 0.01, (24 * k, 13, 27 * k), W.BLUE if q @ f > 0.62 else dom, part, 446, 1130)
        h = c + (UP * 98 + f * 26) * k
        for q in W.fibonacci(46):
            fill(w, h + (f * q[0] * 62 + UP * q[1] * 44 + s * q[2] * 44) * k, f * q[0] / 62 + UP * q[1] / 44 + s * q[2] / 44, f + UP * 0.01, (20 * k, 12, 24 * k), dom, part, 446, 1130)
        fill(w, h + f * 68 * k, f, UP, (17 * k, 14, 17 * k), CAT, part, 446, 1130)
        for e in (-1, 1):
            for m in range(2):
                nn = (1, 8)[m]
                for i in range(nn):
                    a = math.tau * i / nn
                    fill(w, h + (s * 50 * e + UP * 52 - f * 10 + (s * math.cos(a) + UP * math.sin(a)) * 26 * m) * k, f, UP * math.cos(a) - s * math.sin(a), (24 * k, 11, 22 * k), W.BLUE if m == 0 else dom, part, 446, 1130)
            fill(w, h + (f * 34 + s * 36 * e + UP * 14) * k, s * e + f * 0.6, UP, (13 * k, 13, 15 * k), W.BLUE, part, 446, 1130)
        for i in range(12):
            a = 0.34 * i
            fill(w, c + (-f * (60 + 20 * i) + s * 44 * math.sin(a) - UP * (66 - 1.0 * i)) * k, UP, -f + s * 0.75 * math.cos(a), (10 * k, 11, 21 * k), dom if i % 3 else W.BLUE, part, 446, 1130)
        return h, f, s
    c = P(-330, -335, -680)                                                  # his cousin got her hat on
    h1, f1, s1 = mouse(c, P(-0.6, 0, -0.8), TOWN, 1.25, "the country one")
    for m in range(3):
        rr = (78, 44, 40)[m]
        for i in range(10):
            a = math.tau * i / 10
            v = f1 * math.cos(a) + s1 * math.sin(a)
            fill(w, h1 + UP * (62 + 26 * m) + v * rr * 0.8, UP if m == 0 else v, v if m == 0 else UP, (26, 11, 42 if m == 0 else 26), CAT if m != 1 else W.BLUE, "the country one", 446, 1130)
    for i in range(4):
        for j in range(4):
            fill(w, c + s1 * 130 + f1 * 10 + X * (30 * i - 45) - UP * (30 * j - 10), -Z, X, (27, 44, 28), CAT if j else W.BLUE, "her little bag", 446, 1130)
    c = P(300, -330, -690)                                                   # he had very good whiskers
    h2, f2, s2 = mouse(c, P(0.55, 0.1, -0.8), CAT, 1.35, "the town one")
    for e in (-1, 1):
        for i in range(3):
            fill(w, h2 + f2 * (78 - 4 * i) + s2 * e * (26 + 32 * i) + UP * 6 * i, UP, s2 * e, (7, 8, 31), W.BLUE, "the town one", 446, 1130)
        fill(w, c + UP * 76 + f2 * 74 + s2 * 24 * e, f2, s2 * e + UP * 0.3, (34, 14, 30), CHEESE, "the town one", 446, 1130)
    for k, (x, z) in enumerate(((-720, -360), (720, -390), (-560, -560), (560, -580))):      # and there was jelly
        o = P(x, -426, z)
        disc(o, UP, 92, W.BLUE, "a plate", 34, 9)
        for m in range(4):
            rr = 70 - 13 * m - 8 * (m % 2)
            for i in range(9):
                a = math.tau * i / 9 + 0.3 * m
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, o + UP * (28 + 33 * m) + v * rr, v + UP * 0.2, UP, (math.tau * rr / 9 * 0.95, 14, 31), (CAT if k % 2 else TOWN) if m != 2 else W.BLUE, "jelly", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the town one", "the country one", "her little bag", "jelly", "a plate", "its paws", "a cat", "a whole cheese", "the cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mice": eye([0, -160, -1160], [0, -330, -560], 92),
    "cat": eye([-260, 460, -1080], [60, 560, 160], 88),
    "above": eye([620, 960, -260], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Feast", "membrane": "Guestsfordinner", "cytoplasm": ("Teacup", "even"), "sky": "Inorderoftail"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Mass", 3), ("Zeus", "Time", 4), ("Musca", "Charge", 4), ("Harvestman", "Space", 4), ("Mouse", "Time", 3))]
HIVES = []
