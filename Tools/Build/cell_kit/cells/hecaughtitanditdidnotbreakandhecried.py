"""Soft hands. Soft hands! Oh. Has anybody got a towel?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hecaughtitanditdidnotbreakandhecried"
SEED = 4121
NAME = "It Went Sixty Yards and Then It Went Down Her Neck"
DESCRIPTION = "It is an egg and it is in the sky, and it is not cooked. And there is a man who has thrown it, and there is a lady, and she has to catch it. And if it breaks then you are out, and you are also covered in egg. And it is in a field in a village, and people come from Japan. And you have to do it like you are catching a baby, and you go back when it comes, and your arms go down. And they have been doing it since hundreds of years ago. And there was a monk, and there was a flood, and the people could not get to the church, and he threw them an egg each over the river, so that they had got something. And there is another one where you have a machine to throw it, and somebody has to stand there. And there is one with six eggs, and five are cooked and one is not, and you have to break them on your head, one each, and you do not know. And a policeman did it. And everybody was very quiet. And he smiled, and then it ran down his nose. And there is a chicken who lives in the next field. And she does not come."
SUBJECT = "World Egg Throwing Championships, Swaton Lincolnshire, egg toss, Russian egg roulette"
ORIGIN = {
    "maker": "the yolk, it is the core, it did not break",
    "today": "wheee, soft hands, soft hands, phew",
    "needs": "a towel, and one that is boiled",
}
SHELL, CATCH, FIELD = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the egg, it has broken, and the core is the yolk, and it has not broken, and that is the top of it, going away
    PE = "that is the egg and this is one that broke"; FY = -800
    for r in range(8):
        t = math.radians(16 + 13.5 * r); R = 620 * math.sin(t); y = -640 * math.cos(t) + 20; k = max(6, round(math.tau * R / 108))
        for n in range(k):
            b = math.tau * n / k; e_ = P(math.cos(b), 0, math.sin(b)); q = e_ * R + UP * y; jag = 5.6 + 1.5 * math.sin(5 * b + 1) - (2.2 if e_[2] < -0.5 else 0)
            if r > jag or not 508 < np.linalg.norm(q) < 1090: continue
            fill(w, q, W.unit(e_ * math.sin(t) - UP * math.cos(t)), W.unit(e_ * math.cos(t) + UP * math.sin(t)), (math.tau * R / k * 0.9, 13, 132), W.BLUE if r + 1 > jag else CATCH if (n * 7 + r * 3) % 11 == 0 else SHELL, PE, 446, 1130)
    ax = W.unit(P(0.35, 1, -0.1)); s1 = W.unit(np.cross(ax, Z)); s2 = np.cross(ax, s1); o = P(90, 420, 40)
    for r in range(6):
        t = math.radians(10 + 13 * r); R = 520 * math.sin(t); k = max(5, round(math.tau * R / 104))
        for n in range(k):
            b = math.tau * n / k; e_ = s1 * math.cos(b) + s2 * math.sin(b); q = o + e_ * R + ax * 600 * math.cos(t)
            if r > 4.4 + 1.2 * math.sin(5 * b) or not 508 < np.linalg.norm(q) < 1090: continue
            fill(w, q, W.unit(e_ * math.sin(t) + ax * math.cos(t)), W.unit(e_ * math.cos(t) - ax * math.sin(t)), (math.tau * R / k * 0.9, 13, 112), W.BLUE if r == 5 else CATCH if (n * 5 + r) % 11 == 0 else SHELL, "and that is the top of it and it is going away", 446, 1130)
    # that is her, she is going to catch it like a baby, that is the one that did not break, and that is him, he threw it
    PL = "that is her and she has to catch it like a baby"; c = P(330, FY + 14, -700); f = W.unit(P(-0.9, 0, -0.35)); up = W.unit(UP - f * 0.16); man(w, c, up, f, CATCH, 1.9, ((0.9, 1.7), (0.9, 1.9)), 0.6, part=PL); hd(c + up * 372, 52, W.unit(f + UP * 0.7), W.BLUE, FIELD, PL, True)
    PG = "and that is the one that did not break"; ball(P(70, FY + 330, -760), P(46, 58, 46), W.BLUE, PG, 20, 13); [fill(w, P(70 - 60 * g - 40, FY + 350 + 44 * g - 5 * g * g, -755 + 6 * g), -Z, W.unit(P(-1, 0.6 - 0.12 * g, 0)), (12, 12, 40), SHELL, PG, 446, 1130) for g in range(5)]
    PM = "that is him and he has thrown it ever so well"; c = P(-460, FY + 14, -640); f = W.unit(P(0.9, 0, -0.35)); up = W.unit(UP + f * 0.14); man(w, c, up, f, FIELD, 1.9, ((1.0, 2.3), (0.5, 0.3)), 0.6, part=PM); hd(c + up * 372, 52, W.unit(f + UP * 0.3), W.BLUE, CATCH, PM, False)
    PP = "that is the policeman and it is running down his nose"; c = P(-60, FY + 14, -640); c = P(620, FY + 14, -420); f = W.unit(P(-0.6, 0, -0.7)); man(w, c, UP, f, FIELD, 1.7, ((0.6, 2.8), (0.3, 0.4)), 0.0, part=PP); hd(c + UP * 333, 47, f, W.BLUE, FIELD, PP, False); [fill(w, c + UP * (384 + 0 * g) + P(math.cos(b) * 34, 8 * (g % 2), math.sin(b) * 34), UP, P(math.cos(b), 0, math.sin(b)), (44, 16, 60), SHELL if g % 2 else W.BLUE, PP, 446, 1130) for g in range(6) for b in [math.tau * g / 6]]
    PH = "and that is the chicken and she does not come"; c = P(-680, FY + 80, 260); ball(c, P(92, 70, 64), SHELL, PH, 24, 13); ball(c + P(-78, 96, -20), P(38, 38, 34), SHELL, PH, 15, 12); fill(w, c + P(-126, 90, -24), Z, X, (22, 20, 36), CATCH, PH, 446, 1130); [fill(w, c + P(-90 + 30 * g, 146, -20), Z, UP, (24, 14, 34), CATCH, PH, 446, 1130) for g in range(2)]

    for i in range(13):
        a = math.radians(20 + (160 - (20)) * i / max(1, 13 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (CATCH, SHELL, FIELD)[i % len((CATCH, SHELL, FIELD))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.6, 2.5), (0.4, 0.5)), 0.15, part="and those are all the people and some have come from Japan"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (CATCH, SHELL, FIELD)[(i + 1) % len((CATCH, SHELL, FIELD))], "and those are all the people and some have come from Japan", i % 3 == 0)

    floors.lay(w, "floes", FY - 6, "that is the field and it is a bit slippery now", FIELD, CATCH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she has to catch it like a baby", "and that is the one that did not break", "that is him and he has thrown it ever so well")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 90, 0], 92),
    "catch": eye([60, -300, -1950], [40, -560, -700], 48),
    "top": eye([700, 1000, -1500], [120, 560, 0], 52),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Bunting", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Mass", 4), ("Platypus", "Charge", 3), ("Koala", "Space", 2), ("Meleagris", "Time", 4), ("Goose", "Time", 4))]
HIVES = []
