"""Ten more please, dear. The man is coming on Friday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theypaidforsnakesandeverybodygrewsomesnakes"
SEED = 4128
NAME = "And Then They Opened All the Baskets and Went Home"
DESCRIPTION = "It is a basket and it is full of snakes, and they are the bitey sort, and there are hundreds of baskets. And there were too many snakes in the town. And a man in a big hat said, I will give you a penny for every snake, a dead one. And everybody brought him snakes. And he was very pleased, and he wrote it in a book, and he had a chart, and the chart went up. And they kept on coming, and there were more, and more. And he said, that is funny, I can still see a lot of snakes. And he went for a walk, and he looked over a wall, and there was a lady, and she had got a snake farm. And she had them in rows, and she gave them milk, and they had got names. And everybody was doing it. And he was so cross, and he said, no more pennies, I have finished. And so all the people said, oh, well then. And they had all these snakes and they were not worth anything. And they opened the lids. And now there were three times as many as when he started. And a snake went in his hat. And my teacher says that it is what happens when you give people a sticker."
SUBJECT = "Cobra effect, perverse incentive, bounty on cobras in colonial Delhi, snake farming"
ORIGIN = {
    "maker": "the snake, it was only worth a penny",
    "today": "hiss, clink, hiss, clink, clink, oh, HISS",
    "needs": "a man who asks first",
}
BASKET, SNAKE, COIN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the big basket, the lid has come off, the core is what was in it, and that is the snake, it is going home
    PB = "that is the basket and somebody has opened it"; FY = -800
    for r in range(8):
        y = -690 + 78 * r; R = 520 + 78 * math.sin(math.pi * (r + 0.7) / 8.4); R = max(R, math.sqrt(max(0, 512 ** 2 - y * y)) + 20); k = 34
        for n in range(k):
            b = math.tau * (n + 0.5 * (r % 2)) / k; e_ = P(math.cos(b), 0, math.sin(b)); q = e_ * (R + (16 if (n + r) % 2 else -10)) + UP * y
            if 508 < np.linalg.norm(q) < 1090: fill(w, q, e_, UP, (math.tau * R / k * 0.9, 16, 73), W.BLUE if r == 7 and n % 2 else BASKET if (n + r) % 2 else COIN if r == 4 else BASKET, PB, 446, 1130)
    PS = "that is the snake and it has got a name"; pts = []; rad = []
    for i in range(27): t = i / 26; a = math.radians(-60 + 330 * min(1, t * 1.25)); R = 660 if t < 0.8 else 660 - 1500 * (t - 0.8); pts.append(P(math.cos(a) * R, -40 + 780 * t ** 1.15, math.sin(a) * R * (1 if t < 0.8 else 1))); rad.append(28 + 46 * min(1, t * 3))
    pts = [p for p in pts]; tube(w, pts, rad, SNAKE, PS, 8, 78, lambda t, k: W.BLUE if k % 8 == 0 else COIN if int(t * 40) % 5 == 0 else SNAKE, th=13)
    hc = P(0, 860, -330); [fill(w, hc + P((c_ - 3) * 74, (r - 2) * 74 - 30, 40 + 8 * (c_ - 3) ** 2), W.unit(P((c_ - 3) * 0.22, 0, -1)), UP, (69, 14, 69), W.BLUE if (abs(c_ - 3) == 1 and r == 3) else COIN if abs(c_ - 3) == 2 and r in (2, 3) else SNAKE, "and that is its hood and that means go away", 446, 1130) for c_ in range(7) for r in range(5) if (c_ - 3) ** 2 / 9.5 + (r - 2.2) ** 2 / 6.5 < 1.02 and np.linalg.norm(hc + P((c_ - 3) * 74, (r - 2) * 74 - 30, 40)) < 1080]
    h = hc + P(0, 60, -70); ball(h, P(62, 52, 72), SNAKE, PS, 22, 13); [fill(w, h + P(e * 40, 26, -72), W.unit(P(e * 0.4, 0.3, -1)), UP, (28, 12, 32), W.BLUE, PS, 446, 1130) for e in (-1, 1)]; [fill(w, h + P(0, -24 - 8 * g, -92 - 34 * g), UP, Z, (12, 11, 32), COIN, PS, 446, 1130) for g in range(3)]
    # that is the man with the big hat, he has a chart, that is the lady with the farm, and those are the little baskets
    PM = "that is the man and he is still counting them"; c = P(-420, FY + 14, -660); f = W.unit(P(0.7, 0, -0.6)); man(w, c, UP, f, COIN, 1.9, ((0.8, 1.5), (0.6, 0.8)), 0.0, part=PM); hd(c + UP * 372, 52, f, W.BLUE, BASKET, PM, False); [fill(w, c + UP * (424 + 30 * g), UP, X, (190 if g == 0 else 96, 16 if g == 0 else 34, 190 if g == 0 else 96), COIN if g else W.BLUE, PM, 446, 1130) for g in range(2)]
    for i in range(5): [fill(w, P(-700 + 62 * i, FY + 60 + 58 * m, -420), W.unit(P(0.4, 0, -1)), UP, (54, 14, 53), SNAKE if m < i else W.BLUE, "and that is his chart and it goes up", 446, 1130) for m in range(i + 1)]
    PL = "that is the lady and she has got a snake farm"; c = P(300, FY + 14, -730); f = W.unit(P(-0.5, 0, -0.8)); man(w, c, UP, f, BASKET, 1.8, ((0.8, 1.0), (0.7, 2.4)), 0.0, part=PL); hd(c + UP * 353, 50, f, W.BLUE, SNAKE, PL, True)
    PK = "those are the little baskets and she gives them milk"
    for (i, (x, z)) in enumerate(((-120, -790), (80, -800), (500, -620), (640, -470), (-620, -170), (760, -240), (780, 40), (-770, 90))):
        c = P(x, FY + 20, z); [fill(w, c + P(math.cos(b) * R, 34 + 58 * m, math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), UP, (R * 0.86, 12, 53), W.BLUE if n == 0 and m else BASKET if (n + m) % 2 else COIN, PK, 446, 1130) for (m, R) in ((0, 58), (1, 68)) for n in range(7) for b in [math.tau * n / 7]]; tube(w, [c + P(0, 120, 0), c + P(20 * (-1) ** i, 200, 0), c + P(-14 * (-1) ** i, 280, 0), c + P(26 * (-1) ** i, 340, -20)], [22, 20, 19, 21], SNAKE, PK, 5, 48, lambda t, k: SNAKE, th=11)

    for i in range(23):
        for j_ in range(23):
            x, z = (i - 11) * 90, (j_ - 11) * 90; q = P(x, FY - 6, z); r_ = math.hypot(x, z)
            if np.linalg.norm(q) < 1102: fill(w, q, UP, Z, (85, 13, 85), W.BLUE if (3 * i + 5 * j_) % 19 == 0 else SNAKE if abs(x - 200 * math.sin(z / 170)) < 50 else COIN if (i + j_) % 2 else BASKET, "that is the street and there is one going down it", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the man and he is still counting them", "that is the lady and she has got a snake farm", "that is the snake and it has got a name")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "basket": eye([-60, 200, -1950], [0, 110, 0], 92),
    "chart": eye([-300, -250, -1950], [-380, -560, -600], 46),
    "hood": eye([300, 950, -1600], [0, 830, -250], 42),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Birdcages", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Swift", "Space", 2))]
HIVES = []
