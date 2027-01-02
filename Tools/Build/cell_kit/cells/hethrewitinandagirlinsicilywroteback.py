"""Dear somebody. I am a sailor. Are you nice? Love, me.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hethrewitinandagirlinsicilywroteback"
SEED = 4116
NAME = "Four Thousand People Came to Look at Them Get Married"
DESCRIPTION = "It is a bottle and it is in the sea, and there is a letter in it, and it says, to somebody beautiful and far away. And there was a sailor and he was from Sweden, and it was a long night, and he was by himself. And he wrote a letter, and he put it in a bottle, and he put the cork in, and he threw it over the side. And he forgot. And two years went by. And there was a man in Sicily and he was fishing, and he found it, and he could not read it, and he gave it to his daughter for a joke. And she took it to the priest, because he knew some words. And she wrote back. And she said, I am not beautiful, but it is so funny that this little bottle went such a long way, that I had to answer. And he got it. And he wrote again. And she sent him a picture, and he said, you told a fib. And he got on a train. And they got married, and everybody in the whole town came, and there were people on the roofs. And I asked if the bottle was there, and it was, it was on the table, and it had got a flower in it."
SUBJECT = "Message in a bottle from a Swedish sailor to Syracuse Sicily, wedding 1958"
ORIGIN = {
    "maker": "the bottle, it knew the way, it took two years",
    "today": "glug, bob, scritch scritch, plop, bob",
    "needs": "somebody who writes back, please",
}
GLASS, CORK, WAVE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the bottle, it is floating, the core is the letter, and that is the cork, he pushed it in ever so hard
    PB = "that is the bottle and it is bobbing"; FY = -800; tilt = W.unit(P(1, 0.16, 0)); up = W.unit(P(-0.16, 1, 0))
    prof = ((-690, 330), (-670, 520), (-560, 566), (-450, 570), (-340, 570), (-230, 570), (-120, 570), (-10, 570), (100, 570), (210, 560), (320, 520), (420, 430), (510, 310), (600, 210), (700, 165), (800, 150), (890, 165))
    for (r, (x, R)) in enumerate(prof):
        k = round(math.tau * R / 108)
        for n in range(k):
            b = math.tau * n / k; e_ = up * math.sin(b) + Z * math.cos(b); q = tilt * x + e_ * R
            if e_[2] < -0.6 and 2 < r < 11: continue
            fill(w, q, W.unit(e_ + tilt * (0 if r < 9 or r > 13 else 0.7) - tilt * (1.5 if r == 0 else 0)), tilt, (math.tau * R / k * 0.88, 11, 98), W.BLUE if r in (2, 16) or n % 7 == 0 else GLASS, PB, 446, 1130) if 508 < np.linalg.norm(q) < 1090 else None
    [fill(w, tilt * (950 + 62 * g) + (up * math.sin(b) + Z * math.cos(b)) * (112 + 10 * g), up * math.sin(b) + Z * math.cos(b), tilt, (92, 22, 58), W.BLUE if g == 1 and n % 2 else CORK, "and that is the cork and he pushed it in hard", 446, 1130) for g in range(2) for n in range(8) for b in [math.tau * n / 8]]
    # that is the letter, there is some more of it, and that is the stamp that it did not need
    PL = "and that is the letter and it says to somebody beautiful"; [fill(w, P(-210 + 92 * i, 720 + 96 * j + 14 * math.sin(i), -120 + 14 * math.cos(i * 2)), -Z, X, (90, 12, 86), W.BLUE if (j == 1 and 0 < i < 4) or (j == 2 and i == 1) else CORK, PL, 446, 1130) for i in range(5) for j in range(3)]
    # that is him, he is on his ship, and that is her, she is on the beach with a pencil, and that is the priest, he knows some words
    PS = "that is the sailor and he has nearly forgotten"; c = P(-560, FY + 130, -560); f = W.unit(P(0.6, 0, -0.7)); [fill(w, c + P((i - 1.5) * 96, -50 - 22 * (m), e * (74 - 16 * m)), W.unit(P(0, -0.3, e)), X, (62, 14, 91), W.BLUE if m == 0 else CORK, PS, 446, 1130) for i in range(4) for e in (-1, 1) for m in range(2)]; man(w, c - UP * 40, UP, f, WAVE, 1.75, ((0.9, 2.2), (0.4, 0.6)), 0.0, part=PS); hd(c + UP * 303, 49, f, W.BLUE, CORK, PS, False); [fill(w, c + UP * (358 + 20 * g), UP, X, (110 - 50 * g, 18, 110 - 50 * g), W.BLUE if g else WAVE, PS, 446, 1130) for g in range(2)]
    PG = "that is her and she says I am not beautiful"; c = P(270, FY + 60, -690); f = W.unit(P(-0.6, 0, -0.8)); sit(w, c, f, GLASS, 2.1, ((0.9, 1.2), (0.9, 1.0)), PG); hd(c + UP * 256, 57, W.unit(f - UP * 0.2), W.BLUE, WAVE, PG, True); fill(w, c + f * 170 + UP * 130, W.unit(UP - f * 0.5), X, (120, 10, 92), W.BLUE, PG, 446, 1130); [fill(w, c + f * 150 + P(-30, 170 + 40 * g, 0), -Z, W.unit(P(0.3, 1, 0)), (15, 15, 38), CORK, PG, 446, 1130) for g in range(2)]
    PP = "and that is the priest and he knows some words"; c = P(560, FY + 20, -580); f = W.unit(P(-0.8, 0, -0.3)); man(w, c, UP, f, CORK, 1.8, ((0.9, 1.2), (0.6, 2.4)), 0.0, part=PP); [fill(w, c + P(math.cos(b) * R, y, math.sin(b) * R), P(math.cos(b), 0.2, math.sin(b)), UP, (R * 0.72, 13, 86), CORK if n % 4 else W.BLUE, PP, 446, 1130) for (y, R) in ((44, 104), (128, 84)) for n in range(8) for b in [math.tau * n / 8]]; hd(c + UP * 353, 49, f, W.BLUE, WAVE, PP, False)
    PW = "that is the sea and it goes all the way to Sicily"
    for i in range(24):
        for j in range(24):
            x, z = (i - 11.5) * 86, (j - 11.5) * 86; beach = x > 160 and z < -380; y = FY + 20 if beach else -745 + 44 * math.sin(x / 110 + 0.5 * math.sin(z / 90)) + 24 * math.cos(z / 74); q = P(x, y, z)
            if np.linalg.norm(q) < 1095: fill(w, q, UP if beach else W.unit(P(-0.4 * math.cos(x / 110), 1, 0.3 * math.sin(z / 74))), X, (80, 12, 80), W.BLUE if (not beach and math.sin(x / 110) > 0.8) else CORK if beach or (i + 2 * j) % 6 == 0 else WAVE, PW, 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is her and she says I am not beautiful", "that is the sailor and he has nearly forgotten", "and that is the priest and he knows some words")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 260, -1950], [0, 60, 0], 90),
    "sailor": eye([-500, -200, -1950], [-420, -560, -580], 40),
    "her": eye([300, -260, -1950], [400, -600, -680], 42),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hapalochlaena", "Space", 4), ("Brittlestar", "Time", 4), ("Trilobite", "Charge", 4), ("Cowfish", "Mass", 4), ("Zalophus", "Charge", 2))]
HIVES = []
