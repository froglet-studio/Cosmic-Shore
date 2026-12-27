"""It is a crown and he has sat on it a bit.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasniceuntilhehititwithahammer"
SEED = 3292
NAME = "It Would Not Go Under His Coat"
DESCRIPTION = "He was not a colonel and he was not a vicar, but he said that he was both. And he brought his wife to see the jewels, and she was not his wife, and she had a funny turn. And the old man who looked after them was ever so nice about it, and he gave her a lie down. And they brought him some gloves to say thank you. And they said, you have got a daughter and we have got a nephew. And so they all came round to meet her, at seven in the morning. And they put a cloak over the old man's head, and they hit him with a mallet. And the crown was too big. So he hit that with the mallet as well, until it was flat, and it went up his coat. And one of them put the round one down his trousers. And one of them was sawing the long one in half. And then the old man's son came home from the army. He had been away for ten years and it was just that minute. And they ran, and there were pearls all over the grass. And they got him at the gate. And he said, I will only talk to the king. And the king came. And the king gave him some land in Ireland and five hundred pounds a year. And nobody knows why."
SUBJECT = "Colonel Thomas Blood stealing the Crown Jewels from the Tower of London in 1671: disguised as a parson, flattening St Edward's Crown with a mallet, the orb down the breeches, the sceptre filed in two, keeper Talbot Edwards"
ORIGIN = {
    "maker": "a jeweller, for a king who had lost the last one",
    "today": "somebody has sat on it",
    "needs": "a bigger coat",
}
GOLD, VELVET, GEM = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    k = 0.17; tl = lambda v: P(v[0] * math.cos(k) - v[1] * math.sin(k), v[0] * math.sin(k) + v[1] * math.cos(k), v[2])      # it is a crown and he has sat on it a bit
    dent = lambda a: 1 + 0.10 * math.sin(2 * a + 0.6) + 0.05 * math.sin(5 * a)
    for h in range(4):
        for i in range(46):
            a = math.tau * i / 46; v = P(math.cos(a), 0, math.sin(a)); R = 560 * dent(a) + (14 if h in (0, 3) else 0); fill(w, tl(v * R + UP * (-520 + 62 * h + 20 * math.sin(3 * a))), tl(v), tl(UP), (R * math.tau / 46 * 0.93, 30, 58), W.BLUE if h in (0, 3) and i % 2 else GEM if h in (1, 2) and i % 6 in (2, 3) else GOLD, "it is a crown", 446, 1130)
    for i in range(48): a = math.tau * i / 48; v = P(math.cos(a), 0, math.sin(a)); [fill(w, tl(v * (590 * dent(a) + 20 * m) + UP * (-600 - 46 * m)), tl(v), tl(UP), (70, 54, 42), VELVET if i % 4 == 0 and m else W.BLUE, "with fur round the bottom of it", 446, 1130) for m in range(2)]
    for j in range(8):                                                        # it would not go under his coat
        a = math.tau * (j + 0.5) / 8; v = P(math.cos(a), 0, math.sin(a)); s = P(-v[2], 0, v[0]); b = tl(v * 575 * dent(a) + UP * -270)
        for m in range(4): fill(w, b + tl(UP) * 48 * m + v * 10 * m, tl(v), tl(UP), (66 if m != 2 else 150, 28, 46), GEM if m == 2 and j % 2 else W.BLUE if m == 3 else GOLD, "and there were pearls all over the grass", 446, 1130)
        if j % 2 == 0:
            sq = (0.72, 1.0, 0.86, 0.58)[j // 2]
            for m in range(19):
                t = m / 18; e = t * math.pi / 2; q = v * (590 * math.cos(e) ** 0.7) + UP * (-120 + (740 * sq) * math.sin(e) - 90 * (1 - sq) * math.sin(e * 2)); q = tl(q)
                if np.linalg.norm(q) < 452: q = q * 452 / np.linalg.norm(q)
                fill(w, q, W.unit(q), tl(W.unit(-v * math.sin(e) + UP * math.cos(e) + s * 0.001)), (74, 30, 50), W.BLUE if m % 5 == 4 else GOLD, "he hit it with a hammer", 446, 1130); [fill(w, q + s * 50 * g, W.unit(q), tl(W.unit(-v * math.sin(e) + UP * math.cos(e))), (20, 22, 30), GEM if m % 2 else W.BLUE, "he hit it with a hammer", 446, 1130) for g in (-1, 1) if m < 15]
    for q in W.fibonacci(420):                                                # and there was a red hat inside it
        p = P(q[0] * 545, q[1] * 520 - 150, q[2] * 545)
        if q[1] > -0.1 and q[2] > 0.12 and np.linalg.norm(p) > 455: fill(w, tl(p), tl(q), tl(W.tangent_pair(q)[0]), (76, 16, 76), W.BLUE if abs(q[1] - 0.45) < 0.05 else VELVET, "it would not go under his coat", 446, 1130)
    tp = tl(P(0, 590, 0)); ball(tp + UP * 60, (84, 78, 84), GOLD, "and one of them put the round one down his trousers", 34, 16, lambda q: GEM if abs(q[1]) < 0.18 else GOLD); [fill(w, tp + P(x * 34, 160 + y * 34, 0), -Z, UP, (31, 26, 31), W.BLUE if x == y == 0 else GEM, "and one of them put the round one down his trousers", 446, 1130) for x, y in ((0, -0.4), (0, 0.6), (-1, 0.6), (1, 0.6), (0, 1.6))]
    m0 = P(590, 800, -260); d = W.unit(P(-0.62, -0.72, 0.1)); q1, q2 = W.tangent_pair(d)                 # he hit that with the mallet as well
    for m in range(5): [fill(w, m0 + d * (m - 2) * 56 + (q1 * math.cos(b) + q2 * math.sin(b)) * 112, q1 * math.cos(b) + q2 * math.sin(b), d, (74, 26, 52), W.BLUE if m in (0, 4) else VELVET, "he hit that with the mallet as well", 446, 1130) for b in [math.tau * n / 9 for n in range(9)]]
    disc(m0 + d * 144, d, 96, VELVET, "he hit that with the mallet as well", 44, 16); hn = W.unit(P(0.75, -0.62, -0.1)); [fill(w, m0 + hn * (150 + 50 * m), -Z, hn, (38, 38, 46), W.BLUE if m % 4 == 3 else GEM, "he hit that with the mallet as well", 446, 1130) for m in range(8) if np.linalg.norm(m0 + hn * (150 + 50 * m)) < 1100]
    c = P(610, -780, -330); man(w, c, UP, W.unit(P(-0.4, 0, -0.9)), VELVET, 1.75, ((2.5, 0.5), (1.4, 0.4)), 0.3, hat=VELVET, part="he said that he was a vicar"); [fill(w, c + UP * 320 + P(g * 16, 0, -62), -Z, UP + X * g * 0.3, (24, 14, 58), W.BLUE, "he said that he was a vicar", 446, 1130) for g in (-1, 1)]
    c = P(-600, -800, -330); man(w, c, UP, W.unit(P(0.5, 0, -0.8)), GEM, 1.35, ((0.9, 1.0), (0.9, 1.0)), 0.0, hat=W.BLUE, part="the old man who looked after them"); [fill(w, c + UP * (90 + 40 * m) + P(math.cos(b), 0, math.sin(b)) * 74, P(math.cos(b), 0.3, math.sin(b)), P(-math.sin(b), 0, math.cos(b)), (14, 14, 46), GOLD, "the old man who looked after them", 446, 1130) for m in range(3) for b in [math.tau * n / 10 for n in range(10)]]
    r0 = P(-870, -250, -330); r1 = P(-560, 560, -460)                         # and one of them was sawing the long one in half
    for m in range(17): t = m / 16; q = r0 + (r1 - r0) * t + X * (40 if t > 0.5 else -10); dd = W.unit(r1 - r0); fill(w, q, -Z, dd, (34 if m % 4 else 60, 34 if m % 4 else 50, 46), GEM if m % 4 == 0 else W.BLUE if m % 4 == 2 else GOLD, "sawing the long one in half", 446, 1130) if m != 8 else None
    ball(r1 + dd * 66 + X * 40, 48, GEM, "sawing the long one in half", 26, 14); [fill(w, (r0 + r1) / 2 + P(-120 + 46 * i, 0, -6), -Z, X + UP * 0.1, (52 if i % 2 else 40, 12, 43), VELVET, "sawing the long one in half", 446, 1130) for i in range(7)]
    for i in range(120): a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 120); p = P(math.cos(a) * r, -840 + 10 * math.sin(i), math.sin(a) * r); [fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (92, 22, 84), W.BLUE if i % 7 == 0 else VELVET if r < 620 else GEM, "all over the grass", 446, 1130)] if np.linalg.norm(p) < 1095 else None
    for i in range(16): a = i * 2.1; r = 640 + 22 * i; p = P(math.cos(a) * r, -790, math.sin(a) * r); ball(p, 20, W.BLUE, "all over the grass", 14, 12) if np.linalg.norm(p) < 1080 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he hit it with a hammer", "he hit that with the mallet as well", "sawing the long one in half", "and one of them put the round one down his trousers", "he said that he was a vicar", "the old man who looked after them", "it is a crown", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mallet": eye([700, 520, -1060], [160, 260, 0], 86),
    "keeper": eye([-860, -460, -860], [-120, -300, 0], 86),
    "above": eye([-420, 980, 480], [0, 120, 0], 92),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Castlecut", "cytoplasm": ("Crown", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 4), ("Hare", "Time", 4), ("Lantern", "Charge", 3))]
HIVES = []
