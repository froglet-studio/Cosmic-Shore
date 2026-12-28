"""It is a pail and it is not on her head any more.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadgotasfarasthedress"
SEED = 3405
NAME = "She Had Only Meant to Shake Her Head at Him"
DESCRIPTION = "She was going to market and she had a pail of milk, and it was on her head, and she was very good at it. She did not even have to hold on. And it was a nice long road and there was nothing to do but think. And she thought, this will get me some money. And I will buy some eggs with it, three hundred. And some will be bad, and the rat will have some, but there will be two hundred and fifty chicks. And they will be ready by Christmas, and that is when everybody wants one. And so I will have enough for a new dress. And it will be green. No, blue, because of my hair. And I will wear it to the fair. And all of the boys will come over, and they will say, will you dance with me. And that one from the mill will be there, and he laughed at my shoes. And he will come over as well. And he will have combed his hair. And he will say, will you. And I will not say anything. I will only just put my nose in the air and I will go like this. And she did. And there was a bit of a gap, and she had time to look up. And it was very white, and it came out all in one piece, and it had a kind of a point on it. And there went the dress. And there went the chickens, two hundred and fifty of them, all running in different directions. And there was a cat. There always is. And her mum said, well, and what did you get for it. And she said, I nearly had a dance."
SUBJECT = "The Milkmaid and Her Pail, Aesop and La Fontaine, Perrette: counting chickens before they are hatched, the spilt milk, the gown, a toss of the head."
ORIGIN = {
    "maker": "her, with her nose",
    "today": "it is about half way down",
    "needs": "to go back to where the boys came over",
}
MILK, GIRL, PAIL = W.TEAMS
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
    ax = W.unit(P(-0.42, 0.40, 0.80)); sx = W.unit(np.cross(UP, ax)); sz = np.cross(sx, ax)                 # it is not on her head any more
    for h in range(8):
        R = 512 + 17 * h; k = round(math.tau * R / 86)
        for i in range(k):
            a = math.tau * i / k; e = sx * math.cos(a) + sz * math.sin(a); p = -ax * (-330 + 88 * h) * 1.0 + e * R; p = ax * (330 - 88 * h) + e * R
            fill(w, p, e, ax, (math.tau * R / k * 0.95, 24, 85), W.BLUE if h in (1, 6) else PAIL if (i + (h % 2) * 0) % 6 else GIRL, "a pail of milk", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
    for r in range(3, 6): R = 86 * r + 50; k = round(math.tau * R / 84); [fill(w, ax * 440 + (sx * math.cos(a) + sz * math.sin(a)) * R, ax, sx * math.cos(a) + sz * math.sin(a), (84, 24, math.tau * R / k * 0.95), PAIL if (i + r) % 5 else W.BLUE, "a pail of milk", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for r in range(0, 3): R = 86 * r + 50; k = max(4, round(math.tau * R / 84)); [fill(w, ax * 446 + (sx * math.cos(a) + sz * math.sin(a)) * R, ax, sx * math.cos(a) + sz * math.sin(a), (84, 24, math.tau * R / k * 0.95), PAIL if (i + r) % 5 else W.BLUE, "a pail of milk", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for i in range(40): a = math.tau * i / 40; e = sx * math.cos(a) + sz * math.sin(a); fill(w, -ax * 330 + e * 652, e, W.unit(np.cross(ax, e)), (50, 46, 98), GIRL if i % 4 else W.BLUE, "a pail of milk", 446, 1130)
    for i in range(23): a = math.pi * (i + 0.5) / 23; e = sx * math.cos(a) - W.unit(np.cross(sx, ax) * 0.9 + ax * 0.5) * math.sin(a); p = -ax * 320 + e * 720; fill(w, p, W.unit(np.cross(e, sz)), W.unit(-sx * math.sin(a) - W.unit(np.cross(sx, ax) * 0.9 + ax * 0.5) * math.cos(a)), (40, 40, 92), W.BLUE if i in (10, 11, 12) else PAIL, "she did not even have to hold on", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
    for i in range(210):                                                      # it came out all in one piece, and it had a kind of a point on it
        a = i * W.GOLDEN; t = ((i * 0.7549) % 1); c0 = -ax * 430; path = c0 + P(420 * t, -500 * t ** 1.4, -330 * t); R = (430 * (1 - t) ** 0.7 + 70 * t) * (1 + 0.12 * math.sin(3 * a + 6 * t)); d = W.unit(P(420, -700 * t ** 0.4, -330)); u, v = W.tangent_pair(d); e = u * math.cos(a) + v * math.sin(a); p = path + e * R; fill(w, p, e, d, (84 - 34 * t, 20, 92), W.BLUE if i % 7 == 0 else MILK, "it came out all in one piece", 446, 1130) if 450 < np.linalg.norm(p) < 1095 and not (p[2] < 0 and math.hypot(p[0], p[1] - 40) < 400) else None
    for n in range(34): a = n * W.GOLDEN; r = 560 + 330 * ((n * 0.618) % 1); p = P(300 + 0.5 * math.cos(a) * r, -420 + 0.62 * math.sin(a) * r, -640 + 0.2 * r * math.cos(a * 2)); ball(p, 22 + 14 * (n % 3), MILK if n % 4 else W.BLUE, "it was very white", 19, 12) if 500 < np.linalg.norm(p) < 1080 else None
    for i in range(44): a = math.tau * i / 44; e = P(math.cos(a), 0, math.sin(a)); [fill(w, P(300, -900 + 48 * q * (1 + 0.5 * (i % 3)), -430) + e * (230 + 34 * q), W.unit(e * -0.8 + UP * 0.4), W.unit(UP + e * 0.7), (36 - 6 * q, 15, 50), W.BLUE if q == 2 else MILK, "and there went the dress", 446, 1130) for q in range(1 + i % 3) if np.linalg.norm(P(300, -900, -430) + e * 260) < 1085]
    gl = P(-370, -930, -520); f = W.unit(P(0.55, 0, -0.9)); s = np.cross(UP, f)                 # i will only just put my nose in the air
    for h in range(7): R = 150 - 13 * h; [fill(w, gl + UP * (22 + 42 * h) + (X * math.cos(a) + Z * math.sin(a)) * R, X * math.cos(a) + Z * math.sin(a) + UP * 0.35, UP - (X * math.cos(a) + Z * math.sin(a)) * 0.35, (math.tau * R / 16 * 0.94, 15, 40), W.BLUE if h == 1 or (i % 4 == 0 and h < 5) else GIRL, "i will put my nose in the air", 446, 1130) for i, a in enumerate([math.tau * z / 16 for z in range(16)]) if np.linalg.norm(gl + UP * (22 + 42 * h) + (X * math.cos(a) + Z * math.sin(a)) * R) < 1100]
    tube(w, [gl + UP * 300, gl + UP * 380, gl + UP * 440], [68, 76, 44], PAIL, "i will put my nose in the air", 11, 38, lambda t, k: W.BLUE if k == 1 else PAIL); hd = gl + UP * 516 - f * 16; ball(hd, 70, PAIL, "i will put my nose in the air", 28, 14, lambda q: GIRL if q @ f < -0.1 or q[1] > 0.6 else PAIL); fill(w, hd + f * 78 + UP * 30, UP, f + UP * 0.8, (22, 20, 42), PAIL, "i will put my nose in the air", 446, 1130); [ball(hd + f * 54 + s * g * 32 + UP * 34, 11, W.BLUE, "i will put my nose in the air", 10, 10) for g in (-1, 1)]
    [ball(hd - f * 66 + s * g * 50 - UP * (30 + 40 * m), 26 - 3 * m, GIRL, "i will put my nose in the air", 18, 12) for g in (-1, 1) for m in range(4)]; disc(hd + UP * 70 - f * 14, UP - f * 0.3, 58, W.BLUE, "she did not even have to hold on", 26, 14)
    for g in (-1, 1): tube(w, [gl + UP * 412 + s * g * 62, gl + UP * 350 + s * g * 146, gl + UP * 290 + s * g * 74], [24, 20, 17], PAIL, "i will put my nose in the air", 7, 34, lambda t, k: GIRL if t < 0.4 else PAIL)
    for n in range(17):                                                       # all running in different directions
        a = math.radians(-150 + 21 * n); r = 780 + 90 * (n % 3 - 1); c = P(math.cos(a) * r, -880 + 14 * (n % 2), math.sin(a) * r)
        if np.linalg.norm(c - gl) < 230 or np.linalg.norm(c - P(300, -900, -430)) < 260: continue
        f3 = W.unit(P(math.cos(a + 0.9 * (-1) ** n), 0, math.sin(a + 0.9 * (-1) ** n))); s3 = np.cross(UP, f3); ball(c, (46, 40, 46), PAIL, "there went the chickens", 23, 12, lambda q: W.BLUE if q[1] > 0.7 else PAIL); ball(c + f3 * 44 + UP * 38, 24, PAIL, "there went the chickens", 16, 11); fill(w, c + f3 * 76 + UP * 36, UP, f3, (13, 12, 24), GIRL, "there went the chickens", 446, 1130); [fill(w, c + s3 * g * 48 + UP * 12, s3 * g + UP * 0.5, -f3 + UP * 0.5, (30, 12, 46), GIRL, "there went the chickens", 446, 1130) for g in (-1, 1)]; [rod(c - UP * 30 + s3 * g * 18, c - UP * 72 + s3 * g * 18 + f3 * 26 * g, 11, W.BLUE, "there went the chickens", 24) for g in (-1, 1)]
    dr = P(690, 380, -330)                                                    # and it will be green, no, blue, because of my hair
    for h in range(9): R = (60, 78, 66, 52, 74, 100, 126, 152, 176)[h]; [fill(w, dr + UP * (180 - 52 * h) + (X * math.cos(a) + Z * math.sin(a)) * R, X * math.cos(a) + Z * math.sin(a), UP, (math.tau * R / 14 * 0.94, 13, 50), W.BLUE if h == 8 or (h > 3 and i % 3 == 0) else GIRL, "it will be green, no, blue", 446, 1130) for i, a in enumerate([math.tau * z / 14 for z in range(14)]) if np.linalg.norm(dr + UP * (180 - 52 * h) + (X * math.cos(a) + Z * math.sin(a)) * R) < 1090]; [tube(w, [dr + UP * 170 + X * g * 60, dr + UP * 130 + X * g * 130, dr + UP * 60 + X * g * 170], [30, 26, 34], GIRL, "it will be green, no, blue", 8, 36, lambda t, k: W.BLUE if t > 0.8 else GIRL) for g in (-1, 1)]
    ct = P(560, -890, -610); ball(ct + UP * 30, (40, 34, 66), GIRL, "there was a cat, there always is", 24, 12); ball(ct + P(-10, 74, -58), 32, GIRL, "there was a cat, there always is", 18, 12); [fill(w, ct + P(-10 + g * 20, 112, -58), -Z, UP, (17, 12, 28), W.BLUE, "there was a cat, there always is", 446, 1130) for g in (-1, 1)]; tube(w, [ct + P(0, 40, 66), ct + P(20, 100, 110), ct + P(-10, 170, 100)], [13, 12, 9], GIRL, "there was a cat, there always is", 6, 32)
    for x in range(-12, 13): [fill(w, P(x * 82, -960 + 16 * math.sin(x * 0.6) * math.cos(z * 0.5), z * 82), UP, X, (78, 16, 78), (W.BLUE if x % 2 else PAIL) if abs(x * 82 + 0.5 * z * 82 + 120) < 130 else W.BLUE if (x + z * 2) % 5 == 0 else GIRL if (x + z) % 2 else MILK, "it was a nice long road", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 82, -960, z * 82)) < 1085]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "i will put my nose in the air", "there was a cat, there always is", "she did not even have to hold on", "there went the chickens", "it will be green, no, blue", "a pail of milk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "girl": eye([-260, -460, -1640], [-120, -600, 0], 62),
    "pour": eye([1080, 60, -1160], [120, -120, 0], 84),
    "above": eye([-900, 800, -900], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Splash", "membrane": "Blossom", "cytoplasm": ("Feather", "streams"), "sky": "Hamlet"}
FLORA = [
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.6},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Mass", 2), ("Spoonbill", "Space", 5), ("Quetzal", "Charge", 4), ("ViolinBeetle", "Time", 4), ("Lampris", "Space", 4))]
HIVES = []
