"""There are six that are his and one that is not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theseventhone"
SEED = 3204
NAME = "Six of Them Go Where You Want"
DESCRIPTION = "You have to go at midnight, and you have to go to the bottom of the valley where the owls are. And you put lead in the pot, and some glass from a church window that got broken, and the eye of a bird. And then you pour it out and you count. And every time that you count one something happens. For one there were birds. And for two there was a black pig. And for three there was a big wind, and four was wheels that were on fire, and five was dogs in the sky. And they are magic, they always hit what you want to hit. But only six of them. And the last one goes where he wants. And he did not tell him that until after. He told him, but he said it very quietly. And it was a competition, and there was a white dove, and he was nearly going to shoot it, and she said, do not shoot, I am the dove. And he had already pulled it. I would have only made six."
SUBJECT = "Der Freischutz, Weber opera, seven magic bullets cast at midnight in the Wolf's Glen, Samiel owns the seventh, white dove"
ORIGIN = {
    "maker": "somebody who can not miss",
    "today": "he has already pulled it",
    "needs": "him to have only made six",
}
SHOT, WOOD, NIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    mz = P(-640, -560, -470)                                                 # they always hit what you want to hit
    tc = P(640, -330, -330); tn = W.unit(mz - tc); tx, ty = W.tangent_pair(tn)
    for m in range(7):
        n = max(1, round(math.tau * 42 * m / 46))
        for i in range(n):
            a = math.tau * i / n; p = tc + (tx * math.cos(a) + ty * math.sin(a)) * 42 * m
            if 470 < np.linalg.norm(p) < 1112: fill(w, p, tn, tx * math.cos(a) + ty * math.sin(a), (44, 40, 40), W.BLUE if m % 2 else SHOT if m < 3 else WOOD, "it was a competition", 446, 1130)
    def bullet(p, d, k, dom, part):
        x, y = W.tangent_pair(d)
        for m in range(4):
            r = (1, 1, 0.86, 0.5)[m] * 34 * k
            for i in range(8):
                a = math.tau * i / 8; v = x * math.cos(a) + y * math.sin(a)
                fill(w, p + d * (m - 1.5) * 30 * k + v * r, v + d * (0, 0, 0.4, 1)[m], d, (math.tau * r / 8 * 0.95, 14, 29 * k), W.BLUE if m == 0 else dom, part, 446, 1130)
    for n in range(6):                                                       # six of them go where you want
        a = math.tau * n / 6; q1 = tc + (tx * math.cos(a) + ty * math.sin(a)) * 92 + tn * 60
        lift = P(0, 130 * math.sin(a), -260 + 60 * math.cos(a))
        pts = [mz * (1 - t) + q1 * t + lift * math.sin(math.pi * t) for t in np.linspace(0.06, 1, 26)]
        for i, (a0, b0) in enumerate(zip(pts, pts[1:])):
            if i < 25 and i % 3 != 2 and np.linalg.norm(a0) > 470: fill(w, (a0 + b0) / 2, UP, b0 - a0, (24, 24, np.linalg.norm(b0 - a0) * 0.9), SHOT, "six of them go where you want", 446, 1130)
        bullet(pts[-4 - 3 * n], W.unit(pts[-3 - 3 * n] - pts[-4 - 3 * n]), 1.25, SHOT, "six of them go where you want")
    hel = []                                                                 # and the last one goes where he wants
    for i in range(110):
        t = i / 109; a = -2.35 + 2.55 * math.tau * t * 0.9; r = 560 + 60 * math.sin(math.pi * t) + 70 * t
        hel.append(P(math.cos(a) * r, -500 + 1060 * t ** 1.15, math.sin(a) * r))
    pts = [mz, mz * 0.6 + hel[0] * 0.4] + hel[3:] + [P(150, 700, -260)]
    tube(w, pts[1:], [40 + 26 * math.sin(math.pi * i / len(pts)) for i in range(len(pts) - 1)], NIGHT, "the last one goes where he wants", 7, 44, lambda t, g: W.BLUE if g in (0, 2, 4) or int(t) % 9 == 0 else NIGHT)
    bullet(P(90, 742, -300), W.unit(P(-0.8, 0.5, 0.2)), 2.2, W.BLUE, "the last one goes where he wants")
    dv = P(-190, 905, -180); f = W.unit(P(0.85, -0.2, -0.5)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)          # there was a white dove
    ball(dv, (78, 62, 72), W.BLUE, "there was a white dove", 30, 14); ball(dv + f * 92 + u * 34, 42, W.BLUE, "there was a white dove", 20, 13)
    fill(w, dv + f * 146 + u * 30, u, f, (18, 18, 34), SHOT, "there was a white dove", 446, 1130)
    for i in range(-2, 3):
        for k in range(3):
            p = dv - f * (84 + 46 * k) + s * i * (14 + 13 * k)
            if np.linalg.norm(p) < 1115: fill(w, p, u, -f + s * 0.25 * i, (28, 13, 46), W.BLUE if k < 2 else NIGHT, "there was a white dove", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            t = i / 7; root = dv + s * e * (60 + 34 * i) + u * (20 - 14 * t) + f * (30 - 60 * t)
            for k in range(3):
                p = root - f * (40 * k) + s * e * (18 * k * t) - UP * 10 * k
                if 480 < np.linalg.norm(p) < 1115: fill(w, p, u, -f + s * e * t, (33, 13, 42), NIGHT if k == 2 else W.BLUE, "there was a white dove", 446, 1130)
    c = P(-800, -770, -300); f = W.unit(P(1, 0, -0.1))                       # and he was nearly going to shoot it
    man(w, c, UP, f, WOOD, 1.75, ((0.95, 0.85), (0.85, 0.75)), 0.3, hat=SHOT, part="he had already pulled it")
    g0 = c + UP * 292 + f * 30; g1 = mz
    for i in range(9):
        p = g0 * (1 - i / 9) + g1 * i / 9 + P(0, 0, -30); fill(w, p, UP, g1 - g0, (30 if i > 2 else 48, 30 if i > 2 else 56, np.linalg.norm(g1 - g0) / 9 * 1.0), W.BLUE if i % 4 == 3 else WOOD if i < 4 else NIGHT, "he had already pulled it", 446, 1130)
    for i in range(18):
        a = math.tau * i / 18; r = 60 + 30 * (i % 2)
        x, y = W.tangent_pair(W.unit(g1 - g0)); v = x * math.cos(a) + y * math.sin(a)
        p = mz + v * r + W.unit(g1 - g0) * 40
        fill(w, p, x * math.sin(a) - y * math.cos(a), v + W.unit(g1 - g0) * 0.7, (20, 14, 62), SHOT if i % 2 else W.BLUE, "he had already pulled it", 446, 1130)
    pt = P(120, -780, -560)                                                  # you put lead in the pot
    for m in range(5):
        r = (60, 100, 118, 116, 104)[m]
        for i in range(14):
            a = math.tau * i / 14; v = P(math.cos(a), 0, math.sin(a))
            fill(w, pt + v * r + UP * (40 * m - 40), v - UP * (0.6 - 0.2 * m), UP, (math.tau * r / 14 * 0.94, 16, 40), W.BLUE if m == 4 else NIGHT, "you put lead in the pot", 446, 1130)
    for q in range(16):
        g = q * W.GOLDEN; r = 88 * math.sqrt((q + 0.5) / 16); fill(w, pt + P(math.cos(g) * r, 88, math.sin(g) * r), UP, X, (38, 13, 38), SHOT if q % 3 else W.BLUE, "you put lead in the pot", 446, 1130)
    for i in range(14):
        a = math.tau * i / 14; fill(w, pt + P(math.cos(a) * 78, -92, math.sin(a) * 78), P(math.cos(a), 0, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.5, (28, 16, 74), SHOT if i % 3 else W.BLUE, "you put lead in the pot", 446, 1130)
    for e in (-1, 1):                                                        # you have to go to the bottom of the valley where the owls are
        for n in range(5):
            x = e * (300 + 130 * n); z = 640 - 110 * n
            y1 = 380 - 90 * n; b = P(x, -850 + 26 * n, z); q = np.linalg.norm(b)
            if q > 1060: b = b * 1060 / q
            top = P(b[0] * 0.95, y1, b[2])
            tube(w, [b, (b + top) / 2 + P(40 * math.sin(3 * n), 0, 0), top], [54, 42, 24], WOOD, "the valley where the owls are", 8, 56, lambda t, g: W.BLUE if g % 4 == 0 else WOOD)
            for k in range(5):
                a = 2.4 * k + n; p0 = b * (0.55 - 0.1 * k) + top * (0.45 + 0.1 * k); d = W.unit(P(math.cos(a), 0.7, math.sin(a)))
                for j in range(4):
                    p = p0 + d * (50 + 48 * j) + UP * 8 * j * j
                    if 480 < np.linalg.norm(p) < 1112: fill(w, p, np.cross(d, UP), d, (22 - 3 * j, 22 - 3 * j, 47), WOOD, "the valley where the owls are", 446, 1130)
            if n % 2 == 0:
                o = b * 0.5 + top * 0.5 + P(0, 0, -90)
                ball(o, (44, 60, 40), WOOD, "the valley where the owls are", 22, 13)
                for g in (-1, 1): fill(w, o + P(g * 22, 30, -40), -Z, UP, (28, 20, 28), W.BLUE, "the valley where the owls are", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(66 * i, 0, 66 * k); p[1] = -905 + 60 * min(1, (abs(p[0]) / 700) ** 2)
            if np.linalg.norm(p) < 1112 and (i * 2 + k) % 7: fill(w, p, UP - X * 0.00016 * p[0], X, (60, 8, 62), W.BLUE if (i + 2 * k) % 6 == 0 else WOOD if (i // 2 + k // 2) % 2 else NIGHT, "you have to go at midnight", 446, 1130)
    for i in range(7):                                                       # and then you pour it out and you count
        fill(w, P(330 + 52 * i, -835, -640 + 26 * i), UP, Z, (34, 34, 58), SHOT if i < 6 else NIGHT, "you pour it out and you count", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a white dove", "he had already pulled it", "six of them go where you want", "the last one goes where he wants", "you pour it out and you count", "you put lead in the pot", "limb", "it was a competition", "the valley where the owls are", "you have to go at midnight")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-420, -300, -1290], [-520, -520, -300], 84),
    "dove": eye([420, 880, -780], [-60, 640, -100], 92),
    "target": eye([-900, -120, -860], [300, -260, -200], 90),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Owls", "cytoplasm": ("Arrow", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Nyctosaurus", "Space", 4), ("Microraptor", "Charge", 4), ("Owlfly", "Time", 4), ("Hobby", "Time", 3), ("Sagittarius", "Mass", 4))]
HIVES = []
