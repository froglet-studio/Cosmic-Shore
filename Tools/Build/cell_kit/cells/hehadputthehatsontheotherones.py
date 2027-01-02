"""It is a boot and it goes twenty one miles.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadputthehatsontheotherones"
SEED = 3533
NAME = "They Fitted Him as Soon as He Put His Foot In"
DESCRIPTION = "There were seven of them, and he was the littlest, and he was as big as a thumb. And there was not any dinner. So their mum and dad took them for a walk, and they came home without them. And he had dropped some white stones, so that was all right. And they did it again, and it was bread that time, and the birds had it. And it was raining. And he went up a tree and he saw a light. And a lady came to the door, and she said, you can not come in here, he eats them. And he was a giant. And he had seven little girls, and they were in one big bed, and they had all got a crown on. And the boys were in the other bed, and they had their nightcaps. So in the night he got up, and he swapped them. And I do not want to say what that did. And they ran. And the giant put his boots on, and they went seven leagues, and he went over a river as if it was a puddle. And he got tired, and he had a sit down, and it was on the very rock that they were under. And he snored. And the littlest one came out. And he got hold of the boots and he pulled."
SUBJECT = "Hop o' My Thumb, Le Petit Poucet, by Charles Perrault, 1697: white pebbles and breadcrumbs, the ogre asleep on the rock, his seven daughters' golden crowns, stealing the seven-league boots."
ORIGIN = {
    "maker": "somebody who did not want to walk",
    "today": "he has got hold of one heel",
    "needs": "six more pairs of feet to run with",
}
GIANT, ROCK, BOOTS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    rows(P(0, 760, 120), (560, 210, 250), 80, 24, "he had a sit down", lambda q, m, i: W.BLUE if m in (3,) and i % 2 else ROCK if m in (4, 5) else GIANT, lambda q: True)
    hc = P(-560, 640, -240); ball(hc, (190, 180, 180), GIANT, "he snored", 48, 15, lambda q: BOOTS if q[0] < -0.5 or q[2] > 0.4 or q[1] < -0.62 else GIANT); [fill(w, hc + P(62 * e - 6 + 22 * x, 34 - 6 * (1 - abs(x)), -178), P(0, 0, -1), X, (12, 14, 24), W.BLUE, "he snored", 446, 1130) for e in (-1, 1) for x in (-1, 0, 1)]; ball(hc + P(0, -16, -186), (42, 36, 48), GIANT, "he snored", 22, 14); disc(hc + P(4, -86, -160), P(0, -0.1, -1), 48, W.BLUE, "he snored", 24, 16)
    for n in range(4): zc = hc + P(-60 - 90 * n, 190 + 60 * n, -190 - 10 * n); s_ = 30 + 12 * n; [fill(w, zc + P(dx * s_, dy * s_, 0), P(0, 0, -1), P(*al), (13, 12, ln * s_), W.BLUE if n % 2 else ROCK, "he snored", 446, 1130) for dx, dy, al, ln in ((0, 0.8, (1, 0, 0), 1.6), (0, 0, (0.75, 1, 0), 1.5), (0, -0.8, (1, 0, 0), 1.6)) if np.linalg.norm(zc) < 1110]
    for e in (-1, 1):                                                         # and the giant put his boots on, and they went seven leagues
        tube(w, [P(e * 380, 700, -60), P(e * 620, 560, -170), P(e * 690, 330, -190), P(e * 680, 120, -160)], [160, 168, 140, 116], ROCK, "he had a sit down", 18, 56, lambda t, k: W.BLUE if (k * 5 + int(t * 16) * 3) % 23 == 0 else ROCK)
        o = P(e * 680, 0, -160) if e > 0 else P(-700, -20, -180)
        tube(w, [o + P(0, 110, 0), o + P(0, -120, 0), o + P(0, -380, 10), o + P(0, -560, 0)], [186, 158, 142, 156], BOOTS, "the giant put his boots on", 20, 58, lambda t, k: W.BLUE if t < 0.06 or (k * 3 + int(t * 18)) % 29 == 0 else BOOTS); [fill(w, o + P(math.cos(q) * 200, 120 + 40 * v, math.sin(q) * 200), P(math.cos(q), 0.4, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (46, 22, 62), W.BLUE if (i + v) % 4 == 0 else GIANT, "the giant put his boots on", 446, 1130) for v in (0, 1) for i, q in enumerate([math.tau * z / 19 for z in range(19)])]
        t0 = o + P(0, -600, -170); ball(t0 + P(-40 * e, 30, -60), (150, 120, 220), BOOTS, "the giant put his boots on", 52, 15, lambda q: W.BLUE if q[2] < -0.93 else BOOTS, lambda q: q[1] > -0.55); [fill(w, o + P(-40 * e + 78 * x, -712, -30 - 84 * z), UP * -1, X, (74, 40, 78), W.BLUE if (x + z) % 3 == 0 else GIANT, "they went seven leagues", 446, 1130) for x in (-1, 0, 1) for z in range(-1, 5) if np.linalg.norm(o + P(78 * x, -712, -30 - 84 * z)) < 1130]
        [fill(w, o + P(-60 * e + 50 * x, -300 - 76 * m, -168 + 0 * m), P(0, 0, -1), P(1, 0.5 * (1 if (m + 0) % 2 else -1), 0), (13, 13, 96), W.BLUE, "they fitted him as soon as he put his foot in", 446, 1130) for m in range(4) for x in (0,)]
    lt = P(-360, -800, -560); man(w, lt, W.unit(P(0.35, 1, 0)), W.unit(P(-1, 0.1, 0.2)), GIANT, 1.75, ((1.7, 1.4), (1.7, 1.1)), 0.7, hat=W.BLUE, part="he got hold of the boots and he pulled")
    for i in range(30):                                                       # and it was on the very rock that they were under
        for v in range(4):
            a = math.radians(196 + 148 * i / 29) if v < 4 else 0; R = 480 + 40 * v; p = P(math.cos(a) * R * 0.94, math.sin(a) * R + 10, 160 - 150 * v + 26 * math.sin(i * 2.1 + v)); (fill(w, p, P(-math.cos(a), -math.sin(a), 0.2 * math.sin(i * 3)), P(-math.sin(a), math.cos(a), 0), (120, 26 + 20 * ((i + v) % 2), 84), W.BLUE if (i * 5 + v * 3) % 13 == 0 else ROCK, "it was on the very rock that they were under", 446, 1130) if 470 < np.linalg.norm(p) < 1100 else None)
    for n in range(6): x = -210 + 100 * n; hd(P(x, -650 - 30 * (n % 2), -430), 52, P(-0.002 * x, 0.5, -1), BOOTS if n % 2 else GIANT, W.BLUE if n % 3 == 0 else ROCK, "there were seven of them"); tube(w, [P(x, -712 - 30 * (n % 2), -410), P(x, -820, -400)], [36, 52], GIANT if n % 2 else BOOTS, "there were seven of them", 9, 36)
    for n in range(12): t = n / 11; p = P(-240 + 700 * t, -812 + 8 * (n % 2), -720 - 60 * math.sin(t * 5)); ball(p, (28, 18, 24), W.BLUE, "he had dropped some white stones", 18, 12)
    for n in range(5): c = P(-160 + 90 * n, 590, -330); [fill(w, c + P(math.cos(q) * 30, 20 * (z % 2), math.sin(q) * 30), P(math.cos(q), 0, math.sin(q)), UP, (20, 11, 42), BOOTS if z % 2 else W.BLUE, "they had all got a crown on", 446, 1130) for z in range(7) for q in [math.tau * z / 7]]
    for x in range(-12, 13): [fill(w, P(x * 92, -856, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else ROCK if (x + z) % 2 else GIANT, "he went over a river as if it was a puddle", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -856, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got hold of the boots and he pulled", "they had all got a crown on", "there were seven of them", "he had dropped some white stones", "he snored", "they fitted him as soon as he put his foot in", "the giant put his boots on")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "giant": eye([0, 60, -2050], [0, 0, 0], 78),
    "boots": eye([-760, -260, -1600], [-160, -160, -80], 72),
    "asleep": eye([-620, 700, -1450], [-160, 340, 0], 72),
}
PARTS = {"nucleus": "Boots", "membrane": "Baretrees", "cytoplasm": ("Shoe", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
