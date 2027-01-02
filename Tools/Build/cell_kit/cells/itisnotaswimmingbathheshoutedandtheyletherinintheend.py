"""It is a thing and you can turn it and it is the same.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisnotaswimmingbathheshoutedandtheyletherinintheend"
SEED = 3657
NAME = "Her Hair Was Coming Down and She Did Not Stop Talking"
DESCRIPTION = "They said she could not be a teacher there because she was a lady. And one of them said, what will the soldiers think, when they come home and it is a lady. And another one banged on the table, and he said, this is a university, it is not a swimming bath. And so they put his name on the door, and it was her in the room. And they did not pay her for seven years. And she did have a swimming bath, it was in the river, and it was only for men, and she went in anyway. And she had an umbrella and it was broken, and somebody said they would mend it, and she said, but it is not raining. And she talked so fast, and her hair all came down, and she put her hankie in her blouse and she pulled it out and she waved it. And there was a pudding, and she had the same one every day, at the same table. And what she found out was this. If you can turn a thing round and it is still the same, then there is something that never gets used up. And if it is the same tomorrow then there is something else that never gets used up. And it is true of everything there is. And a very famous man with a lot of hair read it, and he said, she should have been teaching all of us."
SUBJECT = "Emmy Noether's theorem of 1915 to 1918, that every continuous symmetry gives a conserved quantity, and her unpaid lectures at Gottingen under David Hilbert's name."
ORIGIN = {
    "maker": "a lady who was not on the door",
    "today": "it has gone round once and it is the same",
    "needs": "somebody to say it back to her",
}
TURN, SAME, POOL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # if you can turn a thing and it is still the same: everything here is six, and there are three wheels of it, one inside the next, and the core is what never gets used up
    def six(fn):
        for s_ in range(6):
            q = math.tau * s_ / 6; c_, s2 = math.cos(q), math.sin(q); fn(s_, lambda v: P(v[0] * c_ - v[1] * s2, v[0] * s2 + v[1] * c_, v[2]))
    def petal(s_, R_):                                                        # a big ribbon loop, six times
        for m in range(22):
            t = math.tau * m / 22; r = 760 + 250 * math.cos(t); a = 0.40 * math.sin(t) + 0.08 * math.sin(2 * t); z = 150 * math.sin(t); p = R_(P(r * math.cos(a), r * math.sin(a), z)); t2 = t + 0.1; r2 = 760 + 250 * math.cos(t2); a2 = 0.40 * math.sin(t2) + 0.08 * math.sin(2 * t2); d = W.unit(R_(P(r2 * math.cos(a2), r2 * math.sin(a2), 150 * math.sin(t2))) - p)
            nn = W.unit(R_(P(0.5 * math.sin(t), 0, -1))); side = np.cross(d, nn); [fill(w, p + side * 34 * v, nn, d, (32, 18, 74), W.BLUE if v == 0 else TURN, "if you can turn it round and it is still the same", 446, 1130) for v in (-1, 0, 1) if 500 < np.linalg.norm(p + side * 34 * v) < 1100]
    six(petal)
    def star(s_, R_):                                                         # and in between there is a thing that points out, and it has an answer underneath
        for m in range(5):
            for e in (-1, 1): p = R_(P((560 + 96 * m) * math.cos(math.pi / 6) + e * (44 - 9 * m) * -0.5, (560 + 96 * m) * 0.5 + e * (44 - 9 * m) * 0.866, -60 + 20 * m)); fill(w, p, W.unit(R_(P(-0.25 * e * 0.5, 0.25 * e * 0.866, -1))), W.unit(R_(P(0.866, 0.5, 0))), (64 - 10 * m, 24, 90), W.BLUE if m == 2 else SAME, "then there is something that never gets used up", 446, 1130) if 500 < np.linalg.norm(p) < 1096 else None
        c = R_(P(1010 * math.cos(math.pi / 6), 505, 0)); ball(c * 1.0 if np.linalg.norm(c) < 1040 else c * (1030 / np.linalg.norm(c)), 58, SAME, "then there is something that never gets used up", 26, 14)
    six(star)
    for k in range(48): q = math.tau * k / 48; o = P(math.cos(q), math.sin(q), 0); [fill(w, o * R + Z * z, W.unit(o * (0.4 if z else 0) - Z), P(-o[1], o[0], 0), (46, 18, math.tau * R / 48 * 0.93), (W.BLUE if k % 8 == 0 else D_), "if it is the same tomorrow", 446, 1130) for R, z, D_ in ((505, -70, POOL), (560, 190, SAME), (560, 260, POOL), (620, 330, SAME), (690, 390, POOL)) if np.linalg.norm(o * R + Z * z) > 500]
    # and there was a river with a bath in it, and she went in anyway
    for i in range(-7, 8):
        for j in range(4): z = -800 + 120 * j; x = 108 * i; p = P(x, -800 + 18 * math.sin(i * 0.9 + j * 0.8) , z * 0.8); (fill(w, p, W.unit(P(-0.2 * math.cos(i * 0.9 + j), 1, 0)), X, (112, 14, 100), W.BLUE if (i + 2 * j) % 5 == 0 else POOL, "it was only for men and she went in anyway", 446, 1130) if np.linalg.norm(p) < 1092 else None)
    her = P(-60, -770, -640); man(w, her, UP, W.unit(P(0.5, 0, -0.9)), SAME, 2.0, ((0.9, 2.6), (1.4, 1.2)), 0.2, part="her hair was coming down and she waved her hankie") if np.linalg.norm(her) < 1130 else None; h = her + UP * 386; hd(h, 72, P(0.4, 0.1, -0.9), W.BLUE, TURN, "her hair was coming down and she waved her hankie", 1.6); ball(h + UP * 78 - Z * -10, 32, TURN, "her hair was coming down and she waved her hankie", 16, 12); [fill(w, h + P(-150 - 34 * m, 90 + 24 * math.sin(m * 1.6), -30), P(0.3 * math.cos(m * 1.6), 0.2, -1), UP, (36, 11, 70), W.BLUE, "her hair was coming down and she waved her hankie", 446, 1130) for m in range(3)]
    ub = P(400, -520, -620); [fill(w, ub + P(math.cos(q) * 110 * (0.4 + 0.6 * m), 70 - 50 * m, math.sin(q) * 110 * (0.4 + 0.6 * m)), W.unit(P(math.cos(q), 0.9, math.sin(q))), P(-math.sin(q), 0, math.cos(q)), (74, 13, math.tau * 110 * (0.4 + 0.6 * m) / 8 * 0.9), SAME if z_ % 2 else W.BLUE, "it was broken and it was not raining", 446, 1130) for m in (0, 1) for z_ in range(8) for q in [math.tau * z_ / 8] if not (m == 1 and z_ == 2)]; rod(ub - UP * 170, ub + UP * 60, 13, TURN, "it was broken and it was not raining", 44, 3)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her hair was coming down and she waved her hankie", "it was broken and it was not raining", "then there is something that never gets used up", "if you can turn it round and it is still the same")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "same": eye([0, 20, -2050], [0, -20, 0], 86),
    "her": eye([240, -420, -1750], [40, -480, -300], 60),
    "round": eye([1250, 500, -1150], [0, 0, 0], 80),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Knotwork", "cytoplasm": ("Cog", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cotylorhiza", "Time", 4), ("SlipperLobster", "Mass", 4), ("Parthenope", "Charge", 4), ("SpiderCrab", "Space", 4), ("CombJelly", "Time", 4))]
HIVES = []
