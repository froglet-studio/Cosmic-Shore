"""He has gone all bald and he has never been so happy.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithappensbitbybit"
SEED = 3287
NAME = "It Does Not Hurt if You Are Real"
DESCRIPTION = "He came in a stocking with a bit of holly between his paws, and for two hours he was the best one. And then he was in a cupboard. And the ones with clockwork said that they were models of things. And he did not know what he was a model of. And there was an old horse who had been there the longest and he was nearly all bald. And he said, it is not how you are made. It is a thing that happens to you. Somebody has to love you for ever such a long time. And he said, does it hurt. And the horse said, sometimes. And one night the boy could not find his china dog, so they gave him the rabbit. And after that it was always the rabbit. And his fur wore off and his nose went grey where the boy had kissed it, and his seams came out, and the lady said, that old thing. And the boy said, he is not a thing, he is real. And then the boy got ill, and the doctor said, burn it. And he was in a sack by the bonfire, all night, and he cried, one tear. And a flower came up where it went."
SUBJECT = "The Velveteen Rabbit by Margery Williams: the threadbare stuffed toy rabbit loved real by the boy, the old Skin Horse in the nursery, scarlet fever, the bonfire sack and the nursery magic fairy"
ORIGIN = {
    "maker": "a lady in a toy shop, and then a boy",
    "today": "he is on his second nose",
    "needs": "being kissed on it",
}
RABBIT, HORSE, FIRE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    P0 = P
    patch = lambda v: HORSE if (v - W.unit(P(-0.7, -0.35, -0.6))) @ (v - W.unit(P(-0.7, -0.35, -0.6))) < 0.10 or (v - W.unit(P(0.75, 0.3, -0.5))) @ (v - W.unit(P(0.75, 0.3, -0.5))) < 0.08 else W.BLUE if (v[1] * 9 + v[0] * 3) % 3 < 0.35 else RABBIT
    for v in W.fibonacci(360):                                                # and his seams came out
        q = P(v[0] * 580, v[1] * 540 - 60, v[2] * 560 + 30)
        if q[2] < -120 and abs(q[0]) < 400 - 0.30 * abs(q[1] + 20) or np.linalg.norm(q) < 454: continue
        fill(w, q, P(v[0] / 580, v[1] / 540, v[2] / 560), W.tangent_pair(v)[0], (86, 22, 86), patch(v), "his fur wore off", 446, 1130)
    for i in range(22): t = i / 21; y = 380 - 800 * t; hw = 400 - 0.30 * abs(y + 20); [fill(w, P(g * hw, y, -math.sqrt(max(0, 1 - (hw / 580) ** 2 - ((y + 60) / 540) ** 2)) * 560 + 10), P(g, 0, -1), P(-g, 0.3 * (-1) ** i, -0.2), (15, 18, 66), FIRE, "his seams came out", 446, 1130) for g in (-1, 1)]
    h = P(0, 640, -120)                                                       # his nose went grey where the boy had kissed it
    ball(h, (232, 190, 190), RABBIT, "his nose went grey where the boy had kissed it", 52, 18, lambda q: W.BLUE if q[2] < -0.86 and q[1] < 0.05 else RABBIT)
    ball(h + P(0, -28, -196), (38, 28, 26), FIRE, "his nose went grey where the boy had kissed it", 22, 16)
    for g in (-1, 1):
        disc(h + P(100 * g, 44, -178), P(0.35 * g, 0.1, -1), 38, HORSE, "he had never been so happy", 19, 16); [fill(w, h + P(100 * g + 11 * a, 44 + 11 * b, -200), -Z, UP, (8, 10, 8), W.BLUE, "he had never been so happy", 446, 1130) for a in (-1, 1) for b in (-1, 1)]
        [fill(w, h + P(g * (20 + 24 * m), -72 - 4 * m + 5 * m * m, -190 + 8 * m), -Z, P(1, 0.25 * m * g, 0), (24, 14, 13), HORSE, "he had never been so happy", 446, 1130) for m in range(3)]
        [fill(w, h + P(g * (70 + 56 * m), -34 + 22 * (k - 1) * (1 + 0.4 * m), -190 + 26 * m), -Z, P(1, 0.25 * (k - 1) * g, 0), (9, 10, 52), W.BLUE, "he had never been so happy", 446, 1130) for m in range(3) for k in range(3)]
        for m in range(8):                                                    # one ear up and one ear down
            t = m / 7; e = (h + P(-104 - 26 * t, 170 + 270 * t, 10) if g < 0 else h + P(130 + 210 * math.sin(t * 2.2), 160 + 150 * math.sin(t * 2.9) - 90 * t * t, -10 - 40 * t)); d = P(-0.1, 1, 0) if g < 0 else W.unit(P(math.cos(t * 2.2) * 0.9, math.cos(t * 2.9) * 0.9 - 0.4 * t, -0.1)); s = np.cross(d, Z); [fill(w, e + s * 44 * k * (1.25 - 0.5 * abs(t - 0.5)), -Z, d, (42, 26, 50 if g < 0 else 44), FIRE if k == 0 and m < 7 else W.BLUE if m == 7 else RABBIT, "and an old horse who had been there the longest", 446, 1130) for k in (-1, 0, 1) if np.linalg.norm(e) < 1095]
        ar = [P(g * 440, 330, -80), P(g * 640, 130, -260), P(g * 600, -120, -430)]; tube(w, ar, [84, 78, 70], RABBIT, "his fur wore off", 11, 48, lambda t, k: W.BLUE if k % 5 == 4 else HORSE if t > 0.85 else RABBIT)
        ft = P(g * 330, -640, -520); ball(ft, (130, 160, 150), RABBIT, "his fur wore off", 48, 11, lambda q: HORSE if q[2] < -0.72 and q[0] ** 2 + q[1] ** 2 < 0.30 else W.BLUE if q[2] < -0.5 and (q[0] * 9) % 3 < 0.6 else RABBIT)
    beast(w, P(-760, -720, -140), UP, W.unit(P(0.75, 0, -0.65)), HORSE, 1.45, trim=W.BLUE, part="somebody has to love you for ever such a long time"); [fill(w, P(-760, -752, -140) + P(math.cos(a), 0, math.sin(a)) * 170, UP, P(-math.sin(a), 0, math.cos(a)), (28, 34, 52), FIRE if k % 3 else W.BLUE, "somebody has to love you for ever such a long time", 446, 1130) for k, a in enumerate([math.tau * i / 20 for i in range(20)])]
    b = P(720, -760, 120)                                                     # he was in a sack by the bonfire
    for i in range(15): a = math.tau * i / 15; v = P(math.cos(a), 0, math.sin(a)); [fill(w, b + v * (120 - 26 * m) + UP * 44 * m, v, UP - v * 0.6, (26, 26, 52), HORSE if i % 2 else W.BLUE, "burn it", 446, 1130) for m in range(3)]
    for i in range(46): t = (i * 0.7549) % 1; a = i * W.GOLDEN; r = 96 * (1 - t) ** 0.6; p = b + P(math.cos(a) * r, 130 + 420 * t, math.sin(a) * r); fill(w, p, P(math.cos(a), 0.2, math.sin(a)), UP + P(math.sin(i), 0, math.cos(i)) * 0.4, (44 * (1.15 - t), 18, 66), FIRE if i % 5 else W.BLUE, "burn it", 446, 1130)
    man(w, P(560, -760, -420), UP, W.unit(P(-0.6, 0, -0.7)), HORSE, 1.25, ((0.8, 0.5), (2.2, 0.4)), 0.0, hat=None, part="he said he is not a thing he is real")
    for i in range(130): a = i * W.GOLDEN; r = 930 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -800, math.sin(a) * r); q = (int((p[0] + 2000) // 130) + int((p[2] + 2000) // 130)) % 2; fill(w, p, UP, X, (80, 20, 80), HORSE if q else W.BLUE if i % 5 == 0 else FIRE, "in the nursery", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his nose went grey where the boy had kissed it", "he had never been so happy", "his seams came out", "and an old horse who had been there the longest", "he said he is not a thing he is real", "somebody has to love you for ever such a long time", "burn it", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-300, 720, -1130], [0, 520, 0], 84),
    "horse": eye([-1000, -380, -640], [-420, -420, 0], 86),
    "fire": eye([960, -240, -660], [360, -420, 0], 88),
}
PARTS = {"nucleus": "Hearts", "membrane": "Toyshop", "cytoplasm": ("Button", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Space", 4), ("Zanclus", "Mass", 4), ("Solaster", "Charge", 4), ("Amphiprion", "Time", 4), ("Orthocone", "Time", 4))]
HIVES = []
