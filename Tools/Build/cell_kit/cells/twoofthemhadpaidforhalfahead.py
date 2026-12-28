"""It is a big picture and some of it has been cut off.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twoofthemhadpaidforhalfahead"
SEED = 3500
NAME = "They Had All Paid to Be in It and It Did Not Fit"
DESCRIPTION = "There were some men, and they had a sort of club, and it was for looking after the town. And there was not a lot to do by then, so it was mostly dinners. And they wanted their picture done. And they had all put the same amount in. And everybody else had theirs done in a row, so that you could see who it was. And he did not do a row. He did them all getting up to go. And there was one loading a gun, and there was one blowing down a gun, and there was one whose gun had just gone off. And there was a drum, and there was a dog, and it did not like the drum. And there was a little girl, and she was all lit up, and she had got a chicken on her belt. And nobody knew who had asked her. And there was one you could only see his eye. And he had paid for all of him. And they put it up. And then they moved it, and it was a bit too wide for the new wall, it was in between two doors. So somebody got a knife. And they took a big strip off the one end, and two of them were on it. And they took a bit off the top and a bit off the bottom. And they threw it away. And it had got so dirty that everybody said that it was the middle of the night. And it was dinner time."
SUBJECT = "The Night Watch, Rembrandt, 1642: militia company of Captain Frans Banninck Cocq, trimmed on all four sides in 1715 to fit Amsterdam town hall, the girl with the chicken, the drummer and dog; a daytime scene under dark varnish."
ORIGIN = {
    "maker": "a club, and it was mostly dinners",
    "today": "somebody has just let one off and the dog did not like it",
    "needs": "a wider wall",
}
FRAME, MEN, LIGHT = W.TEAMS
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
    for g in (-1, 1):                                                         # it did not fit the wall
        for j in range(17):
            for v in range(3):
                x = -800 + 100 * j; fill(w, P(x, g * (650 + 52 * v), -180 - 34 * v * (v < 2)), P(0, 0.4 * g * (v - 1), -1), X, (94, 26 + 12 * (v == 1), 48), W.BLUE if v == 1 and j % 2 else FRAME, "they moved it and it was a bit too wide", 446, 1130) if np.linalg.norm(P(x, g * (650 + 52 * v), -180)) < 1100 else None
                y = -640 + 92 * j; fill(w, P(g * (810 + 52 * v), y, -180 - 34 * v * (v < 2)), P(0.4 * g * (v - 1), 0, -1), UP, (48, 26 + 12 * (v == 1), 86), W.BLUE if v == 1 and j % 2 else FRAME, "they moved it and it was a bit too wide", 446, 1130) if y < 640 and np.linalg.norm(P(g * (810 + 52 * v), y, -180)) < 1100 else None
    for i in range(18):                                                       # and it had got so dirty that everybody said that it was the middle of the night
        for j in range(13):
            x = -765 + 90 * i; y = -550 + 92 * j; z = 560 - 0.0002 * x * x; q = math.hypot((x - 40) / 500, (y - 60) / 380); arch = abs(x) < 330 and y < 360
            fill(w, P(x, y, z), P(0, 0, -1), UP, (86, 13, 88), W.BLUE if (i * 5 + j * 3) % 19 == 0 else MEN if arch and (i + j) % 2 else LIGHT if q > 1.25 and (i * 3 + j) % 5 == 0 else FRAME, "it had got so dirty", 446, 1130) if np.linalg.norm(P(x, y, z)) < 1090 else None
    for j in range(13): [fill(w, P(-1010 + 14 * math.sin(j * 1.3) + 76 * v, -560 + 92 * j, -330 - 60 * v - 40 * math.sin(j * 0.5)), P(-0.4, 0, -1), UP, (70, 13, 84), W.BLUE if (j + v) % 5 == 0 else MEN if j % 2 else FRAME, "they took a big strip off the one end", 446, 1130) for v in (0, 1) if np.linalg.norm(P(-1010 + 76 * v, -560 + 92 * j, -330)) < 1120]
    def chap(x, y, z, f, k, d, h, part, arms=((0.9, 0.8), (0.9, 0.8)), st=0.2):
        c = P(x, y, z); man(w, c, UP, W.unit(P(*f)), d, k, arms, st, part=part); t_ = c + UP * 182 * k; [fill(w, t_ + P(math.cos(q) * 34 * k, 16 * k, math.sin(q) * 34 * k), UP, P(math.cos(q), 0, math.sin(q)), (19 * k, 12, 32 * k), W.BLUE if i % 4 == 0 else h, part, 446, 1130) for i, q in enumerate([math.tau * z / 11 for z in range(11)])]; [fill(w, c + UP * 148 * k + P(math.cos(q) * 27 * k, 0, math.sin(q) * 27 * k), UP, P(math.cos(q), 0, math.sin(q)), (18 * k, 13, 24 * k), W.BLUE, part, 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]; return c
    for x in range(-10, 11): [fill(w, P(x * 88, -640 - 70 * (z < -3) - 60 * (z < -5), z * 88), UP, X, (82, 20, 82), W.BLUE if (x + z * 2) % 7 == 0 else LIGHT if (x + z) % 2 else FRAME, "he did them all getting up to go", 446, 1130) for z in range(-8, 6) if np.linalg.norm(P(x * 88, -640 - 70 * (z < -3) - 60 * (z < -5), z * 88)) < 1090]
    a = chap(-120, -755, -560, (0.1, 0.1, -1), 2.7, MEN, MEN, "he did them all getting up to go", ((1.3, 1.5), (0.7, 0.6)), 0.4); b = chap(190, -755, -530, (-0.3, 0.1, -1), 2.5, LIGHT, LIGHT, "he did them all getting up to go", ((0.9, 1.0), (0.8, 0.8)), 0.4)
    [fill(w, a + P(-74 + 26 * m, 372 - 26 * m, -88), P(0, 0, -1), P(1, -1, 0), (30, 13, 34), LIGHT, "he did them all getting up to go", 446, 1130) for m in range(6)]; rod(b + P(110, 200, -60), b + P(250, 470, -20), 17, W.BLUE, "he did them all getting up to go", 46)
    g_ = P(-420, -620, -330); man(w, g_, UP, W.unit(P(0.6, 0, -0.8)), LIGHT, 1.8, ((0.9, 1.0), (0.9, 1.0)), 0.3, part="there was a little girl and she was all lit up"); [fill(w, g_ + UP * (170 - 38 * m) + P(math.cos(q) * (44 + 24 * m), 0, math.sin(q) * (44 + 24 * m)), P(math.cos(q), 0.5, math.sin(q)), UP, (46 + 14 * m, 13, 40), W.BLUE if (z + m) % 4 == 0 else LIGHT, "there was a little girl and she was all lit up", 446, 1130) for m in range(4) for z in range(8) for q in [math.tau * z / 8]]; ck = g_ + P(70, 130, -140); ball(ck, (26, 40, 24), W.BLUE, "she had got a chicken on her belt", 17, 11); [rod(ck + P(9 * v, 40, 0), ck + P(16 * v, 78, 0), 11, MEN, "she had got a chicken on her belt", 20) for v in (-1, 1)]
    for n, (x, y, z, k, d) in enumerate(((-640, -620, 60, 2.6, FRAME), (-700, -620, -260, 2.3, MEN), (640, -620, -60, 2.7, MEN), (460, -620, 200, 3.2, FRAME), (-430, -600, 300, 3.5, MEN), (730, -620, -330, 2.2, FRAME))): c = chap(x, y, z, (-0.2 * np.sign(x), 0, -1), k, d, LIGHT if n % 2 else MEN, "they had all paid to be in it", ((0.9, 1.6 + 0.3 * (n % 3)), (0.9, 0.9)), 0.3); rod(c + P(30 * k, 90 * k, -30 * k), c + P((60 + 20 * (n % 3 - 1)) * k, 250 * k, 0), 18, W.BLUE if n % 2 else LIGHT, "there was one loading a gun", 52) if np.linalg.norm(c + P(60 * k, 250 * k, 0)) < 1090 else None
    fg = P(100, 330, 470); [fill(w, fg + P(110 * x, 74 * y + 18 * math.sin(x * 1.2), 0), P(0, 0, -1), X, (102, 13, 68), LIGHT if (y % 2) else W.BLUE, "there was a flag", 446, 1130) for x in range(-2, 3) for y in range(3) if np.linalg.norm(fg + P(110 * x, 74 * y, 0)) > 470]
    dr = P(560, -560, -560); [fill(w, dr + (P(0.6, 0, 0.8) * math.cos(q) + UP * math.sin(q)) * 92 + P(0.8, 0, -0.6) * 52 * v, P(0.6, 0, 0.8) * math.cos(q) + UP * math.sin(q), P(0.8, 0, -0.6), (46, 15, 50), W.BLUE if v else FRAME if i % 2 else LIGHT, "there was a drum", 446, 1130) for v in (-1, 0, 1) for i, q in enumerate([math.tau * z / 12 for z in range(12)])]; disc(dr + P(0.8, 0, -0.6) * 84, P(0.8, 0, -0.6), 84, W.BLUE, "there was a drum", 34, 12); beast(w, P(360, -770, -620), UP, W.unit(P(0.8, 0.1, -0.3)), LIGHT, 1.25, part="the dog did not like the drum")
    [ball(P(150 + 44 * n, 130 - 550 + 30 * math.sin(n * 2), -640 + 10 * n) if False else P(-560 - 30 * n, 60 + 34 * n, -430), 30 + 8 * n, W.BLUE if n % 2 else LIGHT, "there was one whose gun had just gone off", 22, 11) for n in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a little girl and she was all lit up", "she had got a chicken on her belt", "he did them all getting up to go", "there was a drum", "the dog did not like the drum", "they had all paid to be in it", "there was one loading a gun", "there was one whose gun had just gone off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "picture": eye([0, 60, -1950], [0, 20, 0], 74),
    "captain": eye([-300, -300, -1450], [-60, -260, -100], 68),
    "girl": eye([-700, 160, -1200], [-240, -240, -100], 70),
}
PARTS = {"nucleus": "Hats", "membrane": "Fans", "cytoplasm": ("Trio", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Raccoon", "Charge", 2), ("Cacatua", "Space", 4), ("Squirrel", "Mass", 3), ("Centrocercus", "Mass", 4))]
HIVES = []
