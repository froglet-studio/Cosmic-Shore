"""He has gone round the corner and the leg has not.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtwoofthemandhetookoneoffforthepicture"
SEED = 3749
NAME = "It Was Buried by Itself and It Had Its Own Band"
DESCRIPTION = "There was a general, and he was the president, and then he was not, and then he was again, and he did it eleven times. And there was a war, and it was about some cakes. And there was a cannon ball. And it took his leg off, just under the knee. And he had it put in a garden. And then he was the president again, and he thought about it. And he had it dug up. And it went in a glass coach, and there were soldiers in front and there were soldiers behind, and there was a band. And there was a poem. And they put it up on a pillar with a gold thing on top. And everybody had to take their hat off. And then he was not the president any more. And they pulled down the pillar, and they ran all round the town with it, and shouted. And he had another one by then, and it was cork, and it had a boot on. And he was having his dinner by the road, and it was a chicken, and he had taken it off to be comfy. And some soldiers came out of the bushes. And he got on his horse and he went, and there it was by the plate. And they had the chicken. And they took it home to Illinois, and it was a dime to have a look at it. And some of them used it for a baseball bat. And they have been asked for it back. And they have said that they are thinking about it."
SUBJECT = "General Santa Anna's leg, buried with full military honours in Mexico City in 1842, and his cork leg captured by Illinois soldiers."
ORIGIN = {
    "maker": "a general, eleven times president",
    "today": "it is having a procession, and he is walking behind it",
    "needs": "a stick, and somebody to say how it happened",
}
GOLD, SOLDIERS, LEG = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it went in a glass coach, and there were soldiers in front, and there were soldiers behind
    for r in range(4):
        R = 590 + 82 * r; k = round(math.tau * R / 96); [fill(w, P(math.cos(a) * R, -500, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (76, 13, math.tau * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else SOLDIERS if r in (0, 3) else GOLD, "they ran all round the town with it", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for n in range(22):
        a = math.radians(-46 + 272 * n / 21); 
        for j_ in (0, 1):
            o = P(math.cos(a), 0, math.sin(a)); f = P(math.sin(a), 0, -math.cos(a)); b = o * (650 + 140 * j_) - UP * 490; band = n in (16, 17, 18, 19); C_ = GOLD if band else SOLDIERS; man(w, b, UP, f, C_, 1.15, ((1.3, 1.4), (1.2, 1.5)) if band else ((0.5, 0.7), (0.4, 0.6)), 0.9, part="soldiers in front and soldiers behind"); h = b + UP * 226; ball(h, 33, W.BLUE, "soldiers in front and soldiers behind", 21, 10); tube(w, [h + UP * 24, h + UP * 92], [33, 36], C_ if (n + j_) % 2 else LEG, "soldiers in front and soldiers behind", 7, 32); (tube(w, [b + f * 74 + UP * 130, b + f * 74 + UP * 190], [48, 48], W.BLUE, "there was a band", 9, 30) if band and j_ else rod(b + np.cross(UP, f) * 34 + UP * 150, b + np.cross(UP, f) * 34 + UP * 330, 8, W.BLUE, "soldiers in front and soldiers behind", 46) if not band else None)
    # the leg, in the coach, with the curtains open
    a = math.radians(-82); o = P(math.cos(a), 0, math.sin(a)); f = P(math.sin(a), 0, -math.cos(a)); s_ = np.cross(UP, f); c = o * 690 - UP * 400
    for i in range(-3, 4): [fill(w, c + f * 54 * i + s_ * 50 * j_, UP, f, (47, 16, 51), GOLD, "it went in a glass coach", 446, 1130) for j_ in (-1, 0, 1)]; [fill(w, c + f * 54 * i + s_ * 50 * j_ + UP * (276 - 9 * i * i - 20 * j_ * j_), W.unit(UP + s_ * 0.3 * j_ + f * 0.08 * i), f, (52, 14, 51), W.BLUE if (i + j_) % 2 else GOLD, "it went in a glass coach", 446, 1130) for j_ in (-1, 0, 1)]
    for i in (-3, 0, 3): [rod(c + f * 54 * i + s_ * 74 * e + UP * 12, c + f * 54 * i + s_ * 74 * e + UP * (240 - 9 * i * i), 13, GOLD, "it went in a glass coach", 44) for e in (-1, 1)]
    for i in (-1, 1): [[fill(w, c + f * 130 * i + s_ * 98 * e - UP * 20 + (f * math.cos(v) + UP * math.sin(v)) * 66, s_, -f * math.sin(v) + UP * math.cos(v), (17, 15, 36), LEG if (n_ % 2) else GOLD, "it went in a glass coach", 446, 1130) for n_, v in enumerate(np.linspace(0, math.tau, 12, endpoint=False))] for e in (-1, 1)]
    [fill(w, c + f * 44 * i + UP * 26, UP, f, (92, 20, 41), SOLDIERS, "it was buried by itself", 446, 1130) for i in (-2, -1, 0, 1, 2)]; tube(w, [c - f * 96 + UP * 74, c - f * 20 + UP * 78, c + f * 66 + UP * 72], [40, 34, 24], LEG, "it was buried by itself", 9, 32, lambda t, k: W.BLUE if t < 0.12 else LEG); tube(w, [c + f * 72 + UP * 62, c + f * 84 + UP * 130], [27, 20], LEG, "it was buried by itself", 8, 30)
    for i in (1, 2): b2 = o * 690 + f * (150 + 190 * i) - UP * 490; b2 = b2 * 1.0; a3 = math.atan2(b2[2], b2[0]); b2 = P(math.cos(a3) * 690, -490, math.sin(a3) * 690); beast(w, b2, UP, P(math.sin(a3), 0, -math.cos(a3)), SOLDIERS if i % 2 else GOLD, 0.95, neck=(58, 92), ears=28, nose=46, part="it went in a glass coach", trim=W.BLUE); tube(w, [b2 + UP * 222 + P(math.sin(a3), 0, -math.cos(a3)) * 118, b2 + UP * 330 + P(math.sin(a3), 0, -math.cos(a3)) * 118], [13, 26], LEG, "it went in a glass coach", 6, 32)
    # they put it up on a pillar with a gold thing on top, and everybody had to take their hat off
    q = P(520, -480, -330); [fill(w, q + (X * math.cos(v) + Z * math.sin(v)) * (110 - 16 * m) + UP * (24 + 46 * m), X * math.cos(v) + Z * math.sin(v), UP, (74 - 10 * m, 18, 43), W.BLUE if m == 1 else GOLD, "they put it up on a pillar", 446, 1130) for m in range(3) for v in np.linspace(0, math.tau, 8, endpoint=False)]; tube(w, [q + UP * 140, q + UP * 420], [48, 41], GOLD, "they put it up on a pillar", 9, 46, lambda t, k: W.BLUE if k % 2 else GOLD); disc(q + UP * 436, UP, 92, GOLD, "they put it up on a pillar", 34, 20)
    z = q + UP * 452; ff = W.unit(P(-1, 0, -0.2)); tube(w, [z + UP * 34, z + UP * 150, z + UP * 270, z + UP * 380, z + UP * 470], [46, 50, 72, 78, 66], LEG, "his leg and it had a boot on", 12, 40, lambda t, k: W.BLUE if t > 0.9 else SOLDIERS if t < 0.58 and k % 4 == 3 else LEG); [ball(z + ff * (56 + 58 * m) + UP * (32 - 3 * m), P(50 - 8 * m, 32 - 4 * m, 46 - 4 * m), LEG, "his leg and it had a boot on", 24, 11) for m in range(3)]
    # there was a war, and it was about some cakes
    q = P(-560, 300, -330)
    for m in range(4): R = 190 - 42 * m; tube(w, [q + UP * 84 * m, q + UP * (84 * m + 70)], [R, R - 6], (LEG, GOLD, LEG, GOLD)[m], "it was about some cakes", max(8, round(R / 9)), 34, lambda t, k, m=m: W.BLUE if t > 0.5 else (LEG, GOLD, LEG, GOLD)[m]); [ball(q + UP * (84 * m + 84) + P(math.cos(v), 0, math.sin(v)) * (R - 16), 15, SOLDIERS, "it was about some cakes", 13, 8) for v in np.linspace(0, math.tau, max(4, round(R / 18)), endpoint=False)]
    disc(q - UP * 12, UP, 230, W.BLUE, "it was about some cakes", 44, 13); C0 = P(-170, 560, -560); ball(C0, 50, SOLDIERS, "there was a cannon ball", 24, 12); [fill(w, C0 + P(-52, 6, 34) * (1.4 + 0.75 * m) + P(0, 26 * (m % 3 - 1), 0), Z, W.unit(P(-52, 6, 34)), (12, 10, 50), W.BLUE, "there was a cannon ball", 446, 1130) for m in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his leg and it had a boot on", "it was buried by itself", "it went in a glass coach", "it was about some cakes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "leg": eye([-50, 0, -1700], [500, 130, -330], 50),
    "coach": eye([-150, -200, -1750], [60, -330, -680], 44),
    "cakes": eye([100, 300, -1600], [-500, 400, -360], 52),
}
PARTS = {"nucleus": "Druse", "membrane": "Signals", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Space", 2), ("Opisthocomus", "Charge", 4), ("Mouse", "Time", 3), ("Helix", "Mass", 4), ("Velociraptor", "Charge", 2))]
HIVES = []
