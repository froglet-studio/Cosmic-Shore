"""She is on the wall and she has got a bucket and there is an army.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadusedupthestewandtherewasonlythepot"
SEED = 3748
NAME = "They Were on the Ladder and She Was Doing the Soup"
DESCRIPTION = "It was a town, and it had a wall all round it, and there was a duke outside and he wanted it. And it was the middle of the night, and it was the longest one there is. And they all had ladders, and they had blacked their faces. And there was a bell and nobody rang it, because they were all in bed. And there was a lady, and she had fourteen children, and so she was up. And she was doing the vegetables. And she heard something, and she looked out of the window, and there was a man's head. And she had a big pot on the fire, and it had got rice in it, and leeks, and it was boiling. And she tipped it on him. And he went down, and he took the ladder with him, and all the ones who were on it. And there was still the pot. And she threw the pot. And it made a noise like a bell, and everybody woke up. And they came out in their night shirts, and they had pokers, and there was a baker with a shovel. And there was a secret little passage in the wall, and they went through it one at a time and came out behind. And the duke went home, and he was so cross that he cried. And every year since, they have a pot, and it is made of chocolate, and it is full of vegetables, and they are marzipan. And the oldest one and the youngest one break it. And somebody always says that it was a waste of soup."
SUBJECT = "Mere Royaume and the cauldron of soup at the Escalade of Geneva in December 1602, and the chocolate marmite."
ORIGIN = {
    "maker": "a lady with fourteen children, so she was up",
    "today": "the leeks are in and there is a man's head at the window",
    "needs": "another pot",
}
WALL, NIGHT, SOUP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it was a town and it had a wall all round it
    def wallat(a, y0, y1, R, L, w_part, dom=None):
        o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); k = round((y1 - y0) / 62)
        for m in range(k): fill(w, o * R + UP * (y0 + (y1 - y0) * (m + 0.5) / k) + t * (L * 0.25 if m % 2 else -L * 0.25), o, t, ((y1 - y0) / k * 0.92, 11, L * 0.92), W.BLUE if (m * 3 + round(a * 20)) % 9 == 0 else SOUP if m == 5 else NIGHT if m == 2 else WALL, w_part, 446, 1130)
    N = 46
    for n in range(N):
        a = math.tau * n / N; hgt = 30 if math.sin(a) > -0.2 else -170; L = math.tau * 740 / N; wallat(a, -560, hgt, 740, L, "it had a wall all round it"); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a))
        if n % 2 == 0: fill(w, o * 748 + UP * (hgt + 40), o, t, (62, 30, L * 0.9), WALL, "it had a wall all round it", 446, 1130)
        fill(w, o * 660 + UP * (hgt - 14), UP, t, (120, 14, L * 0.84), W.BLUE if n % 3 == 0 else NIGHT, "it had a wall all round it", 446, 1130)
    # she had a big pot on the fire, and she tipped it on him
    T = P(-250, -150, -640); g = W.unit(P(0.86, 0, -0.5)); s_ = np.cross(UP, g); man(w, T, UP, g, NIGHT, 1.7, ((1.4, 2.0), (1.4, 2.0)), 0.0, part="she had fourteen children so she was up"); h = T + UP * 334; hd(h, 60, W.unit(g - UP * 0.35), W.BLUE, NIGHT, "she had fourteen children so she was up"); ball(h + UP * 34 - g * 10, P(74, 44, 74), W.BLUE, "she had fourteen children so she was up", 26, 10)
    for m in range(6): R = 64 + 13 * m; [fill(w, T + UP * (190 - 32 * m) + (g * math.cos(v) + s_ * math.sin(v)) * R, W.unit(g * math.cos(v) + s_ * math.sin(v) + UP * 0.3), UP, (math.tau * R / 10 * 0.88, 11, 30), W.BLUE if abs(v) < 0.6 else NIGHT, "she had fourteen children so she was up", 446, 1130) for v in np.linspace(-math.pi, math.pi, 10, endpoint=False)]
    pc = T + g * 240 + UP * 290; ax = W.unit(g * 0.93 - UP * 0.36); a_, b_ = W.tangent_pair(ax)
    for m in range(6): z = (m + 0.5) / 6; R = 122 * math.sin(math.pi * (0.2 + 0.52 * z)) ; k = round(math.tau * R / 46); [fill(w, pc + ax * (-110 + 210 * z) + (a_ * math.cos(v) + b_ * math.sin(v)) * R, a_ * math.cos(v) + b_ * math.sin(v), ax, (math.tau * R / k * 0.92, 13, 33), W.BLUE if m == 5 else WALL, "and then she threw the pot", 446, 1130) for v in np.linspace(0, math.tau, k, endpoint=False)]
    for m in range(3): [fill(w, pc + W.unit(a_ * (1 if a_[1] < 0 else -1) + ax * -0.4) * 128 + ax * (40 * (m - 1)), a_, ax, (22, 26, 34), WALL, "and then she threw the pot", 446, 1130)]
    lip = pc + ax * 120
    for i in range(110):
        t = (i * 0.618) % 1; v = i * W.GOLDEN; q = lip + g * (30 + 70 * t) + s_ * (34 + 60 * t) * math.cos(v) * ((i * 0.7549) % 1) - UP * (20 + 60 * t + 420 * t * t) + ax * 14; (fill(w, q, W.unit(P(math.cos(v), 0.3, math.sin(v))), W.unit(-UP + g * 0.3), (22, 13, 52), W.BLUE if i % 7 == 0 else SOUP, "it had got rice in it and leeks", 446, 1130) if i % 6 else ball(q + g * 30, 21, SOUP, "it had got rice in it and leeks", 16, 9))
    # they were coming up the ladder, and he took the ladder with him, and all the ones who were on it
    A = P(330, -860, -640); B = P(130, -160, -790); u = W.unit(B - A); r_ = W.unit(np.cross(u, P(0.3, 0.1, -1)));
    for e in (-1, 1): rod(A + r_ * 58 * e, B + r_ * 58 * e, 17, SOUP, "he took the ladder with him", 50)
    for m in range(13): fill(w, A + (B - A) * (m + 0.5) / 13, np.cross(u, r_), r_, (14, 14, 100), W.BLUE if m % 3 == 0 else SOUP, "he took the ladder with him", 446, 1130)
    fr = W.unit(np.cross(r_, u)); fr = fr if fr[2] < 0 else -fr
    for m, t in enumerate((0.95, 0.56, 0.17)): b = A + (B - A) * t + fr * 66 - u * 130; lean = W.unit(u + fr * (0.75 - 0.25 * m) + r_ * 0.2); man(w, b, lean, W.unit(-fr + lean * (fr @ lean)), NIGHT if m % 2 else WALL, 1.2, ((0.6, 2.6), (0.8, 2.5)), 0.5, part="they had blacked their faces"); h = b + lean * 236; ball(h, 40, NIGHT if m % 2 == 0 else WALL, "they had blacked their faces", 24, 11); [ball(h + fr * 34 + r_ * 15 * e, 9, W.BLUE, "they had blacked their faces", 10, 7) for e in (-1, 1)]; ball(h + lean * 20, P(48, 34, 48), W.BLUE, "they had blacked their faces", 24, 10)
    # and there were more of them, all along
    for n, (a0, e) in enumerate(((-52, 1), (-28, 1), (-148, -1), (-172, -1))):
        a = math.radians(a0); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); A = o * 860 - UP * 640; B = o * 775 - UP * (40 if n in (1, 3) else 160); [rod(A + t * 44 * s2, B + t * 44 * s2, 14, SOUP, "there was a duke outside and he wanted it", 50) for s2 in (-1, 1)]; [fill(w, A + (B - A) * (m + 0.5) / 9, o, t, (13, 13, 76), SOUP, "there was a duke outside and he wanted it", 446, 1130) for m in range(9)]; b = A + (B - A) * 0.35 + o * 60; man(w, b, W.unit(UP - o * 0.12), W.unit(-o), WALL if n % 2 else NIGHT, 1.15, ((0.7, 2.5), (0.7, 2.2)), 0.6, part="there was a duke outside and he wanted it"); ball(b + UP * 226 - o * 24, P(42, 40, 42), W.BLUE, "there was a duke outside and he wanted it", 24, 10)
    # they were all in bed, and then everybody woke up
    for n in range(13):
        a = math.radians(8 + 164 * n / 12); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); H = 230 + 70 * ((n * 5) % 4); q = o * (540 + 40 * (n % 2)) + UP * 40; [fill(w, q + UP * 56 * (m + 0.5) + t * 52 * (i - 0.5), -o, UP, (48 if (m + i) % 2 else 28, 14, 52), SOUP if (m + i) % 2 == 0 else (NIGHT, WALL)[n % 2], "they were all in bed", 446, 1130) for m in range(round(H / 56)) for i in (0, 1)]; [fill(w, q + UP * (H + 26 + 44 * m) + t * e * (44 - 26 * m), W.unit(UP + t * e * 1.2), W.unit(UP - t * e * 0.9), (70, 12, 62), W.BLUE if m else (WALL, NIGHT)[n % 2], "they were all in bed", 446, 1130) for m in (0, 1) for e in (-1, 1)]
    q = P(-420, 40, 560); tube(w, [q, q + UP * 420], [62, 56], WALL, "there was a bell and nobody rang it", 8, 60, lambda t, k: W.BLUE if k % 3 == 2 else WALL); [fill(w, q + UP * (450 + 60 * m) + P(math.cos(v), 0, math.sin(v)) * (58 - 20 * m), W.unit(P(math.cos(v), 0, math.sin(v)) + UP * 0.4), UP, (40 - 12 * m, 12, 60), NIGHT, "there was a bell and nobody rang it", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    M_ = P(480, 730, 200); disc(M_, W.unit(P(-0.3, -0.35, -1)), 96, W.BLUE, "it was the longest night there is", 34, 12)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had got rice in it and leeks", "she had fourteen children so she was up", "and then she threw the pot", "they had blacked their faces")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "soup": eye([-150, 0, -1900], [-30, -60, -680], 46),
    "ladder": eye([700, -400, -1600], [180, -480, -690], 52),
    "town": eye([-300, 520, -1200], [40, 60, 300], 74),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Gaslights", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 2), ("Mouse", "Time", 3), ("StarMole", "Space", 4), ("Bathypterois", "Charge", 4), ("Duskbat", "Time", 4))]
HIVES = []
