"""It is a baby and he has come out of the wrong place.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidhewantedadrink"
SEED = 3514
NAME = "They Were All Looking at the Other End"
DESCRIPTION = "His mum had been having him for eleven months. And there was a party, and it was in a field, and there was a lot to eat, and she had sixteen big barrels of it. And his dad said, I should not have any more of that. And she did. And then she had a funny feeling, and she had to go and lie down under a tree. And everybody came to help. And there was an old lady, and she gave her something, and it was so strong that everything shut. So he could not get out. So he had a look round. And he went up. And he went past her heart, and he climbed over her shoulder, and he got to where it goes two ways, and he went left. And he came out of her ear. And he did not cry like the other ones do. He shouted, and it was, drink, drink, drink. And you could hear him in the next country. And he was enormous. And they had to get him some milk, and it took seventeen thousand nine hundred and thirteen cows. And his dad said, what a big throat you have got. And that was his name."
SUBJECT = "The birth of Gargantua out of his mother Gargamelle's left ear, in Rabelais, 1534: the tripe feast, crying A boire, Grandgousier, 17,913 cows to give him milk."
ORIGIN = {
    "maker": "her husband, and he had said about the sausages",
    "today": "he has just had his first look at it",
    "needs": "seventeen thousand nine hundred and thirteen cows",
}
MUM, HAIR, FIELD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    ear = [P(-230, -180, -330), P(-330, 180, -400), P(-300, 520, -330), P(-60, 720, -270), P(250, 700, -260), P(480, 470, -260), P(520, 130, -270), P(430, -220, -290), P(250, -480, -320), P(40, -640, -350)]
    tube(w, ear, [60, 74, 88, 96, 98, 96, 88, 80, 84, 100], MUM, "he came out of her ear", 14, 56, lambda t, k: W.BLUE if (k * 3 + int(t * 31) * 5) % 23 == 0 else MUM)
    tube(w, [P(300, 500, -250), P(380, 260, -240), P(400, 20, -250), P(300, -260, -290), P(120, -430, -330)], [44, 52, 52, 50, 40], MUM, "he came out of her ear", 10, 48, lambda t, k: W.BLUE if k % 5 == 0 else MUM)
    rows(P(0, 0, 60), (640, 620, 560), 82, 22, "it goes two ways", lambda q, m, i: W.BLUE if (i + m * 2) % 7 == 0 else MUM, lambda q: q[2] > -0.34)
    ball(P(-60, -650, -330), (150, 130, 110), MUM, "he came out of her ear", 46, 14, lambda q: W.BLUE if q[1] < -0.86 else MUM); tube(w, [P(-60 + math.sin(q) * 90, -830 + math.cos(q) * 90, -380) for q in [math.tau * z / 12 for z in range(13)]], [21] * 13, FIELD, "it was a party", 6, 36)
    for i in range(23):                                                       # and she had to go and lie down under a tree
        for v in range(3):
            a = math.radians(38 + 150 * i / 22); r = 850 + 70 * v; b0 = P(math.cos(a) * r - 60, math.sin(a) * r, 60 + 90 * v); b1 = P(-math.sin(a), math.cos(a), -0.2)
            if np.linalg.norm(b0) < 1080: tube(w, [b0 - b1 * 90, b0 + P(math.cos(a), math.sin(a), 0) * 30 * math.sin(i + v), b0 + b1 * 90], [34, 38, 30], HAIR, "she had a funny feeling", 7, 46, lambda t, k: W.BLUE if k == v else HAIR)
    for n in range(7): t = n / 6; tube(w, [P(-430 - 20 * n, 620 - 60 * n, -80 + 40 * n), P(-640 - 24 * n, 260 - 70 * n, -60 + 40 * n), P(-600 - 34 * n, -260 - 40 * n, -80 + 50 * n), P(-720 - 10 * n, -560, -60 + 50 * n)], [30, 36, 34, 16], HAIR, "she had a funny feeling", 7, 48, lambda t, k: W.BLUE if (k + n) % 7 == 0 else HAIR) if n % 2 == 0 else None
    b = P(-90, -80, -600)                                                     # and he did not cry like the other ones do, he shouted
    ball(b - UP * 210, (118, 130, 104), HAIR, "he shouted", 40, 13, lambda q: W.BLUE if q[2] < -0.9 else HAIR); hc = b + UP * 6; ball(hc, (134, 122, 122), HAIR, "he shouted", 38, 13, lambda q: W.BLUE if q[1] > 0.86 else HAIR)
    [ball(hc + P(46 * e, 34, -120), 20, W.BLUE, "he shouted", 15, 12) for e in (-1, 1)]; disc(hc + P(0, -44, -132), P(0, -0.1, -1), 44, FIELD, "he shouted", 21, 16)
    for e in (-1, 1): tube(w, [b + P(100 * e, -150, -20), b + P(210 * e, -60, -40), b + P(250 * e, 110, -30)], [40, 36, 30], HAIR, "he shouted", 9, 38, lambda t, k: W.BLUE if t > 0.86 else HAIR); tube(w, [b + P(60 * e, -300, -30), b + P(170 * e, -340, -120), b + P(190 * e, -420, -150)], [46, 42, 34], HAIR, "he shouted", 9, 38, lambda t, k: W.BLUE if t > 0.86 else HAIR)
    for n in range(9):                                                        # and it took seventeen thousand nine hundred and thirteen cows
        a = math.radians(198 + 18 * n); c = P(math.cos(a) * (760 + 60 * (n % 2)), -770, math.sin(a) * 760); beast(w, c, UP, W.unit(P(math.sin(a) * (1 if n < 5 else -1), 0, -math.cos(a) * (1 if n < 5 else -1))), FIELD if n % 2 else HAIR, 1.15, part="it took seventeen thousand nine hundred and thirteen cows"); q = c + P(math.cos(a), 0, math.sin(a)) * 90; tube(w, [q, q + UP * 74], [30, 36], W.BLUE, "they had to get him some milk", 8, 34)
    for r in range(3, 12): R = 94 * r; k = round(math.tau * R / 94); [fill(w, P(math.cos(a) * R, -806 + 12 * math.sin(3 * a + r), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (88, 15, 88), W.BLUE if (r * 2 + i) % 9 == 0 else FIELD, "it was in a field", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -806, math.sin(a) * R)) < 1110]
    for n in range(4): c = P(560 + 110 * (n % 2), -700 + 160 * (n // 2), -380 + 60 * n); [tube(w, [c - X * 70, c, c + X * 70], [58, 72, 58], FIELD, "she had sixteen big barrels of it", 11, 36, lambda t, k: W.BLUE if t < 0.12 or t > 0.88 else FIELD)]
    man(w, P(740, -780, -420), UP, P(-0.7, 0.3, -0.6), HAIR, 1.9, ((0.9, 1.9), (0.9, 1.7)), 0.2, hat=FIELD, part="his dad said what a big throat you have got")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he shouted", "his dad said what a big throat you have got", "they had to get him some milk", "it took seventeen thousand nine hundred and thirteen cows", "she had sixteen big barrels of it", "he came out of her ear")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "ear": eye([0, 80, -1980], [0, -30, 0], 76),
    "baby": eye([-480, 60, -1500], [-60, -80, -200], 66),
    "cows": eye([420, -420, -1650], [60, -220, 0], 74),
}
PARTS = {"nucleus": "Cattle", "membrane": "Grapes", "cytoplasm": ("Drop", "even"), "sky": "Poplars"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 3), ("Bee", "Mass", 3))]
HIVES = []
