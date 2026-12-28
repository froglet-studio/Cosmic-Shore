"""It is a bowl and it is nearly there.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgottwoleftandhewaswinning"
SEED = 3579
NAME = "There Were a Hundred and Thirty Ships and It Was His Go"
DESCRIPTION = "It was a nice evening, and it was on the grass, and you could see the sea from there. And he had got two left. And he was winning, or he said that he was. And a man came running up the hill, and he was called Fleming, and he could not talk. He put his hands on his knees. And then he said, it is them. And they all looked, and it was a line, and it was seven miles long, and it was Spain. And it had got castles on it. And everybody dropped what they had got. And somebody said, run. And he did not run. He had a look at the grass, and he had a look at the little white one down at the end, and he licked his finger and he held it up. And he said, there is plenty of time to finish the game and beat them as well. And some people think that he was ever so brave. And some people say that the tide was coming in, and you could not have got a boat out for hours if you had gone down there and pushed. And he knew that, and he did not say it. And he bent down, and he let go, and it went ever so slowly, and it curled round. And everybody watched it, and there were a hundred and thirty ships and nobody was looking at them. And there were bonfires all the way to Scotland by then. And nobody wrote down who won."
SUBJECT = "Sir Francis Drake finishing his game of bowls on Plymouth Hoe on 19 July 1588 as the Spanish Armada is sighted off the Lizard by Captain Thomas Fleming; the tide against the English fleet, and the chain of beacons."
ORIGIN = {
    "maker": "a nice evening and a flat bit of grass",
    "today": "it is curling round nicely",
    "needs": "everybody to stop shouting",
}
SHIP, MAN, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    tube(w, [P(-1040, 170, 60), P(-860, 300, -60), P(-690, 350, -190), P(-610, 330, -250)], [120, 112, 80, 92], MAN, "he bent down and he let go", 14, 52, lambda t, k: W.BLUE if 0.62 < t < 0.78 or (k * 5 + int(t * 21)) % 17 == 0 else MAN)   # the core is the bowl, and he has just let go of it
    for n, (d0, d1, r_) in enumerate((((-0.80, 0.62, -0.20), (0.10, 1.0, -0.10), 46), ((-0.80, 0.52, -0.36), (0.20, 0.86, -0.55), 48), ((-0.80, 0.38, -0.50), (0.05, 0.50, -0.95), 46), ((-0.85, 0.20, -0.52), (-0.25, 0.08, -1.0), 42), ((-0.93, 0.10, -0.30), (-0.62, -0.62, -0.62), 44))):
        a, b = W.unit(P(*d0)), W.unit(P(*d1)); pts = [W.unit(a * (1 - u) + b * u) * (610 - 40 * math.sin(math.pi * u) - 20 * u) for u in (0, 0.25, 0.5, 0.75, 1.0)]; tube(w, pts, [r_ + 6, r_, r_ - 3, r_ - 6, r_ - 16], MAN, "he bent down and he let go", 8, 42, lambda t, k: W.BLUE if t > 0.90 or 0.45 < t < 0.52 else MAN)
    for i in range(-11, 12):                                                  # and it was on the grass
        for r in range(12):
            x = i * 88; z = -820 + 128 * r; y = -470 - 0.00016 * x * x - 0.00022 * (z + 100) ** 2; p = P(x, y, z); s_ = abs(i) // 2 % 2
            if 485 < np.linalg.norm(p) < 1108: fill(w, p, P(0.0004 * x, 1, 0.0005 * z), Z, (84, 16, 122), W.BLUE if abs(i) in (5, 6) and r % 2 else SHIP if (i * 7 + r * 5) % 31 == 0 else GRASS if s_ or r % 2 else W.BLUE, "it was on the grass", 446, 1130)
    for n, (x, z, dd) in enumerate(((430, -620, W.BLUE), (300, -540, SHIP), (560, -500, SHIP), (470, -760, MAN), (-250, -640, MAN))): y = -470 - 0.00016 * x * x - 0.00022 * (z + 100) ** 2 + (34 if n == 0 else 84); ball(P(x, y, z), 32 if n == 0 else 76, dd, "it was the little white one down at the end" if n == 0 else "he had got two left", 17 if n == 0 else 27, 13, (lambda q: W.BLUE) if n == 0 else (lambda q, dd=dd: W.BLUE if abs(q[0]) > 0.86 else dd))
    for i in range(33):                                                       # and it was a line and it was seven miles long and it was Spain
        a = math.radians(-22 + 224 * i / 32)
        for m in range(3): p = P(math.cos(a) * (820 + 84 * m), 40 + 30 * math.sin(i * 1.3 + m), math.sin(a) * (820 + 84 * m) * 0.92 - 20); (fill(w, p, P(-0.2 * math.cos(i * 1.3 + m), 1, 0), P(-math.sin(a), 0, math.cos(a)), (80, 13, 106), W.BLUE if math.sin(i * 1.3 + m) > 0.7 else GRASS, "it was the sea and you could see it from there", 446, 1130) if np.linalg.norm(p) < 1108 else None)
    for n in range(11):
        a = math.radians(-16 + 212 * n / 10); c = P(math.cos(a) * 900, 100, math.sin(a) * 830 - 20); t = P(-math.sin(a), 0, math.cos(a)); o = P(math.cos(a), 0, math.sin(a)); k_ = 1.0 if n in (0, 10) else 1.15
        for i in range(-2, 3): fill(w, c + t * 46 * i * k_ + UP * (6 * i * i), o, t, (56, 54, 44 * k_), W.BLUE if i == 0 else SHIP, "it was Spain", 446, 1130)
        for i in (-2, 2): [fill(w, c + t * 46 * i * k_ + UP * (66 + 34 * m), o, t, (30, 50, 40), SHIP if m else W.BLUE, "it had got castles on it", 446, 1130) for m in (0, 1)]
        for g in (-1, 0, 1):
            for m in range(3): q = c + t * 62 * g * k_ + UP * (110 + 62 * m - 22 * abs(g)) - o * 12; (fill(w, q, o, t, (52, 12, (58 - 8 * m) * k_), (MAN if (m, g) == (1, 0) else W.BLUE), "it was Spain", 446, 1130) if np.linalg.norm(q) < 1108 else None)
    fl = P(690, -640, -470); man(w, fl, UP, W.unit(P(-0.8, -0.2, -0.5)), SHIP, 2.2, ((0.7, 0.5), (0.7, 0.6)), 0.5, part="a man came running up the hill"); hd(fl + UP * 420, 70, P(-0.7, -0.2, -0.7), SHIP, W.BLUE, "a man came running up the hill")
    for n, (x, z, arm) in enumerate(((-720, -330, 2.3), (-560, -500, 0.8))): b = P(x, -680 - 30 * n, z); man(w, b, UP, W.unit(P(0.6, 0.1, -0.8)), (MAN, SHIP)[n], 1.9, ((1.4, arm), (0.7, 0.7)), 0.1, part="everybody dropped what they had got"); hd(b + UP * 366, 60, P(0.5, 0.1, -0.8), (MAN, SHIP)[n], W.BLUE, "everybody dropped what they had got"); [fill(w, b + UP * (420 + 34 * v), UP, X, (120 - 50 * v, 16 + 20 * v, 120 - 50 * v), (SHIP, MAN)[n] if v else W.BLUE, "everybody dropped what they had got", 446, 1130) for v in (0, 1)]
    for e in (-1, 1): bc = P(840 * e, -330, -470); tube(w, [bc - UP * 220, bc], [18, 22], SHIP, "there were bonfires all the way to Scotland", 5, 50) if e > 0 else None; [fill(w, bc + P(26 * math.cos(q), 50 + 22 * (z % 2), 26 * math.sin(q)), P(math.cos(q), 0.2, math.sin(q)), UP, (30, 12, 84), W.BLUE if z % 3 == 0 else SHIP, "there were bonfires all the way to Scotland", 446, 1130) for z in range(7) for q in [math.tau * z / 7]] if e > 0 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was the little white one down at the end", "he had got two left", "a man came running up the hill", "everybody dropped what they had got", "there were bonfires all the way to Scotland", "he bent down and he let go", "it had got castles on it", "it was Spain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bowl": eye([0, 160, -2050], [0, 0, 0], 80),
    "hand": eye([-560, 620, -1450], [-180, 200, 0], 72),
    "ships": eye([1000, 260, -1300], [120, 40, 0], 76),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Galleon", "cytoplasm": ("Leaf", "even"), "sky": "Lighthouses"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Bee", "Mass", 2))]
HIVES = []
