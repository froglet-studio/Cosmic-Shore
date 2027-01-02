"""Nobody has wound it up. Has anybody wound it? No.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "nobodyhaswounditanditgoesonthewarmandthecold"
SEED = 4138
NAME = "They Moved House and It Stopped Because It Was Cross"
DESCRIPTION = "It is a clock, and it is by a lift, in New Zealand, and it has not been wound up since eighteen sixty-four. And there is a box in it with some air, and the air goes fat when it is warm and it goes thin when it is cold, and there is a thing that goes up and down, and that lifts up a weight. And so in the morning it has a little bit more, and in the night it has a little bit more. And it only needs the day to be different from the night. And the man who made it, he was called Mister Beverly, and he said to it, off you go. And he did not come back to wind it. And he could not anyway because he died. And it has stopped a few times. It stopped for a clean. And it stopped when they took it to a new building. And it stopped when it was a week when the weather was all the same, and everybody was worried, and somebody went to look at the sky. And then it was sunny, and it went tick. And the people who are waiting for the lift look at it. And it says the wrong time, but only a bit. And one of the men says good morning to it, and he opens the window, just a crack, so that it has got something to eat."
SUBJECT = "Beverly Clock, University of Otago, atmospheric clock running since 1864, Arthur Beverly"
ORIGIN = {
    "maker": "the inside of it, nobody has touched it",
    "today": "tick, the sun, tock, the moon, tick",
    "needs": "a day that is not the same as the night",
}
CASE, NIGHT, DAY = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the clock, it is taller than a house, the core is the middle of its face, and those are the numbers, and the hands
    PC = "that is the clock and nobody has wound it up"; FY = -800
    k = 36
    for (R, z) in ((560, -30), (650, 0)): [fill(w, P(math.cos(b) * R, math.sin(b) * R + 60, z), W.unit(P(math.cos(b) * 0.2, math.sin(b) * 0.2, -1)), P(-math.sin(b), math.cos(b), 0), (84, 18, math.tau * R / k * 0.9), (DAY if math.cos(b) > 0 else NIGHT) if R == 560 else W.BLUE if n % 6 == 0 else CASE, PC, 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for h_ in range(12): b = math.tau * h_ / 12; e_ = P(math.cos(b), math.sin(b), 0); [fill(w, e_ * (560) + P(0, 60, -66) + P(-math.sin(b), math.cos(b), 0) * (j - 0.5) * 34, -Z, e_, (22, 24, 78), W.BLUE if h_ % 3 else CASE, "and those are the numbers", 446, 1130) for j in range(2 if h_ % 3 == 0 else 1)]
    for (a, L, wd) in ((0.95, 2, 40), (2.5, 4, 30)): e_ = P(math.cos(a), math.sin(a), 0); [fill(w, e_ * (500 + 66 * g) + P(0, 60, -170 - 10 * g), -Z, e_, (wd - 6 * g if g < L - 1 else wd + 26, 20, 62), DAY if a < 2 else NIGHT, "and those are the hands and they are only a bit wrong", 446, 1130) for g in range(L)]
    for i in range(13): x = (i - 6) * 96; y = 800 - 0 + 200 * math.cos(x / 400) ; q = P(x, y, 40); [fill(w, q + Z * zz, W.unit(P(0.5 * math.sin(x / 400), 1, 0)), X, (90, 30, 97), W.BLUE if i % 4 == 2 and zz else CASE, PC, 446, 1130) for zz in (-90, 0, 90) if np.linalg.norm(q + Z * zz) < 1088]
    for e in (-1, 1): [fill(w, P(e * 700, FY + 60 + 100 * m, zz), X, UP, (96, 26, 95), W.BLUE if m % 5 == 4 else CASE, PC, 446, 1130) for m in range(15) for zz in (-30, 70) if 508 < np.linalg.norm(P(e * 700, FY + 60 + 100 * m, zz)) < 1088]
    # that is the box with the air in it, it goes fat, it goes thin, that is the swinging thing, and that is the weight
    PX = "that is the box and the air gets fat in it"
    for m in range(5): R = 150 if m % 2 else 108; [fill(w, P(-330 + math.cos(b) * R, -560 - 44 * m, -330 + math.sin(b) * R), W.unit(P(math.cos(b), 0.5 if m % 2 else -0.5, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (46, 13, math.tau * R / 9 * 0.86), W.BLUE if n == 0 else DAY if m % 2 else NIGHT, PX, 446, 1130) for n in range(9) for b in [math.tau * n / 9]]
    [fill(w, P(40 + 22 * g, -520 - 50 * g, -300), -Z, W.unit(P(0.4, -1, 0)), (20, 16, 48), W.BLUE, "that is the bit that swings", 446, 1130) for g in range(3)]; ball(P(130, -700, -320), P(84, 84, 30), DAY, "that is the bit that swings", 28, 13); [fill(w, P(400, -520 - 60 * g, -330), -Z, UP, (12 if g < 3 else 90, 12 if g < 3 else 90, 56), W.BLUE if g < 3 else CASE, "and that is the weight and it goes up all by itself", 446, 1130) for g in range(4)]
    # that is the man, he has opened the window for it, that is the sun, those are the people who want the lift
    PM = "that is the man and he says good morning to it"; c = P(-60, FY + 14, -760); f = W.unit(P(0.2, 0, 1)); man(w, c, UP, f, DAY, 1.8, ((0.6, 2.4), (0.4, 0.4)), 0.0, part=PM); hd(c + UP * 353, 49, W.unit(P(0.5, 0.4, -0.4)), W.BLUE, NIGHT, PM, False)
    PW = "that is the window and that is its breakfast"; o = P(560, FY + 330, -430)
    for n in range(4): d = (X, UP, X, UP)[n]; s_ = (UP * 130, X * 110, UP * -130, X * -110)[n]; [fill(w, o + s_ + d * (g - 1) * 82, -Z, d, (30, 24, 78), NIGHT if n % 2 else CASE, PW, 446, 1130) for g in range(3)]
    [fill(w, o + P(math.cos(b) * 66, math.sin(b) * 66, 20), -Z, P(math.cos(b), math.sin(b), 0), (30, 12, 44), DAY, PW, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]; fill(w, o + Z * 20, -Z, X, (70, 14, 70), DAY, PW, 446, 1130)
    PL = "and those are the people and they are waiting for the lift"
    for (i, (x, z)) in enumerate(((240, -760), (400, -680), (-430, -660), (-560, -560))): c = P(x, FY + 14, z); f = W.unit(P(-x * 0.4, 0, -500)); man(w, c, UP, f, NIGHT if i % 2 else CASE, 1.55, ((0.4, 0.5), (0.5, 1.6)), 0.0, part=PL); hd(c + UP * 304, 43, W.unit(f + UP * 0.5), W.BLUE, DAY, PL, i % 2 == 0)

    floors.lay(w, "planks", FY - 6, "that is the floor by the lift", DAY, NIGHT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he says good morning to it", "that is the window and that is its breakfast", "that is the box and the air gets fat in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clock": eye([-60, 160, -1950], [0, 70, 0], 92),
    "breakfast": eye([200, -250, -1950], [240, -540, -620], 52),
    "box": eye([-500, -300, -1800], [-100, -610, -330], 44),
}
PARTS = {"nucleus": "Clocks", "membrane": "Planets", "cytoplasm": ("Grain", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Microraptor", "Charge", 4), ("Merops", "Time", 4), ("Archaeopteryx", "Space", 4), ("Drongo", "Mass", 4), ("SugarGlider", "Space", 3))]
HIVES = []
