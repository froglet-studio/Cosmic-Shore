"""He slept in it with eleven other people.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twelveofthemgotinitforabet"
SEED = 3853
NAME = "It Was Ten Feet Wide and They Could All Get In It"
DESCRIPTION = "It is a bed and there are twelve people in it. It is the Great Bed of Ware. It was made in about 1590, for a pub. It was on the road out of London, and everybody stopped there the first night, and there were a lot of pubs. So one of them had a very big bed made. It is nearly eleven feet long and it is nearly eleven feet wide. And it has got a roof on, and it has got lions on it, and it has got swans, and it has got two men with no clothes on and they were painted. And they said that you could sleep in it with your friends. And there were twenty six butchers and their wives who all got in it for a bet, that was in 1689. They went in one up and one down. And everybody who slept in it cut their name on it, or they put a blob of wax with their ring. And it is covered in them. And Shakespeare put it in one of his plays, as a joke, it was about a big lie. He said it was as big as the bed of Ware. And it went from one pub to another pub, for three hundred years. And you had to have a drink first out of a horn. And then it was in a garden, and it was threepence. And now it is in a museum in London and nobody is allowed in it at all. They have made it, though. It has got twelve pillows, or it looks like it."
SUBJECT = "great bed of ware, elizabethan oak four-poster that sleeps many, inn at ware hertfordshire, twelfth night"
ORIGIN = {
    "maker": "a pub on the road out of London that wanted people to stop there",
    "today": "there are twelve of them in it and one of them has got cold feet",
    "needs": "another blanket",
}
WOOD, BLANKET, SLEEPERS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it has got a roof on it, and there are lions up there and there are swans
    for i in range(15):
        for r in range(9):
            x, z = -588 + 84 * i, -340 + 84 * r; q = P(x, 560 + 26 * ((i + r) % 2), z); fill(w, q, UP, X, (78, 14, 78), W.BLUE if (i + r) % 6 == 0 else WOOD if (i + r) % 2 else BLANKET, "it had a roof on it", 446, 1130)
    for e in (-1, 1):
        for i in range(16): fill(w, P(-600 + 80 * i, 620 + 14 * (i % 2), -390 if e < 0 else 390), P(0, 0, e), X, (72, 14, 75), W.BLUE if i % 3 == 1 else WOOD, "it had a roof on it", 446, 1130); fill(w, P(-600 + 80 * i, 548 - 18 * (i % 2), -396 if e < 0 else 396), P(0, 0, e), UP, (52, 13, 54), SLEEPERS, "it had a roof on it", 446, 1130)
        for i in range(9): fill(w, P(e * 650, 620 + 14 * (i % 2), -320 + 80 * i), P(e, 0, 0), Z, (72, 14, 75), W.BLUE if i % 3 == 1 else WOOD, "it had a roof on it", 446, 1130)
    for e in (-1, 1): beast(w, P(e * 400, 664, -330), UP, P(-e, 0, 0), SLEEPERS, 1.5, legs=52, neck=(34, 46), ears=10, nose=30, tail=((-30, 30), (-10, 66)), trim=W.BLUE, part="it had lions on it")
    ball(P(0, 712, -340), P(76, 46, 40), W.BLUE, "it had swans", 26, 11); tube(w, [P(50, 720, -340), P(96, 770, -340), P(70, 830, -340), P(20, 836, -340), P(-14, 806, -340)], [19, 16, 14, 13, 11], W.BLUE, "it had swans", 5, 30)
    # these are the posts, and everybody cut their name on it
    for ex in (-1, 1):
        for ez in (-1, 1):
            c = P(ex * 600, 0, ez * 350)
            for r in range(17):
                y = -540 + 64 * r; R = 46 + (34 * math.sin(math.pi * (r - 4) / 5) if 4 <= r <= 9 else 0) + (22 if r in (0, 1, 2, 3, 16) else 0)
                for n in range(9): a = math.tau * (n + 0.5 * (r % 2)) / 9; fill(w, c + P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 9 * 0.92, 13, 59), W.BLUE if (n * 5 + r * 3) % 8 == 0 else WOOD, "they cut their name on it", 446, 1130)
    for i in range(13):
        for r in range(9): x = -540 + 90 * i; y = -460 + 88 * r; q = P(x, y, 470); ar = math.hypot((x % 540) - 270, y - 60) ; (fill(w, q, -Z, UP, (84, 14, 82), W.BLUE if 150 < ar < 210 else SLEEPERS if ar <= 150 else WOOD, "two men with no clothes on were painted", 446, 1130) if y < 330 and np.linalg.norm(q) > 480 else None)
    # it was ten feet wide and there were twelve of them, one up and one down
    BY = -560
    for i in range(12):
        x = -506 + 92 * i; up_ = i % 2 == 0; C = SLEEPERS; z = 170 if up_ else -470
        hz = -430 if not up_ else -330
        c = P(x, BY + 74, -500 if not up_ else -330)
        if up_: ball(P(x, BY + 60, -500), P(36, 30, 30), W.BLUE, "there were twelve of them", 23, 11); hd(P(x, BY + 84, -470), 36, W.unit(P(0.1 * (i - 6), 0.9, -0.7)), W.BLUE, SLEEPERS, "there were twelve of them", i % 4 == 0); [fill(w, P(x, BY + 118 + 20 * m, -452 + 12 * m), W.unit(P(0, 0.7, -0.7)), X, (30, 17, 44 - 12 * m), BLANKET if i % 4 else SLEEPERS, "there were twelve of them", 446, 1130) for m in range(3)]
        else: [fill(w, P(x + e * 21, BY + 74 + 14 * m, -520), W.unit(P(0.1 * e, 0.1, -1)), UP, (30 - 4 * m, 26, 26), SLEEPERS, "that is somebody's feet", 446, 1130) for e in (-1, 1) for m in range(3)]; [fill(w, P(x + e * 21 + (k_ - 1) * 10, BY + 124, -522), -Z, UP, (9, 14, 13), W.BLUE, "that is somebody's feet", 446, 1130) for e in (-1, 1) for k_ in range(3)]
    for r in range(10):
        for i in range(24):
            x = -529 + 46 * i; z = -400 + 82 * r; hump = 40 * abs(math.cos(math.pi * (x + 506) / 92)) ; q = P(x, BY + 40 + hump, z); (fill(w, q, W.unit(P(0.5 * math.sin(math.tau * (x + 506) / 92), 1, 0)), Z, (43, 9, 77), W.BLUE if (r + i // 2) % 5 == 0 else BLANKET if (i // 2 + r) % 2 else SLEEPERS, "they all got in it for a bet", 446, 1130) if np.linalg.norm(q) > 455 else None)
    for r in range(3):
        for i in range(14): q = P(-552 + 85 * i, BY - 8 - 62 * r, -560); fill(w, q, -Z, X, (57, 22, 79), W.BLUE if (i + r) % 4 == 0 else WOOD, "it was ten feet wide", 446, 1130)
        for e in (-1, 1): [fill(w, P(e * 640, BY - 8 - 62 * r, -480 + 85 * i), P(e, 0, 0), Z, (57, 22, 79), W.BLUE if (i + r) % 4 == 0 else WOOD, "it was ten feet wide", 446, 1130) for i in range(11)]
    # it is the thirteenth one, and there is a candle
    for r in range(4):
        for i in range(15): q = P(-700 + 100 * i, -800, -720 + 100 * r); (fill(w, q, UP, X, (94, 10, 94), W.BLUE if (i + r) % 5 == 0 else BLANKET, "it was in a pub", 446, 1130) if np.linalg.norm(q) < 1120 else None)
    c = P(-330, -790, -650); f = W.unit(P(0.9, 0, 0.4)); man(w, c, UP, f, SLEEPERS, 1.15, ((1.4, 1.8), (0.4, 0.5)), 0.3, part="is there any room"); hd(c + UP * 226, 33, f, W.BLUE, SLEEPERS, "is there any room", False); [fill(w, c + UP * (250 + 24 * m) - f * 12 * m, W.unit(UP - f * 0.4), f, (54 - 14 * m, 20, 54 - 14 * m), BLANKET, "is there any room", 446, 1130) for m in range(3)]; q = c + UP * 230 + f * 92; rod(q - UP * 20, q + UP * 40, 17, W.BLUE, "is there any room", 28); fill(w, q + UP * 66, -Z, UP, (17, 13, 34), SLEEPERS, "is there any room", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there were twelve of them", "that is somebody's feet", "is there any room", "it had lions on it", "it had swans")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([0, 100, -1950], [0, 0, 0], 64),
    "sleepers": eye([100, -100, -1750], [0, -540, -450], 46),
    "roof": eye([700, 1100, -1450], [0, 560, 0], 46),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Nightjar", "Space", 3), ("Actias", "Charge", 4), ("Bathypterois", "Mass", 4), ("Zeus", "Time", 4), ("SeaAngel", "Mass", 4))]
HIVES = []
