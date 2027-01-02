"""It is a button and it is brass and it is in the right place.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywenttotheoperaaftertheyhaddone"
SEED = 3591
NAME = "They Fell Out About Who Was Sitting at the Piano"
DESCRIPTION = "There were two of them and they were friends, and they were both very good at tunes. And one of them had written an opera, and he was in it, and he was being the man who dies. And while he was up there singing, the other one played the harpsichord for him. And then he died, and it was only half past nine. And so he got up and he came round the side, and he said, I will do the harpsichord now, move up. And the other one said, no. And it was still going on, and there were people singing. And they pushed each other. And the people at the front could see. And everybody went outside, and it was a market, and there was a crowd, and somebody held the hats. And they had swords, because you did then. And he went for him, and it was a really good one, and it was going right in the middle. And there was a button. And it was a big brass one, and his mum had sewn it on, and she did them double. And the sword went into it, and it broke. And he looked at the bit that he had got left. And the other one looked at his button. And nobody said anything. And if it had been one along then there would not have been any of it, there would not have been the fireworks one, and there would not have been the one where you all stand up. And after a bit they went for their dinner. And they went to the opera, and he let him have a go."
SUBJECT = "The duel between George Frideric Handel and Johann Mattheson in the Goosemarket at Hamburg on 5 December 1704, over the harpsichord at Mattheson's opera Cleopatra; the sword broke on a metal coat button."
ORIGIN = {
    "maker": "somebody's mum, who did them double",
    "today": "he is having a look at it",
    "needs": "his dinner",
}
COAT, BRASS, OTHER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(-11, 12):                                                  # the front of a coat, and the core is the button
        for j in range(-11, 11):
            x = i * 92; y = j * 92 + 40; q = math.hypot(x, y)
            if not 610 < q < 1040: continue
            z = 40 + 50 * math.sin(x * 0.011 + 0.4 * math.sin(y * 0.006)) + 0.00018 * x * x * 0; seam = i in (-3, 3) or (i in (-8, 8)); p = P(x, y, z); fill(w, p, P(-0.45 * math.cos(x * 0.011), 0, -1), UP, (88, 15, 88), W.BLUE if seam and j % 2 else OTHER if i % 4 == 2 else COAT, "there was a button and it was in the right place", 446, 1130)
    for r, (R, z, th_) in enumerate(((480, -190, 26), (536, -150, 30), (580, -90, 24))):   # and it was a big brass one
        k = round(math.tau * R / 74); [fill(w, P(math.cos(a) * R, math.sin(a) * R, z), P(math.cos(a) * 0.4 * (r - 0.6), math.sin(a) * 0.4 * (r - 0.6), -1), P(-math.sin(a), math.cos(a), 0), (52, th_, math.tau * R / k * 0.93), W.BLUE if (j + r) % 8 == 0 else BRASS, "it was a big brass one", 446, 1130) for j in range(k) for a in [math.tau * j / k] if np.linalg.norm(P(R, 0, z)) > 485]
    for e in (-1, 1): [rod(P(e * 100, y0, -478), P(e * 100, y0 + 110 * (1 if y0 > 0 else -1), -474), 16, OTHER, "his mum had sewn it on and she did them double", 38) for y0 in (40, -40)] if False else None
    for y in (830, -830): c = P(0, y, -60); disc(c, P(0, 0, -1), 130, BRASS, "it was a big brass one", 44, 24, lambda t: W.BLUE if 0.6 < t < 0.8 else BRASS); [rod(c + P(24 * e, -34, -36), c + P(-24 * e, 34, -36), 14, W.BLUE, "his mum had sewn it on and she did them double", 30) for e in (-1, 1)]
    h = P(-960, -190, -420); a_ = P(-430, -40, -470); d = W.unit(a_ - h); u_ = W.unit(np.cross(d, Z))   # and the sword went into it, and it broke
    for i in range(11): c = h + d * (110 + 42 * i); [fill(w, c + u_ * 19 * v, Z, d, (34 - 1.1 * i, 22, 40), W.BLUE if v > 0 else BRASS, "the sword went into it and it broke", 446, 1130) for v in (-1, 1) if not (i == 10 and v > 0) and np.linalg.norm(c) < 1100]
    for n, (x, y, z, q) in enumerate(((-330, -330, -520, 0.9), (-180, -430, -560, 2.2), (-420, -480, -470, 0.2))): c = P(x, y, z); t = P(math.cos(q), math.sin(q), 0); rod(c - t * (70 - 20 * n), c + t * (70 - 20 * n), 30 - 5 * n, W.BLUE if n == 1 else BRASS, "the sword went into it and it broke", 44)
    [fill(w, h + d * 88 + (u_ * math.cos(q) + np.cross(d, u_) * math.sin(q)) * 74, d, u_ * -math.sin(q) + np.cross(d, u_) * math.cos(q), (58, 18, 60), W.BLUE if z % 3 == 0 else BRASS, "the sword went into it and it broke", 446, 1130) for z in range(8) for q in [math.tau * z / 8] if np.linalg.norm(h + d * 88 + (u_ * math.cos(q) + np.cross(d, u_) * math.sin(q)) * 74) < 1106]
    m1 = P(-640, -760, -380); man(w, m1, UP, W.unit(P(0.8, 0.2, -0.4)), OTHER, 2.6, ((0.7, 1.7), (0.8, 0.6)), 0.7, part="he went for him"); hd(m1 + UP * 492, 82, P(0.7, 0.2, -0.6), W.BLUE, OTHER, "he went for him"); [ball(m1 + UP * 470 + P(-20 + 0 * v, 40 - 46 * v, 80), 34, OTHER, "he went for him", 18, 12) for v in range(3)]
    hc = P(330, -700, -640)                                                   # and he had a go on the harpsichord
    for i in range(-3, 5):
        for j in range(3): wd = 1.0 if i < 1 else 1 - 0.22 * (i - 1) * (j / 2); (fill(w, hc + P(62 * i * 1.1, 0, 84 * j - 40), UP, X, (80, 34, 64), W.BLUE if (i + j) % 4 == 0 else BRASS, "he played the harpsichord for him", 446, 1130) if wd > 0.4 and np.linalg.norm(hc + P(68 * i, 0, 84 * j - 40)) < 1100 else None)
    [fill(w, hc + P(-190 + 27 * i, 26, -98), UP, Z, (24, 13, 58), W.BLUE if i % 2 else OTHER, "he played the harpsichord for him", 446, 1130) for i in range(17)]; [fill(w, hc + P(70 * i, 120 + 10 * i, 150), P(0, 0.4, -1), X, (150 + 10 * i, 18, 66), COAT if i % 2 else BRASS, "he played the harpsichord for him", 446, 1130) for i in range(-2, 4) if np.linalg.norm(hc + P(70 * i, 120, 150)) > 530]; [rod(hc + P(x, -20, z), hc + P(x, -190, z), 24, BRASS, "he played the harpsichord for him", 46) for x in (-190, 190) for z in (-30, 110)]
    for n in range(6): c = P(-260 + 100 * n, -900 - 14 * (n % 2), -480 + 50 * (n % 3)); (hd(c, 58, P(0, 0.4, -1), (OTHER, W.BLUE, COAT)[n % 3], (BRASS, OTHER)[n % 2], "there was a crowd and somebody held the hats") if np.linalg.norm(c) < 1050 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the sword went into it and it broke", "his mum had sewn it on and she did them double", "he went for him", "he played the harpsichord for him", "there was a crowd and somebody held the hats", "it was a big brass one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "button": eye([0, 60, -2050], [0, 0, 0], 82),
    "sword": eye([-620, 60, -1560], [-240, -60, -80], 66),
    "music": eye([520, -260, -1560], [180, -240, -60], 68),
}
PARTS = {"nucleus": "Pianos", "membrane": "Score", "cytoplasm": ("Button", "even"), "sky": "Gateways"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "BirdOfParadise", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Mass", 4), ("Macaw", "Time", 3), ("ViolinBeetle", "Charge", 4), ("Spoonbill", "Space", 3), ("PeacockSpider", "Charge", 4))]
HIVES = []
