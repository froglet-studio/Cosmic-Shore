"""She only wanted to see what he looked like.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onedropofhotoil"
SEED = 3299
NAME = "He Said You Can Have Anything You Like but That"
DESCRIPTION = "She had a husband and she had never seen him. He only came when it was dark, and he was ever so nice, and he went before it was light. And there were servants, and you could not see them either, there was just a tray. And he said, you can have anything that you like, but do not try and find out who I am. And she had two sisters. And they said, he is a snake. He is a great big snake and he is fattening you up. And she said, he does not feel like one. But she thought about it. So she got a lamp, and she hid it, and she got a knife, just in case. And when he was asleep she lit it. And he had got wings. They were white and they were all folded up, and the little feathers on the edge were moving when he breathed. And she looked and she looked. And there was a drop of oil on the lip of the lamp, and it was hot. And it fell on his shoulder. And he woke up and he did not say one word. He just went, out of the window. And she got hold of his foot and she went up in the air with him, as far as she could. And then she had to sort a whole barn full of seeds. And some ants came."
SUBJECT = "Cupid and Psyche by Apuleius: Psyche lifting the oil lamp over her sleeping winged husband, one drop of hot oil waking him, the jealous sisters, the invisible palace, the tasks of sorting seeds with ants"
ORIGIN = {
    "maker": "a god, for himself",
    "today": "there is one drop left on the spout",
    "needs": "somebody to say who he is",
}
WING, BED, LIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for g in (-1, 1):                                                         # they were white and they were all folded up
        sh = P(g * 250, 560, 210)
        for r in range(4):
            for i in range(15):
                t = i / 14; a = math.pi / 2 - g * (0.30 + 2.15 * t); R0 = 470 + 70 * r; L = (150, 170, 190, 210)[r] * (0.7 + 0.5 * math.sin(math.pi * t)); o = P(math.cos(a), math.sin(a), 0); d = W.unit(o * 0.55 + P(math.sin(a) * g, -math.cos(a) * g, 0) * 0.8 + P(0, -0.25, 0))
                for m in range(3): p = o * R0 + d * L * (m + 0.5) / 3 + Z * (170 - 46 * r + 14 * math.sin(i)); fill(w, p, -Z + o * 0.3, d, (64 - 9 * m, 15, L / 3 * 0.93), W.BLUE if m == 2 else BED if r == 0 and i % 2 else WING, "and he had got wings", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
        for i in range(12): t = i / 11; a = math.pi / 2 - g * (0.20 + 2.0 * t); fill(w, P(math.cos(a), math.sin(a), 0) * 462 + Z * 150, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (60, 46, 74), W.BLUE if i % 3 == 0 else WING, "and he had got wings", 446, 1130)
    h = P(-330, 470, -330)                                                    # when he was asleep she lit it
    ball(h, (112, 126, 112), W.BLUE, "he was asleep", 34, 15, lambda q: WING if q[1] > 0.30 or q[2] > 0.15 else W.BLUE)
    for i in range(34): v = W.fibonacci(34)[i]; [fill(w, h + v * 122 + W.unit(v + UP * 0.2) * 16, v, W.tangent_pair(v)[0], (36, 20, 36), WING if i % 4 else W.BLUE, "he was asleep", 446, 1130)] if v[1] > 0.35 or v[2] > 0.4 else None
    for g in (-1, 1): [fill(w, h + P(44 * g + 11 * (m - 1), 6 - 7 * (m == 1), -110), -Z, X + UP * 0.5 * (m - 1), (13, 12, 13), BED, "he was asleep", 446, 1130) for m in range(3)]; fill(w, h + P(17 * g, -58, -106), -Z, X + UP * 0.3 * g, (12, 14, 26), LIGHT, "he was asleep", 446, 1130)
    tube(w, [P(-250, 400, -330), P(-520, 200, -370), P(-480, -60, -440)], [50, 44, 36], W.BLUE, "he was asleep", 9, 42, lambda t, k: WING if k % 4 == 0 else W.BLUE)
    for j in range(-9, 10):                                                   # and there was a bed
        for i in range(-3, 9): x = j * 88; p = P(x, -560 - 30 * math.sin(i * 0.9 + j * 0.5) - 14 * i, -430 + 100 * i); fill(w, p, UP + Z * 0.25 * math.cos(i * 0.9 + j * 0.5), X, (94, 17, 82), W.BLUE if (i + j) % 4 == 0 else BED, "there was a bed and there was nobody in it", 446, 1130) if 452 < np.linalg.norm(p) < 1100 else None
        for m in range(4): p = P(j * 88, -610 - 80 * m, -520 - 14 * math.sin(j * 1.3 + m)); fill(w, p, -Z + X * 0.35 * math.cos(j * 1.3), UP, (76, 14, 82), LIGHT if m == 3 else W.BLUE if j % 4 == 0 else BED, "there was a bed and there was nobody in it", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for g in (-1, 1):
        for m in range(23): p = P(g * 800, -760 + 66 * m, 330); [fill(w, p + P(math.cos(b), 0, math.sin(b)) * 40, P(math.cos(b), 0, math.sin(b)), UP, (48, 16, 62), W.BLUE if m % 5 == 0 else LIGHT if g > 0 else BED, "anything that you like", 446, 1130) for b in [math.tau * k / 5 for k in range(5)]] if np.linalg.norm(p) < 1060 else None
    c = P(510, -540, -520); f = W.unit(P(-0.8, 0.0, 0.5)); man(w, c, UP, f, LIGHT, 2.1, ((2.45, 0.5), (0.7, 0.6)), 0.0, hat=None, part="she had never seen him"); hd = c + UP * 430    # so she got a lamp
    for m in range(9): [fill(w, hd + P(50 + 11 * m, 30 - 46 * m, 26 * q + 14 * math.sin(m)), X, UP, (30, 18, 46), LIGHT if (m + q) % 3 else W.BLUE, "she had never seen him", 446, 1130) for q in (-1, 0, 1)]
    lp = P(300, 330, -600)
    for q in W.fibonacci(46): fill(w, lp + q * P(120, 52, 74), q / P(120, 52, 74), W.tangent_pair(q)[0], (38, 16, 38), W.BLUE if q[1] > 0.75 else LIGHT, "so she got a lamp", 446, 1130)
    for m in range(4): fill(w, lp + P(-120 - 34 * m, 14 + 15 * m, 0), UP, X, (46 - 6 * m, 34 - 4 * m, 36), LIGHT, "so she got a lamp", 446, 1130)
    for i in range(12): b = math.tau * i / 12; fill(w, lp + P(140 + 44 * math.cos(b), 14 + 44 * math.sin(b), 0), -Z, P(-math.sin(b), math.cos(b), 0), (16, 20, 25), W.BLUE, "so she got a lamp", 446, 1130)
    fl = lp + P(-250, 84, 0)
    for i in range(30): t = (i + 0.5) / 30; b = i * W.GOLDEN; r = 56 * math.sin(math.pi * min(1, t * 1.05) ** 0.7); fill(w, fl + P(math.cos(b) * r, 190 * t - 10, math.sin(b) * r), P(math.cos(b), 0.2, math.sin(b)), UP, (30, 14, 42), W.BLUE if i % 4 == 0 else WING, "so she got a lamp", 446, 1130)
    for m, y in enumerate((-50, -130, -230)): v = fl + P(16, y, 0); ball(v, (20 + 3 * m, 27 + 4 * m, 20 + 3 * m), WING, "and there was a drop of oil and it was hot", 15, 13)
    for i in range(24): b = math.tau * i / 24; [fill(w, fl + P(math.cos(b), math.sin(b), 0) * (170 + 52 * m) + UP * 60, -Z, P(math.cos(b), math.sin(b), 0), (10, 10, 40), W.BLUE if m % 2 else WING, "when he was asleep she lit it", 446, 1130) for m in range(3) if np.linalg.norm(fl + P(math.cos(b), math.sin(b), 0) * 250) > 500 and (i + m) % 2 == 0]
    for n in range(2): man(w, P(-830 + 110 * n, -500, 190 + 70 * n), UP, W.unit(P(0.7, 0, -0.6)), (BED, LIGHT)[n], 1.15, ((2.2, 0.6), (0.4, 0.5)), 0.0, hat=(LIGHT, BED)[n], part="and she had two sisters")
    for n in range(60): a = n * W.GOLDEN; r = 500 + 440 * math.sqrt((n + 0.5) / 60); p = P(math.cos(a) * r, -900, math.sin(a) * r * 0.8); fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (64, 30, 96), W.BLUE if n % 5 == 0 else LIGHT if n % 2 else WING, "she had to sort a whole barn full of seeds", 446, 1130) if np.linalg.norm(p) < 1095 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was asleep", "and there was a drop of oil and it was hot", "so she got a lamp", "she had never seen him", "and she had two sisters", "when he was asleep she lit it", "and he had got wings", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lamp": eye([-60, 520, -1180], [40, 300, 0], 78),
    "her": eye([980, 240, -760], [260, 60, -100], 82),
    "bed": eye([-880, -260, -640], [0, -240, 0], 90),
}
PARTS = {"nucleus": "Genie", "membrane": "Oars", "cytoplasm": ("Feather", "even"), "sky": "Candlelight"}
FLORA = [
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Charge", 5), ("Duskbat", "Space", 4), ("Chauliodus", "Time", 4), ("Opabinia", "Mass", 4), ("Flittermouse", "Space", 3))]
HIVES = []
