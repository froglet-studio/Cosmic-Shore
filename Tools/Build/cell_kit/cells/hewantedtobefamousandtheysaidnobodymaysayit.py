"""What did you say his name was? Nobody. That is right.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hewantedtobefamousandtheysaidnobodymaysayit"
SEED = 4060
NAME = "They Said We Will Not Tell You Who and Then Somebody Did"
DESCRIPTION = "It is a temple and it is the most beautiful one in the world, and it has got a hundred and twenty-seven pillars, and they are as tall as trees, and it is on fire. And there is a man in front and he has got a torch, and he is waving. And he did it on purpose. And they asked him why, and he said, so that you will all know my name for ever. And he was not anybody, he had not done anything else. And so they were clever and they made a law. And it said, nobody must ever say his name, and nobody must write it down. And they said it in all the towns. And there was a man who wrote things down, and he wrote, there was a man and we must not say his name, and it was this. And so everybody knows it. And the lady it belonged to was out that night, she was helping a baby get born, and he was Alexander the Great. And they built it all again and it was bigger. And I know his name, and I am not going to say."
SUBJECT = "Herostratus burns the Temple of Artemis at Ephesus, damnatio memoriae"
ORIGIN = {
    "maker": "the lady it belongs to, she is out, she is helping",
    "today": "what is his name? no. what is it? NO.",
    "needs": "somebody to ask him nicely, a week ago",
}
MARBLE, FLAME, TOWN = W.TEAMS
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
    # that is the temple, it has got pillars all round and a big pointy roof, and it is on fire, and the core is inside
    PT_ = "it has got a hundred and twenty-seven pillars and they are as tall as trees"; FY = -800
    cols = [(x, z) for z in (-600, 600) for x in (-630, -378, 378, 630)] + [(x, z) for x in (-690, 690) for z in (-300, 0, 300)] + [(-126, 640), (126, 640)]
    for (cx, cz) in cols:
        for m in range(12):
            y = -640 + 86 * m; R = 52 - 1.2 * m; [fill(w, q, P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R / 5 * 0.86, 12, 80), W.BLUE if m in (0, 11) or (n + m) % 7 == 0 else MARBLE, PT_, 446, 1130) for n in range(5) for b in [math.tau * n / 5] for q in [P(cx + R * math.cos(b), y, cz + R * math.sin(b))] if 505 < np.linalg.norm(q) < 1090]
    for s in range(3): hx = 760 + 60 * s; hz = 720 + 50 * s; [fill(w, q, UP, X, (68, 36, 78), W.BLUE if (i + s) % 6 == 0 else MARBLE, "those are the steps and he ran down them", 446, 1130) for i in range(21) for e in (-1,) for q in [P((i - 10) * 82, -712 - 34 * s, e * (hz - 90))] if abs(q[0]) < hx and np.linalg.norm(q) < 1090]
    for m in range(5):
        for i in range(17): x = (i - 8) * 84; y = 400 + 80 * m; q = P(x, y, -640); fill(w, q, -Z, X, (74, 22, 79), W.BLUE if m == 0 and i % 2 else MARBLE if m == 0 or abs(x) > 660 - 165 * m - 90 else TOWN, "that is the roof and there is a lady in the middle of it", 446, 1130) if abs(x) < 720 - 165 * m + 40 and np.linalg.norm(q) < 1090 else None
    # that is the fire, it is coming out of the top and out of the sides, it is all wood in the middle
    PF = "it is all wood on the inside and he knew that"
    for i in range(130):
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; R = 610 - 330 * t; q = P(math.cos(a) * R, 420 + 580 * t + 40 * math.sin(3 * a), math.sin(a) * R * 0.8 + 60); d = W.unit(P(math.cos(a), 0.3, math.sin(a))); tt = W.unit(P(0.35 * math.sin(2 * i), 1, 0.35 * math.cos(3 * i))); tt = W.unit(tt - d * float(np.dot(tt, d)))
        if 560 < np.linalg.norm(q) < 1080: fill(w, q, d, tt, (68 - 30 * t, 13, 150 - 50 * t), W.BLUE if i % 6 == 0 else FLAME, PF, 446, 1130)
    for (x, z) in ((-504, -600), (504, -600), (-690, -150), (690, -150), (-690, 150), (690, 150)): [fill(w, P(x + 26 * math.sin(2.1 * m + z), -600 + 92 * m, z), W.unit(P(0.3 * np.sign(x), 0, -1) if abs(z) > 500 else P(np.sign(x), 0, -0.3)), W.unit(P(0.3 * math.cos(2.1 * m), 1, 0)), (66 - 7 * m, 13, 88), W.BLUE if m == 4 else FLAME, PF, 446, 1130) for m in range(6)]
    # that is him, he has got a torch and he is waving, he is ever so pleased
    PM = "that is him and he is waving and we are not saying who"; c = P(-150, FY + 60, -800); f = W.unit(P(0.1, 0, -1)); man(w, c, UP, f, FLAME, 1.9, ((0.5, 2.1), (0.4, 1.9)), 0.1, part=PM); hd(c + UP * 372, 50, f, W.BLUE, TOWN, PM, False) if np.linalg.norm(c) < 1160 else None; o = c + UP * 480 + P(150, 0, 0); [fill(w, o + UP * 44 * g, -Z, UP, (18 if g < 3 else 62 - 14 * (g - 3), 18, 40), TOWN if g < 3 else W.BLUE if g == 4 else FLAME, PM, 446, 1130) for g in range(-1, 6)]
    # and that is the man who writes things down, he is writing it, he said that he would not
    PWR = "he said I must not tell you his name and then he wrote it down"; c = P(480, FY + 20, -600); f = W.unit(P(-0.5, 0, -0.85)); sit(w, c, f, TOWN, 1.8, ((0.9, 0.8), (0.9, 0.9)), PWR); hd(c + UP * 220, 48, f, W.BLUE, MARBLE, PWR, False); [fill(w, c + f * 170 + UP * (96 - 0 * g) + P(-f[2], 0, f[0]) * (g - 1) * 58, W.unit(UP - f * 0.5), P(-f[2], 0, f[0]), (110, 10, 53), W.BLUE if g != 1 else MARBLE, PWR, 446, 1130) for g in range(3)]

    for i in range(9):
        a = math.radians(14 + (166 - (14)) * i / max(1, 9 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TOWN, MARBLE)[i % len((TOWN, MARBLE))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.3, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="they are all shouting and nobody has got a bucket"); hd(c + UP * 1.3 * 196, 27 * 1.3, W.unit(f + UP * 0.3), W.BLUE, (TOWN, MARBLE)[(i + 1) % len((TOWN, MARBLE))], "they are all shouting and nobody has got a bucket", i % 3 == 0)

    floors.lay(w, "lattice", FY - 6, "that is the ground and you can see all the shadows", TOWN, FLAME)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is waving and we are not saying who", "it is all wood on the inside and he knew that", "he said I must not tell you his name and then he wrote it down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "temple": eye([-60, 90, -1950], [0, 60, 0], 86),
    "him": eye([-350, -300, -1950], [-100, -520, -760], 42),
    "writer": eye([200, -250, -1950], [520, -660, -700], 36),
}
PARTS = {"nucleus": "Campfires", "membrane": "Fishbones", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Mass", 4), ("StagBeetle", "Time", 4), ("Actias", "Charge", 4), ("OrchidMantis", "Space", 4), ("Zeus", "Charge", 4))]
HIVES = []
