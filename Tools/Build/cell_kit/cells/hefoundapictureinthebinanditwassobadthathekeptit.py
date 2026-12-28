"""Is she meant to be sitting down? Is that a chair? Ooh.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hefoundapictureinthebinanditwassobadthathekeptit"
SEED = 4174
NAME = "It Had to Be Good at It or They Would Not Have It"
DESCRIPTION = "It is a museum, and it is by the toilets, and that is on purpose, and all the pictures in it are awful. And there was a man and he bought old things, and he was looking at the rubbish that was out for the dustmen, and he saw a picture of an old lady, and she was in a field, and the wind was going in all different ways, and she had one hand on her chair, only there was not a chair, and the sky was yellow like mustard. And he only wanted the frame. And his friend said, you can not throw that away, that is so bad that it is good. And they put it on the wall, and people came. And then they had another one, and it was a dog on a tightrope with some bones. And there was one of some feet. And there was one and it was a lady with a blue face, and it was called Blue. And they said no to nearly all of them, because they were not bad enough, they were only a bit bad, and that is not the same. And you had to have really tried. And somebody stole one. And they said, we will give you six dollars and a half. And nobody brought it back. And there was a lady and she came in and she cried. And she said, that is my granny. And it was. And they said, she is our favourite."
SUBJECT = "Museum of Bad Art, Lucy in the Field with Flowers, rescued from trash, theatre basement gallery Dedham"
ORIGIN = {
    "maker": "the light over the picture, it does not help",
    "today": "hmm, ooh, is that a chair, hmm, sniff, granny",
    "needs": "a frame that is even worse",
}
FRAME, PAINT, FIELD_ = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # that is the picture, it is as big as a cinema, that is the frame, that is the lady, the core is her face, and that is the sky
    FY = -800; PF = "that is the frame and he only wanted the frame"; PS = "that is the sky and it is like mustard"; PG = "that is the field and the wind is going in all different ways"
    for i in range(-10, 11):
        for j in range(-8, 10):
            x, y = i * 86, j * 86 + 20
            if math.hypot(x, y) < 505 or np.linalg.norm(P(x, y, 130)) > 1085: continue
            edge = abs(i) >= 9 or j in (-8, 9)
            if edge: fill(w, P(x, y, 90 - 30 * ((i + j) % 2)), W.unit(P(0.2 * math.sin(i), 0.2 * math.cos(j), -1)), UP, (81, 54, 81), W.BLUE if (i + j) % 4 == 0 else FRAME, PF, 446, 1130)
            elif y > -60: fill(w, P(x, y, 130), W.unit(P(0.15 * math.sin(2 * i + j), 0.15, -1)), W.unit(P(1, 0.5 * math.sin(0.9 * i + j), 0)), (60, 14, 84), W.BLUE if (2 * i + 3 * j) % 9 == 0 else PAINT, PS, 446, 1130)
            else: fill(w, P(x, y, 130), -Z, W.unit(P(0.9 * math.sin(2.7 * i + 1.3 * j), 1, 0)), (44, 14, 92), W.BLUE if (i + 2 * j) % 8 == 0 else FIELD_, PG, 446, 1130)
    PL = "that is the lady and nobody knows what she is sitting on"
    for e in (-1, 1): tube(w, [P(e * 330, -390, -110), P(e * 420, -200, -150), P(e * 470, 0, -160), P(e * (540 if e > 0 else 500), 180 * (1 if e > 0 else -1), -170)], [70, 62, 56, 44], PAINT, PL, 8, 78, lambda t, k: W.BLUE if t > 0.86 else PAINT, th=13)
    [fill(w, P(math.cos(a) * R, math.sin(a) * R, -40 + 30 * math.sin(3 * a)), W.unit(P(math.cos(a), math.sin(a), -0.5)), W.unit(P(-math.sin(a), math.cos(a), 0)), (60, 18, 74), W.BLUE if n % 5 == 0 else FRAME, "and that is her hair, it is mostly a helmet", 446, 1130) for R in (530,) for n in range(27) for a in [math.radians(-20 + 220 * n / 26)]]
    [fill(w, P(x, -520 - 62 * r, -60 - 34 * r), W.unit(P(0, 0.3, -1)), UP, (76, 16, 60), W.BLUE if (x // 80 + r) % 4 == 0 else FIELD_ if r % 2 else PAINT, PL, 446, 1130) for r in range(4) for x in range(-280 - 20 * r, 300 + 20 * r, 80)]
    [fill(w, P(150 + 70 * math.cos(b), -600 + 70 * math.sin(b), -190), -Z, P(math.cos(b), math.sin(b), 0), (34, 18, 56), FRAME if n % 2 else W.BLUE, "and those are the flowers she is holding", 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    # those are the people, they have got their heads on one side, that is her granddaughter, and those are some more of them
    PP = "those are the people and they have got their heads on one side"
    for (i, (x, z)) in enumerate(((-560, -480), (-400, -600), (-210, -700), (210, -720), (400, -620), (560, -500), (-680, -300), (690, -300))): c = P(x, FY + 14, z); f = W.unit(P(-x * 0.2, 0, 1)); C = (FIELD_, FRAME, PAINT)[i % 3]; k = 1.5 + 0.15 * (i % 2); man(w, c, UP, f, C, k, ((0.3, 1.9), (0.2, 0.3)), 0.0, part=PP); h = c + UP * k * 210 + X * (24 if i % 2 else -24); hd(h, 28 * k, W.unit(f + UP * 0.4), W.BLUE, C, PP, i % 3 == 0)
    c = P(0, FY + 14, -800); f = P(0, 0, 1); man(w, c, UP, f, PAINT, 1.7, ((0.9, 2.6), (0.9, 2.5)), 0.0, part="that is her and she says that is my granny"); hd(c + UP * 333, 48, W.unit(f + UP * 0.4), W.BLUE, FRAME, "that is her and she says that is my granny", True)
    for (i, (x, z)) in enumerate(((-800, 60), (800, 60), (-700, 400), (700, 400), (-380, 700), (380, 700))):
        b0 = W.unit(P(-x, 0, -z)); s_ = np.cross(UP, b0); c = P(x, FY + 260, z); [fill(w, c + s_ * dx * 76 + UP * dy * 76, b0, UP, (71, 30 if abs(dx) + abs(dy) and (abs(dx) == 1) != (abs(dy) == 1) or abs(dx * dy) else 13, 71), W.BLUE if dx == 0 and dy == 0 else FRAME, "and those are some more and they are all awful", 446, 1130) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]; [fill(w, c - UP * (150 + 70 * g), b0, UP, (22, 22, 64), W.BLUE, "and those are some more and they are all awful", 446, 1130) for g in range(5)]

    floors.lay(w, "planks", FY - 6, "that is the floor and it is by the toilets", FIELD_, PAINT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the flowers she is holding", "that is her and she says that is my granny", "and that is her hair, it is mostly a helmet", "that is the lady and nobody knows what she is sitting on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "picture": eye([-60, 160, -1950], [0, 20, 0], 92),
    "people": eye([-60, -200, -1950], [0, -620, -700], 54),
    "frame": eye([1300, 500, -1300], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Festmasks", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Snakefly", "Mass", 4), ("Vinegaroon", "Space", 4), ("Microraptor", "Charge", 4), ("Quetzalcoatlus", "Time", 2), ("Upupa", "Time", 4))]
HIVES = []
