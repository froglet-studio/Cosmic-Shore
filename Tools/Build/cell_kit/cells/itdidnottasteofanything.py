"""It is a coat and it is made of reeds and she is in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdidnottasteofanything"
SEED = 3397
NAME = "She Said the Same as You Like Meat Likes Salt"
DESCRIPTION = "He had three daughters and he said, how much do you like me. And the first one said, as much as I like being alive. And that was good. And the second one said, better than all of the world. And that was good. And the little one thought about it. And she said, I like you the way that meat likes salt. And he said, right, you can go. And he shut the door. And she went, and she came to a marsh. And she picked a lot of rushes, and she made them into a sort of a coat with a hood on it, so that it went all over her, and nobody could see her good dress. And she went to a big house and she said, have you got any washing up. And they had. And there was a dance, and she said that she was too tired. And when they had all gone, she took it off, and she had a wash, and she went. And the son of the house would not dance with anybody else. And in the morning they said, you should have seen her. And she said, I should have liked to. And it was three nights. And he gave her a ring, and she put it in his porridge. And that was that, so they had a wedding. And her dad was asked and he did not know who it was. And she said to the cook, do not put any salt in, in any of it. And everybody had some, and nobody said anything. And he had some of the meat, and he put his fork down. And he had a bit of the other meat. And he started to cry. And he said, I had a daughter. And she was sitting next to him the whole time."
SUBJECT = "Cap o' Rushes, English fairy tale from Suffolk, Joseph Jacobs: love like salt, King Lear, the cloak and hood of rushes, scullery maid, the ring in the gruel, wedding feast without salt."
ORIGIN = {
    "maker": "she did, in a marsh, and it took all day",
    "today": "he has put his fork down",
    "needs": "some salt",
}
TABLE, RUSH, DRESS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def pt_(a, y, r): return P(math.sin(a) * r, y, -math.cos(a) * r * 0.86 + 40)
    for L in range(6):                                                        # it went all over her
        yt = 300 - 200 * L; r0 = 520 + 66 * L; k = 34 + 5 * L
        for i in range(k):
            a = math.tau * (i + 0.5 * (L % 2)) / k - math.pi; op = abs(a) < (0.86 if L < 3 else 0.62 - 0.08 * (L - 3))
            if op: continue
            dn = 4 + (i * 7 + L) % 2
            for m in range(dn):
                p = pt_(a + 0.03 * math.sin(i * 3.1) * m, yt - 54 * m, r0 + 20 * m + 10 * (i % 3)); 
                if np.linalg.norm(p) > 1108 or p[1] < -930: continue
                fill(w, p, pt_(a, 0.35, 1) - P(0, 0, 40), W.unit(P(0.12 * math.sin(i * 3.1), -1, 0) + pt_(a, 0, 0.34) - P(0, 0, 13.6) * 0), (math.tau * r0 / k * 0.62, 19, 53), DRESS if m == 0 and L else W.BLUE if (i + m * 2 + L) % 7 == 0 else RUSH, "a coat made of reeds", 446, 1130)
    for m in range(9):                                                        # with a hood on it
        t = m / 8; zc = -330 + 74 * m; R = 505 + 44 * math.sin(t * math.pi) - 210 * t * t; k = max(8, round(math.pi * 1.36 * R / 82)); [fill(w, P(math.cos(a) * R, 40 + math.sin(a) * R * 1.12 + 50 * t, zc), P(math.cos(a), math.sin(a), 0.5 * t), Z, (math.pi * 1.36 * R / k * 0.9, 20, 71), W.BLUE if (i * 2 + m) % 7 == 0 else DRESS if m == 0 else RUSH, "with a hood on it", 446, 1130) for i, a in enumerate([math.radians(-32 + 244 * (v + 0.5) / k) for v in range(k)])]
    for i in range(46): a = math.radians(-34 + 248 * i / 45); e = P(math.cos(a), math.sin(a) * 1.12, 0); d = W.unit(e + P(0.35 * math.sin(i * 2.3), 0.1, -0.25)); L = 2 + i % 3; [fill(w, P(0, 40, -350) + e * 530 + d * (28 + 52 * m), P(0, 0.1, -1), d, (24 if m < L else 46, 18 if m < L else 38, 52), RUSH if m < L else TABLE, "she picked a lot of rushes", 446, 1130) for m in range(L + 1) if np.linalg.norm(P(0, 40, -350) + e * 530 + d * (28 + 52 * m)) < 1105]
    for h in range(8): [fill(w, P((x + 0.5 * (h % 2)) * 80, -440 - 62 * h, -470 - 14 * h + 0.0009 * (x * 80) ** 2), -Z + UP * 0.2, UP, (77, 18, 58), W.BLUE if h % 4 == 2 and x % 2 else DRESS if (x + h) % 4 else TABLE, "nobody could see her good dress", 446, 1130) for x in range(-3 - h // 2, 4 + h // 2) if np.linalg.norm(P(x * 80, -440 - 62 * h, -470 - 14 * h)) < 1100]
    for g in (-1, 1): tube(w, [P(g * 560, -120, -260), P(g * 600, -300, -440), P(g * 440, -430, -640), P(g * 230, -450, -760)], [70, 60, 50, 40], DRESS, "have you got any washing up", 11, 44, lambda t, k: W.BLUE if k % 4 == 1 else TABLE if t > 0.84 else DRESS)
    pb = P(0, -470, -800); [fill(w, pb + P(math.cos(a) * (80 + 30 * h), 38 * h, math.sin(a) * (80 + 30 * h)), P(math.cos(a), -0.6, math.sin(a)), UP, (math.tau * (80 + 30 * h) / 16 * 0.94, 15, 40), W.BLUE if h == 3 else TABLE, "she put it in his porridge", 446, 1130) for h in range(4) for a in [math.tau * z / 16 for z in range(16)]]; [fill(w, pb + P(math.cos(i * 2.4) * 140 * math.sqrt(i / 30), 116, math.sin(i * 2.4) * 140 * math.sqrt(i / 30)), UP, X, (44, 18, 44), RUSH if i % 3 else W.BLUE, "she put it in his porridge", 446, 1130) for i in range(30)]; [fill(w, pb + P(math.cos(a) * 46, 180 + math.sin(a) * 46, 0), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (26, 16, 26), DRESS, "she put it in his porridge", 446, 1130) for a in [math.tau * z / 11 for z in range(11)]]
    tb = P(640, -560, -430)                                                   # he had some of the meat
    [fill(w, tb + P(x * 78, 0, z * 78), UP, X, (75, 26, 75), W.BLUE if (x + z) % 2 else TABLE, "do not put any salt in", 446, 1130) for x in range(-3, 4) for z in range(-3, 4) if np.linalg.norm(tb + P(x * 78, 0, z * 78)) < 1090]; [rod(tb + P(x * 200, -20, z * 200), tb + P(x * 200, -330, z * 200), 34, TABLE, "do not put any salt in", 60) for x in (-1, 1) for z in (-1, 1) if np.linalg.norm(tb + P(x * 200, -330, z * 200)) < 1120]
    jt = tb + P(-60, 70, -90); rows(jt, (110, 62, 78), 34, 14, "the way that meat likes salt", lambda q, m, i: W.BLUE if (m + i) % 6 == 0 else DRESS); rod(jt + P(100, 10, 0), jt + P(190, 30, 0), 26, W.BLUE, "the way that meat likes salt", 40); disc(jt - UP * 48, UP, 130, TABLE, "the way that meat likes salt", 40, 11)
    dd = tb + P(170, 20, 150); sit(w, dd, W.unit(P(-0.7, 0, -1)), RUSH, 1.45, ((1.0, 0.7), (0.7, 1.3)), "he started to cry") if np.linalg.norm(dd + UP * 250) < 1090 else None; [fill(w, dd + P(-60 - 22 * m, 190 - 40 * m, -70 - 14 * m), P(-0.5, 0.3, -1), UP, (20, 16, 32), W.BLUE, "he started to cry", 446, 1130) for m in range(5)]
    sp = P(-690, -560, -400)                                                  # the salt
    [fill(w, sp + P(math.cos(a) * (150 - 9 * h), -250 + 70 * h, math.sin(a) * (150 - 9 * h)), P(math.cos(a), 0.12, math.sin(a)), UP, (math.tau * (150 - 9 * h) / 16 * 0.94, 20, 67), W.BLUE if h in (1, 5) else TABLE, "you like meat likes salt", 446, 1130) for h in range(7) for a in [math.tau * z / 16 for z in range(16)] if np.linalg.norm(sp + P(math.cos(a) * 150, -250 + 70 * h, math.sin(a) * 150)) < 1100]; [fill(w, sp + P(math.cos(i * 2.4) * 100 * math.sqrt(i / 40), 250 + 60 * (1 - math.sqrt(i / 40)), math.sin(i * 2.4) * 100 * math.sqrt(i / 40)), UP + P(math.sin(i), 0, math.cos(i)) * 0.4, X, (32, 26, 32), RUSH if i % 3 == 0 else W.BLUE, "you like meat likes salt", 446, 1130) for i in range(40)]
    for n in range(26):                                                       # she came to a marsh
        a = math.radians(20 + 140 * n / 25); r = 860 + 110 * (n % 3 - 1); b = P(math.cos(a) * r, -780, math.sin(a) * r); H = 5 + (n * 3) % 5; t0 = W.unit(P(0.1 * math.sin(n * 2), 1, 0.1 * math.cos(n))); [fill(w, b + t0 * (30 + 74 * h), Z, t0, (20 if h < H else 50, 20 if h < H else 50, 72), RUSH if h < H else TABLE, "she came to a marsh", 446, 1130) for h in range(H + 1) if np.linalg.norm(b + t0 * (30 + 74 * h)) < 1110]
    for x in range(-12, 13): [fill(w, P(x * 86, -930, z * 86), UP, X, (81, 15, 81), W.BLUE if (x + z * 2) % 5 == 0 else DRESS if (x + z) % 2 else TABLE, "she came to a marsh and then a kitchen", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 86, -930, z * 86)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she put it in his porridge", "he started to cry", "the way that meat likes salt", "have you got any washing up", "do not put any salt in", "you like meat likes salt", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bowl": eye([60, -300, -1640], [40, -480, 0], 60),
    "side": eye([-1120, 160, -940], [0, 0, 0], 88),
    "dad": eye([1160, -240, -960], [300, -360, -100], 72),
}
PARTS = {"nucleus": "Allthecreases", "membrane": "Bulrushes", "cytoplasm": ("Salt", "streams"), "sky": "Rushes"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argusianus", "Mass", 4), ("Pseudobiceros", "Time", 4), ("ViolinBeetle", "Charge", 4), ("Spoonbill", "Space", 5), ("Buceros", "Time", 4))]
HIVES = []
