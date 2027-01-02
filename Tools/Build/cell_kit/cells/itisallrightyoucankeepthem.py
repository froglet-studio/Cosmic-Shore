"""It is some sisters and they are going to be there a while.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisallrightyoucankeepthem"
SEED = 3555
NAME = "They Could Not Stop Crying and It Went Hard"
DESCRIPTION = "Their brother had borrowed the car, and it was the sun. And he was only a lad, and he could not hold the horses. And it went too high and everybody was cold, and it went too low and it set fire to a mountain. So they had to stop him. And he fell out of the sky, and his hair was on fire, and he went in a river. And it was a long way from home. And his sisters came, and they stood on the bank, and they cried. And it was four months, and they did not go in. And one of them said, my feet have gone funny. And she looked, and they were roots. And another one went to help her, and she could not lift her foot up. And another one put her hand in her hair, and it was all leaves. And their mum came, and she tried to pull the bark off, and they said, ow, mum, that is us. And it went up over their mouths. And they were trees. And they still cried. And it came out through the bark, and it was gold, and it ran down, and the sun made it go hard. And it dropped in the river, and it floats. And ladies wear it. And sometimes there is a fly in it."
SUBJECT = "The Heliades, sisters of Phaethon, turned into poplars on the bank of the river Eridanus, whose tears become amber; Ovid, Metamorphoses book two; Clymene tearing at the bark."
ORIGIN = {
    "maker": "their brother, who had borrowed something",
    "today": "it has gone up over their mouths",
    "needs": "somebody to fish it out",
}
LEAF, BARK, AMBER = W.TEAMS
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
    S = [(-720, -200, 0.9), (-430, 340, 1.0), (430, 340, 1.0), (720, -200, 0.9), (0, 610, 0.95)]   # and they were trees
    for n, (x, z, k_) in enumerate(S):
        o = W.unit(P(-x, 0, -z)) if n < 4 else P(0, 0, -1); ff = W.unit(P(-0.25 * x, 0.05, -700)); b = P(x, -660, z)
        tube(w, [b, b + UP * 190, b + UP * 420, b + UP * 640, b + UP * 760], [132 * k_, 86 * k_, 100 * k_, 74 * k_, 52 * k_], BARK, "they stood on the bank", 13, 56, lambda t, k: W.BLUE if (k * 3 + int(t * 13) * 2) % 17 == 0 else LEAF if t < 0.07 else BARK, 12)
        hc = b + UP * 850; ball(hc, 104 * k_, BARK, "it went up over their mouths", 34, 14, lambda q, ff=ff: LEAF if q[1] > 0.5 or q @ ff < -0.1 else BARK); s_ = W.unit(np.cross(UP, ff))
        for e in (-1, 1):
            fill(w, hc + ff * 106 + s_ * 40 * e + UP * 8, ff, s_, (15, 14, 44), W.BLUE, "they could not stop crying", 446, 1130); [ball(hc + ff * (110 + 2 * m) + s_ * (42 * e) + UP * (-34 - 52 * m), 19 + 3 * (m % 2), AMBER, "they could not stop crying", 15, 11) for m in range(3 + (n + (e > 0)) % 3) if np.linalg.norm(hc + ff * 110 + s_ * 42 * e + UP * (-34 - 52 * m)) > 465]
            top = P(x * 0.5 + 170 * e + (0 if n < 4 else 0), 860 + 60 * (n % 2), z * 0.7 - 60); a0 = b + UP * 600 + s_ * 80 * e; mid = b + UP * 800 + s_ * 210 * e; end = b + UP * 1020 + s_ * 230 * e; end = end * min(1, 1040 / np.linalg.norm(end)); tube(w, [a0, mid, end], [34, 27, 16], BARK, "her hair was all leaves", 7, 50, lambda t, k: W.BLUE if k == 0 and int(t * 9) % 3 == 0 else BARK)
            for m in range(26): q = W.fibonacci(26)[m]; p = mid * 0.35 + end * 0.65 + q * P(150, 110, 130); (fill(w, p, W.unit(q + 0.4 * UP), W.tangent_pair(q)[0], (44, 10, 74), W.BLUE if m % 6 == 0 else LEAF, "her hair was all leaves", 446, 1130) if 480 < np.linalg.norm(p) < 1115 else None)
        for r in range(5): a = math.tau * r / 5 + n; tube(w, [b + UP * 40 + P(math.cos(a) * 90, 0, math.sin(a) * 90), b + P(math.cos(a) * 190, -50, math.sin(a) * 170), b + P(math.cos(a) * 280, -110, math.sin(a) * 240)], [36, 26, 13], BARK, "her feet had gone funny", 7, 48, lambda t, k: W.BLUE if k == 1 else BARK) if n < 4 else None
    br = P(-90, 860, -330)                                                    # and he fell out of the sky, and his hair was on fire
    man(w, br, W.unit(P(-0.35, -1, 0)), P(0, -0.3, -1), AMBER, 1.5, ((0.3, 2.4), (0.6, 2.2)), 0.9, part="he fell out of the sky"); [fill(w, br + P(60 + 22 * math.sin(m * 2.1) - 30 * m * 0, -260 + 66 * m, -40 - 10 * m) + P(90, 0, 0), P(0.2, 0, -1), P(0.3 * math.sin(m * 2.1), 1, 0), (50 - 5 * m, 13, 62), W.BLUE if m % 3 == 2 else AMBER, "he fell out of the sky", 446, 1130) for m in range(7) if np.linalg.norm(br + P(150, -260 + 66 * m, -100)) < 1110]
    for r in range(9):                                                        # and he went in a river, and it floats
        for i in range(-10, 11):
            x = i * 92 + 60 * math.sin(r * 0.8); z = -880 + 112 * r; y = -790 + 26 * math.sin(i * 0.9 + r * 1.3); p = P(x, y, z)
            if np.linalg.norm(p) < 1115 and (z < -330 or abs(x) < 400): fill(w, p, P(-0.25 * math.cos(i * 0.9 + r * 1.3), 1, -0.2), X, (106, 14, 86), W.BLUE if (i + r * 2) % 4 == 0 else LEAF if (i * 3 + r) % 5 else AMBER, "he went in a river", 446, 1130)
    for n, (x, z, R) in enumerate(((-420, -640, 74), (330, -690, 88), (90, -800, 58), (560, -520, 60))): c = P(x, -712, z); ball(c, (R * 1.25, R, R), AMBER, "sometimes there is a fly in it", 30, 13, lambda q: W.BLUE if q[1] > 0.8 else AMBER)
    fl = P(330, -596, -700); ball(fl, (36, 20, 20), BARK, "sometimes there is a fly in it", 17, 11); [fill(w, fl + P(-16, 26, 34 * e), P(0, 1, 0.5 * e), P(-0.6, 0, e), (34, 9, 64), W.BLUE, "sometimes there is a fly in it", 446, 1130) for e in (-1, 1)]
    mu = P(-560, -720, -480); man(w, mu, UP, W.unit(P(-0.8, 0, 0.6)), AMBER, 2.5, ((1.6, 1.5), (1.6, 1.0)), 0.5, part="she tried to pull the bark off"); hd(mu + UP * 470, 80, P(-0.5, 0.2, -0.8), AMBER, LEAF, "she tried to pull the bark off", 1.2); [fill(w, mu + P(-120 - 26 * m, 380 - 40 * m, 60 + 10 * m), P(0.6, 0.3, -0.6), UP, (62, 14, 70), W.BLUE if m % 2 else BARK, "she tried to pull the bark off", 446, 1130) for m in range(4)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he fell out of the sky", "she tried to pull the bark off", "sometimes there is a fly in it", "they could not stop crying", "it went up over their mouths", "they stood on the bank", "her hair was all leaves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sisters": eye([0, 160, -2050], [0, 40, 0], 78),
    "mum": eye([-720, -180, -1550], [-220, -140, -40], 70),
    "river": eye([360, -260, -1550], [60, -220, 0], 72),
}
PARTS = {"nucleus": "Grove", "membrane": "Bulrushes", "cytoplasm": ("Drop", "even"), "sky": "Poplars"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Cobra", "Mass", 1), ("Lycosa", "Charge", 4), ("Merops", "Space", 4), ("Gazelle", "Space", 4))]
HIVES = []
