"""It is a tower and he has got a piano up at the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadaflatatthetopandheonlyaskededisonup"
SEED = 3667
NAME = "Everybody Hated It and He Said I Am in Love With It Too"
DESCRIPTION = "There were three hundred people who said it was horrible, and they were all artists, and they wrote to the paper. And they said it was like a lamp post, and it was like a chimney, and they said it was going to fall on them. And there was a man who had his lunch in it every single day, and it was because it was the only place where he could not see it. And there were eighteen thousand bits. And there were two and a half million rivets, and there were men who threw them, red hot, and other men who caught them. And it was only supposed to be for twenty years. And he had thought about the wind and he had not thought about much else. And at the very top he had a flat made. And it had wallpaper, and it had a piano, and there were some nice chairs with tassels. And a lot of rich people said they would pay him anything to sleep in it for one night. And he said no. And he went up there and he did experiments, with the weather. And one time he had Mister Edison to tea. And when it had been twenty years they came to take it down. And he said, but it is a wireless. And it was. And it grows in the summer, by about a hand. And they paint it, and when they get to the end they start again."
SUBJECT = "Gustave Eiffel's private apartment at the top of the Eiffel Tower, 1889, with its piano, Thomas Edison's visit, the protest of the artists and Maupassant's lunches."
ORIGIN = {
    "maker": "an engineer who liked it up there",
    "today": "somebody has come to tea",
    "needs": "twenty more years",
}
TOWER, FLAT, PEOPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # three hundred people said it was horrible: four legs that lean in, all crosses, and the core is between them
    def leg(y): return 330 + 560 * max(0.0, (520 - y) / 1300) ** 1.7
    ys = [-780 + 118 * i for i in range(12)]
    for ix, iz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for y0, y1 in zip(ys, ys[1:]):
            a_, b_ = leg(y0), leg(y1); w0, w1 = 58 + 0.14 * (520 - y0) / 2, 58 + 0.14 * (520 - y1) / 2
            c = [P(ix * a_ + dx * w0, y0, iz * a_ + dz * w0) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e = [P(ix * b_ + dx * w1, y1, iz * b_ + dz * w1) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k in range(4):
                (rod(c[k], e[k], 26, TOWER, "there were two and a half million rivets", 58, 0) if 500 < np.linalg.norm((c[k] + e[k]) / 2) < 1090 else None); (rod(c[k], e[(k + 1) % 4], 15, W.BLUE if k % 2 else TOWER, "there were two and a half million rivets", 60, 0) if 500 < np.linalg.norm((c[k] + e[(k + 1) % 4]) / 2) < 1090 else None)
    for s_ in range(4):                                                       # and there is an arch between the legs, and it does not hold anything up
        nn = (-Z, X, Z, -X)[s_]; al = np.cross(UP, nn)
        for i in range(17): q = math.pi * (i + 0.5) / 17; p = nn * 800 + al * 560 * math.cos(q) + UP * (-640 + 330 * math.sin(q)); [fill(w, p + UP * 60 * v * math.sin(q) + al * 60 * v * math.cos(q) + nn * -40 * (330 * math.sin(q) / 330), nn, W.unit(-al * math.sin(q) + UP * 0.6 * math.cos(q)), (46, 20, 92), W.BLUE if v and i % 2 else TOWER, "there were two and a half million rivets", 446, 1130) for v in (0, 1) if 500 < np.linalg.norm(p) < 1080]
    # and at the very top he had a flat made
    y = 560
    for i in range(-5, 6):
        for j in range(-4, 5): p = P(94 * i, y, 94 * j); (fill(w, p, UP, X, (90, 20, 90), W.BLUE if (i + j) % 2 else FLAT, "at the very top he had a flat made", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
    for i in range(-5, 6): [(fill(w, P(94 * i, y + 62 + 88 * r, 376), -Z, UP, (90, 14, 84), PEOPLE if (i + r) % 2 else FLAT if r % 2 else W.BLUE, "it had wallpaper and there were chairs with tassels", 446, 1130) if np.linalg.norm(P(94 * i, y + 62 + 88 * r, 376)) < 1090 else None) for r in range(4)]
    for e in (-1, 1): [(fill(w, P(500 * e, y + 62 + 88 * r, 94 * j), -X * e, UP, (90, 14, 84), FLAT if (j + r) % 2 else W.BLUE, "it had wallpaper and there were chairs with tassels", 446, 1130) if np.linalg.norm(P(500 * e, y + 62 + 88 * r, 94 * j)) < 1090 else None) for r in range(3) for j in range(0, 4)]
    for r in range(4): k = 4; R = 420 - 104 * r; [(fill(w, P(math.cos(q) * R, y + 400 + 46 * r, math.sin(q) * R * 0.8 + 40), W.unit(P(math.cos(q) * 0.5, 1, math.sin(q) * 0.5)), P(-math.sin(q), 0, math.cos(q)), (96, 14, math.tau * R * 0.9 / max(6, round(R / 14)) * 0.95), TOWER if r % 2 else W.BLUE, "at the very top he had a flat made", 446, 1130) if np.linalg.norm(P(math.cos(q) * R, y + 400 + 46 * r, math.sin(q) * R * 0.8 + 40)) < 1096 and math.sin(q) > -0.5 else None) for z_ in range(max(6, round(R / 14))) for q in [math.tau * z_ / max(6, round(R / 14))]]
    pn = P(-290, y + 20, -60); [fill(w, pn + P(58 * i, 50 + 58 * r, 0), -Z, UP, (54, 34, 54), W.BLUE if r == 1 and i % 2 else TOWER, "it had a piano", 446, 1130) for i in (-1, 0, 1, 2) for r in range(3)]; [fill(w, pn + P(29 * i - 40, 78, -52), UP, X, (24, 12, 58), W.BLUE if i % 2 else PEOPLE, "it had a piano", 446, 1130) for i in range(7)]
    for n, (x, D_, nm) in enumerate(((80, PEOPLE, "he went up there and he did experiments"), (330, FLAT, "and it was mister edison"))):
        b = P(x, y + 18, -170); sit(w, b, W.unit(P(0.6 if n == 0 else -0.8, 0, -0.6)), D_, 1.25, ((1.3, 0.9), (1.0, 0.8)), nm); hd(b + UP * 178, 46, P(0.5 if n == 0 else -0.7, 0, -0.8), W.BLUE, PEOPLE if n else TOWER, nm); [fill(w, b + UP * 224 + P(math.cos(q), 0, math.sin(q)) * 30, P(math.cos(q), 0, math.sin(q)), UP, (32, 11, 50), D_, nm, 446, 1130) for q in [math.tau * z_ / 6 for z_ in range(6)]]
    disc(P(205, y + 96, -200), UP, 64, W.BLUE, "and it was mister edison", 28, 13); rod(P(205, y + 14, -200), P(205, y + 88, -200), 16, TOWER, "and it was mister edison", 36, 3)
    # and three hundred people who did not like it, down at the bottom, and one who is having his lunch
    for n in range(9): x = -640 + 160 * n; z = -560 - 50 * (n % 2) + 0.0004 * x * x; b = P(x, -830, z); f = W.unit(P(-0.4 * x / 640, 0.6, 0.7)); (man(w, b, UP, f, PEOPLE if n % 3 else FLAT, 1.15, ((1.5, 2.4), (0.6, 0.6)) if n % 2 else ((0.9, 0.7), (1.5, 2.3)), 0.2, part="they said it was like a lamp post"), hd(b + UP * 224, 40, f, W.BLUE, TOWER, "they said it was like a lamp post")) if np.linalg.norm(b) < 1120 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it was mister edison", "he went up there and he did experiments", "it had a piano", "it had wallpaper and there were chairs with tassels", "at the very top he had a flat made", "they said it was like a lamp post")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([0, 40, -2050], [0, 20, 0], 88),
    "flat": eye([-100, 800, -1500], [0, 680, 0], 56),
    "under": eye([420, -900, -1450], [0, 160, 0], 84),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Birdcages", "cytoplasm": ("Confetti", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Time", 2), ("Geococcyx", "Mass", 4), ("Basilisk", "Charge", 4), ("Lion", "Mass", 1), ("Cordylus", "Space", 4))]
HIVES = []
