"""It is an egg and it is taking longer than the others.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadtheoldladyworried"
SEED = 3139
NAME = "She Had Sat on It for So Long Already"
DESCRIPTION = "All of the other ones had come out, and they said, peep, isn't it big. And they meant the world. And there was one left. And an old duck came to visit, and she said, let me see that one. That is a turkey, I had that happen to me, you leave it. And she said, I have sat on it for so long, I might as well do a bit more. And it came out and it was grey and it was enormous. And she said, well, it is not a turkey, because look, it can swim. And she said it is my own one, and if you look at it properly it is quite nice. She did say that! People leave that bit out. It was everybody else. The hens bit it and the lady kicked it, and even its brothers. And it went and it lived with a cat and a hen, and they said, can you lay eggs? Can you purr? Then you had better not have opinions. And it got frozen in the ice. And then it was spring, and there were some white ones, and it thought, they will kill me, and it put its head down. And it saw itself. And we had some on the canal and they were grey, and people said ah. Nobody was horrible. And they are only grey so that their dad knows that they are not another man coming for his river. And he goes on being nice to them until they are white. And then he chases them off. So it is the other way round really."
SUBJECT = "The Ugly Duckling by Hans Christian Andersen, last egg to hatch, cygnet grey down, mother duck"
ORIGIN = {
    "maker": "a mother, who had already sat there for a very long time",
    "today": "it is just coming",
    "needs": "them to look at it properly",
}
EGG, DUCK, NEST = W.TEAMS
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
    def zig(a):
        return 40 + 74 * (1 if int(a / math.tau * 22) % 2 else -1) * (1 - 2 * abs((a / math.tau * 22) % 1 - 0.5)) + 40 * math.sin(2 * a)
    for m in range(16):                                                      # there was one left
        g = -1.42 + 0.115 * m
        r = 520 * math.cos(g)
        n = max(7, round(math.tau * r / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(a) * math.cos(g), math.sin(g) * 1.12, math.sin(a) * math.cos(g))
            if o[1] * 520 > zig(a % math.tau) + (0 if math.sin(a) > -0.3 else -90):
                continue
            fill(w, o * 520, o, P(-math.sin(a), 0, math.cos(a)), (57, 16, math.tau * r / n * 0.93), W.BLUE if (i * 7 + m * 5) % 11 == 0 else EGG, "there was one left", 446, 1130)
    for q in W.fibonacci(190):                                               # and that is its hat
        if q[1] < 0.42 + 0.10 * math.sin(11 * math.atan2(q[2], q[0])):
            continue
        t = P(q[0], q[1], q[2]); ca, sa = math.cos(0.42), math.sin(0.42)
        v = P(t[0] * ca + t[1] * sa, t[1] * ca - t[0] * sa, t[2])
        fill(w, v * P(470, 540, 470) + P(-20, 90, 20), v, X, (74, 16, 74), W.BLUE if q[1] > 0.9 else EGG, "it is coming out", 446, 1130)
    for (x, y, z) in ((-360, 200, -440), (330, 170, -470), (-560, 120, -240), (590, 60, -180), (150, 260, -500)):
        fill(w, P(x, y, z), P(x, 200, z), UP + X * 0.5, (62, 15, 74), EGG, "it is coming out", 446, 1130)
    b = P(-560, 180, 420)                                                    # she had sat on it for so long
    for i, q in enumerate(W.fibonacci(300)):
        v = b + q * P(470, 330, 400)
        if np.linalg.norm(v) < 600 or np.linalg.norm(v) > 1080:
            continue
        fill(w, v, q / P(470, 330, 400), X - q * q[0] + UP * 0.01, (62, 15, 74), W.BLUE if (int(q[0] * 7 + 20) % 4 == 0 and q[1] < 0.3) else DUCK, "she had sat on it", 446, 1130)
    tube(w, [P(-640, 330, 160), P(-700, 480, -60), P(-560, 600, -260)], [130, 98, 84], DUCK, "she had sat on it", 12, 46, lambda t, g: W.BLUE if 1.0 < t < 1.25 else DUCK)
    h = P(-500, 600, -330); d = W.unit(P(0.70, -0.52, -0.40)); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    ball(h, (112, 104, 112), DUCK, "she had sat on it", 40, 14)
    for m in range(4):
        for e in (-1, 1):
            fill(w, h + d * (120 + 34 * m) + u * (14 * e - 10), u * e, d, (80 + 5 * m, 14, 32), NEST if m % 3 else W.BLUE, "her beak", 446, 1130)
    for e in (-1, 1):
        fill(w, h + d * 62 + s * e * 86 + u * 36, s * e + d * 0.4, u, (30, 14, 30), W.BLUE, "her beak", 446, 1130)
    for m in range(6):                                                       # it is a nest
        R = 560 + 44 * m; y = -560 + 46 * m - 60
        n = round(math.tau * R / 88)
        for i in range(n):
            a = math.tau * (i + 0.37 * m) / n
            o = P(math.cos(a), 0, math.sin(a))
            t = P(-math.sin(a), 0.32 * (1 if (i + m) % 2 else -1), math.cos(a))
            fill(w, o * R + UP * (y + 9 * math.sin(5 * a + m)), o + UP * 0.4, t, (34, 26, 122), W.BLUE if (i * 3 + m) % 8 == 0 else NEST, "a nest", 446, 1130)
    for k in range(34):
        a = k * W.GOLDEN; o = P(math.cos(a), 0, math.sin(a))
        fill(w, o * (790 + 60 * math.sin(k)) + UP * (-430 + 40 * math.cos(3 * k)), UP, o + UP * 0.6 * math.sin(k) + P(-o[2], 0, o[0]) * 0.8, (15, 15, 130), NEST, "a nest", 446, 1130)
    def duckling(c, f, k):                                                   # they said peep, isn't it big
        f = W.unit(f); s = np.cross(UP, f)
        for q in W.fibonacci(44):
            fill(w, c + (UP * 60 + f * (q @ f) * 84 + s * (q @ s) * 64 + UP * q[1] * 58) * k, f * (q @ f) / 84 + s * (q @ s) / 64 + UP * q[1] / 58, f + UP * 0.01, (36 * k, 13, 36 * k), W.BLUE if q[1] < -0.6 else DUCK, "all of the other ones", 446, 1130)
        hh = c + (UP * 148 + f * 56) * k
        for q in W.fibonacci(24):
            fill(w, hh + q * 48 * k, q, UP - q * q[1] + f * 0.01, (32 * k, 13, 32 * k), DUCK, "all of the other ones", 446, 1130)
        for e in (-1, 1):
            fill(w, hh + (f * 62 + UP * (7 * e - 6)) * k, UP * e, f, (36 * k, 12, 32 * k), NEST, "all of the other ones", 446, 1130)
            fill(w, hh + (f * 34 + s * e * 38 + UP * 14) * k, s * e + f * 0.5, UP, (13 * k, 12, 13 * k), W.BLUE, "all of the other ones", 446, 1130)
            fill(w, c + s * e * 58 * k + UP * 70 * k - f * 14 * k, s * e, f + UP * 0.4, (32 * k, 12, 66 * k), W.BLUE, "all of the other ones", 446, 1130)
            fill(w, c + s * e * 26 * k - UP * 8 * k + f * 20 * k, UP, f, (30 * k, 12, 44 * k), NEST, "all of the other ones", 446, 1130)
    for (x, z, k) in ((-470, -640, 1.35), (-170, -790, 1.35), (160, -800, 1.3), (440, -650, 1.35), (20, -620, 1.1)):
        duckling(P(x, -700, z), P(-x * 0.4 + 60, 0, -z if x else -1), k)
    c = P(690, -690, -260)                                                   # that is a turkey, you leave it
    f = W.unit(P(-0.85, 0, -0.30)); s = np.cross(UP, f)
    for q in W.fibonacci(130):
        fill(w, c + UP * 150 + f * (q @ f) * 210 + s * (q @ s) * 130 + UP * q[1] * 128, f * (q @ f) / 210 + s * (q @ s) / 130 + UP * q[1] / 128, f + UP * 0.01, (52, 15, 52), W.BLUE if abs(q[1]) < 0.12 else DUCK, "that is a turkey", 446, 1130)
    tube(w, [c + UP * 210 + f * 150, c + UP * 360 + f * 215, c + UP * 480 + f * 190], [70, 52, 46], DUCK, "that is a turkey", 9, 42, lambda t, g: W.BLUE if t > 1.5 else DUCK)
    hh = c + UP * 530 + f * 205
    ball(hh, 72, DUCK, "that is a turkey", 34, 13)
    for m in range(3):
        for e in (-1, 1):
            fill(w, hh + f * (84 + 28 * m) + UP * (10 * e - 8), UP * e, f, (52 + 4 * m, 13, 26), NEST, "that is a turkey", 446, 1130)
    for i in range(7):                                                       # she had got a red rag on her leg
        g = math.tau * i / 7
        fill(w, c + s * 40 + (f * math.cos(g) + s * math.sin(g)) * 34 - UP * 26, f * math.cos(g) + s * math.sin(g), UP, (28, 14, 42), NEST, "that is a turkey", 446, 1130)
    for i in range(-15, 16):                                                 # and look, it can swim
        for k in range(-15, 15):
            x, z = 64 * i, 64 * k
            y = -800 + 18 * math.sin(math.hypot(x, z + 300) / 52)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1100 and (i * 2 + k) % 5:
                fill(w, q, UP, X, (60, 13, 60), W.BLUE if y > -792 else EGG, "the pond", 446, 1130)
    for k in range(12):
        a = 0.2 + 0.24 * k
        for j in range(12):
            q = P(math.cos(a) * 850 + 7 * j * math.cos(a), -760 + 62 * j, math.sin(a) * 760)
            if np.linalg.norm(q) < 1085 and j < 7 + (k * 5) % 6:
                fill(w, q, X, UP + X * 0.1 * math.sin(k), (24, 13, 58), W.BLUE if j % 4 == 3 else NEST, "the reeds", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her beak", "all of the other ones", "that is a turkey", "it is coming out", "there was one left", "she had sat on it", "a nest", "the reeds", "the pond")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ducklings": eye([-120, -330, -1190], [0, -620, -640], 88),
    "mother": eye([260, 420, -1080], [-420, 440, -120], 90),
    "above": eye([460, 960, -480], [0, 0, 0], 102),
}
PARTS = {"nucleus": "Husk", "membrane": "Bulrushes", "cytoplasm": ("Eggshell", "even"), "sky": "Bothsides"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Ladybird", "Mass", 4), ("Bee", "Mass", 3))]
HIVES = []
