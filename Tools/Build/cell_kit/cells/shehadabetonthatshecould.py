"""It is a bicycle and she has only just learned.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadabetonthatshecould"
SEED = 3488
NAME = "She Had Never Been on One Until the Day Before She Went"
DESCRIPTION = "Two men had a bet, and it was about whether a lady could do it. And she had got three children. And she said that she would go. And she had never been on a bicycle. So somebody showed her how, and it took two days. And a man who sold water gave her some money, and she had his name on the back, and she used his name for hers as well. And she took a change of underwear and a gun. And she had a long skirt on, and it was no good at all, and the bicycle weighed as much as she did. So by Chicago she had got some bloomers, and she had got a better one. And she went round the world. And a lot of it was on a ship, but nobody had said that you could not go on a ship. And she sold bits of herself, for the adverts. She had one on her arm and one on her back and there were some all down her legs. And she told everybody all about it. She said that she had been shot, and she said that she had hunted tigers, and she said that she was an orphan. And it was different every time. And she ran into some pigs, and she broke her wrist. And she got home, and she was two weeks early. And nobody ever did find out who the two men were."
SUBJECT = "Annie Londonderry, Annie Cohen Kopchovsky, first woman to bicycle around the world, 1894 to 1895, Boston to Paris to Singapore, sponsored by Londonderry Lithia Spring Water, bloomers and advertising ribbons."
ORIGIN = {
    "maker": "a bet, and nobody ever found out whose",
    "today": "she is on top of the world and there are some pigs",
    "needs": "a better seat",
}
ROAD, SEA, ANNIE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(44):                                                       # she went round the world
        a = math.tau * i / 44; sea = 0.18 < ((i / 44) + 0.75) % 1 < 0.82 and (i // 6) % 2
        for v in range(-2, 3): p = P(math.sin(a) * 506, math.cos(a) * 506, 82 * v); fill(w, p, P(math.sin(a), math.cos(a), 0), P(math.cos(a), -math.sin(a), 0), (76, 17, 66), W.BLUE if v == 0 and i % 2 or abs(v) == 2 and i % 4 == 0 else SEA if sea else ROAD, "a lot of it was on a ship", 446, 1130)
    for i in range(9): a = math.radians(20 + 40 * i); b_ = a; [fill(w, P(math.sin(a + 0.09 * q) * 556, math.cos(a + 0.09 * q) * 556, 150 * g), P(math.sin(a), math.cos(a), 0.3 * g), P(0.2, 0.2, 1), (60, 40, 20), ROAD, "she went round the world", 446, 1130) for q in (-1, 1) for g in (-1, 1)] if 40 < 20 + 40 * i < 340 else None
    for g in (-1, 1):                                                         # it was a bicycle
        c = P(205 * g, 700, 0)
        for i in range(24): a = math.tau * i / 24; n_ = P(math.cos(a), math.sin(a), 0); fill(w, c + n_ * 158, n_, P(-math.sin(a), math.cos(a), 0), (34, 26, 40), W.BLUE if i % 6 == 0 else ANNIE, "it weighed as much as she did", 446, 1130); fill(w, c + n_ * 90, Z, n_, (13, 11, 92), W.BLUE, "it weighed as much as she did", 446, 1130) if i % 2 == 0 else None
        ball(c, 28, ANNIE, "it weighed as much as she did", 18, 11)
    BK = lambda x, y, z=0: P(x, 700 + y, z)
    [rod(BK(*a), BK(*b), 24, ANNIE, "it weighed as much as she did", 40, 4) for a, b in (((-205, 0, 26), (-70, 190, 0)), ((-70, 190, 0), (0, -20, 0)), ((0, -20, 0), (-205, 0, -26)), ((0, -20, 0), (150, 170, 0)), ((-70, 170, 0), (150, 180, 0)), ((205, 0, 0), (140, 230, 0)))]; rod(BK(140, 236, -90), BK(120, 236, 90), 20, W.BLUE, "it weighed as much as she did", 36)
    tube(w, [BK(-110, 214, 0), BK(-40, 214, 0)], [34, 20], SEA, "it weighed as much as she did", 8, 30)
    tube(w, [BK(-76, 236), BK(-40, 330), BK(10, 410)], [62, 66, 58], ANNIE, "she had her on her back as well", 11, 36, lambda t, k: W.BLUE if k % 3 == 0 else ANNIE)
    [tube(w, [BK(-60, 240, 50 * g), BK(70, 200 + 40 * g, 56 * g), BK(10 + 30 * g, 40 + 50 * g, 50 * g)], [48, 52, 26], SEA, "she had got some bloomers", 9, 36, lambda t, k: W.BLUE if t > 0.82 else SEA) for g in (-1, 1)]; [tube(w, [BK(0, 390, 56 * g), BK(70, 300, 86 * g), BK(130, 250, 76 * g)], [26, 24, 18], ANNIE, "she had her on her back as well", 7, 34) for g in (-1, 1)]
    hd(BK(40, 440 + 14, 0) + P(0, 0, 0), 58, P(0.6, 0, -0.8), ANNIE, SEA, "she had only just learned") if np.linalg.norm(BK(40, 454)) < 1160 else None
    [tube(w, [BK(-70, 330 - 60 * n, 20 * n - 20), BK(-220 - 20 * n, 330 - 80 * n + 30, 40 * n - 30), BK(-370, 270 - 90 * n, 30 * n), BK(-520, 270 - 100 * n, 30 * n)], [16, 24, 24, 12], [W.BLUE, SEA, ROAD][n], "it was for the adverts", 5, 46) for n in range(3)]
    for n in range(5): a = math.radians(38 + 13 * n); p = P(math.sin(a) * 545, math.cos(a) * 545, -90 + 90 * (n % 3)); beast(w, p, P(math.sin(a), math.cos(a), 0), W.unit(P(math.cos(a), -math.sin(a), -0.5)), ROAD if n % 2 else ANNIE, 0.85 + 0.1 * (n % 2), part="she ran into some pigs")
    def up(d): a = math.radians(d); return P(math.sin(a), math.cos(a), 0), P(math.cos(a), -math.sin(a), 0)
    u, t_ = up(112); c = u * 610                                              # and a lot of it was on a ship
    for v in range(-3, 4): [fill(w, c + u * 60 * h + t_ * 76 * v * (0.8 + 0.12 * h) + Z * 70 * g * (1 - 0.1 * abs(v)), Z * g - u * 0.3, t_, (62, 16, 74), W.BLUE if h == 2 else ANNIE, "nobody said that you could not go on a ship", 446, 1130) for h in range(3) for g in (-1, 1)]
    [tube(w, [c + u * 170 + t_ * 110 * v, c + u * 350 + t_ * 110 * v], [38, 38], SEA, "nobody said that you could not go on a ship", 9, 44, lambda t, k: W.BLUE if t > 0.75 else SEA) for v in (-1, 0, 1)]
    u, t_ = up(180); [beast(w, u * 545 + t_ * (250 - 420 * n) - Z * 60 * n, u, W.unit(t_ * (1 - 2 * n) - Z * 0.5), ANNIE if n else SEA, 1.7, part="she said that she had hunted tigers") for n in (0, 1)]
    for j, d in enumerate((226, 246, 266, 286)):                              # and she got home
        u, t_ = up(d); hh = (3, 5, 4, 3)[j]
        for h in range(hh):
            for x in (-1, 0, 1):
                for g in (-1, 1): fill(w, u * (560 + 66 * h) + t_ * 58 * x + Z * 96 * g, Z * g, u, (54, 15, 60), W.BLUE if (x + h) % 2 == 0 and h else SEA if j % 2 else ROAD, "she was two weeks early", 446, 1130)
        [fill(w, u * (575 + 66 * hh) + t_ * 48 * e, t_ * e + u * 0.8, Z, (112, 15, 190), ANNIE if j % 2 else SEA, "she was two weeks early", 446, 1130) for e in (-1, 1)]
    for n in range(4): u, t_ = up(302 + 11 * n); man(w, u * 540 - Z * 60 * (n % 2) + Z * 40, u, W.unit(t_ - Z * 0.4), ROAD if n % 2 else SEA, 1.3, ((1.0, 2.3), (0.9, 2.0)), 0.3, hat=W.BLUE, part="nobody did find out who the two men were")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it weighed as much as she did", "she had only just learned", "she had got some bloomers", "she had her on her back as well", "she ran into some pigs", "it was for the adverts", "nobody did find out who the two men were")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "world": eye([0, 160, -1950], [0, 60, 0], 72),
    "annie": eye([460, 900, -1050], [0, 760, 0], 66),
    "tigers": eye([-420, -900, -1150], [0, -300, 0], 78),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Bicycles", "cytoplasm": ("Ticket", "even"), "sky": "Tallships"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Beetle", "Time", 2))]
HIVES = []
