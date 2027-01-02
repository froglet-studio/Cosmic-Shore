"""Seventy-nine, eighty, eighty-one. Hang on. Count again.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "eightyofthemwenttowarandeightyonecameback"
SEED = 4135
NAME = "They Guarded a Hill and They Had Wine and a Pipe"
DESCRIPTION = "It is an army and it is coming home down a mountain, and it is all of the army there is, and there are eighty of them. And it is a very little country, you can walk across it before lunch. And there was a war, and they had to help somebody, because they had promised. And so the prince said, off you go, and please do not shoot anybody. And they went to the top of a mountain where it was snowing, and they had to look after a road. And nobody came. And they sat there for six weeks, and they had a pipe, and they shared a blanket. And it was over. And they marched home, and all of the mummies were out, and the band was playing, and somebody counted. And there were eighty-one. And they had made a friend. And nobody knows who he was, some people say that he was from Italy, and he was a soldier too, and he was lonely, and they said, come and have some soup. And he only wanted a job. And the prince said, well, that is the best that a war has ever gone. And he said, we will not have an army any more. And they have not. And the last soldier lived until he was ninety-five, and he did not like loud bangs."
SUBJECT = "Liechtenstein army 1866, Austro-Prussian War, Stelvio Pass, eighty men returned with eighty-one"
ORIGIN = {
    "maker": "the friend, he is number eighty-one, he likes soup",
    "today": "tramp, tramp, tramp, toot, tramp, hello",
    "needs": "another blanket, there is one more",
}
SOLDIER, FRIEND, SNOW = W.TEAMS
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
    # that is the road down the mountain, it goes round and round, the core is the mountain, and those are all of them
    PR = "that is the road and it comes down from the snow"; FY = -800; N = 74
    def at(s): a = math.radians(-60 - 610 * s); y = 600 - 1330 * s; R = max(655 + 150 * s, 655); return a, y, R
    for i in range(N):
        a, y, R = at(i / (N - 1)); e_ = P(math.cos(a), 0, math.sin(a)); t_ = P(math.sin(a), 0, -math.cos(a)); q = e_ * R + UP * y
        if y > -775: fill(w, q, UP, t_, (118, 18, math.radians(610) * R / N * 0.9), W.BLUE if i % 6 == 0 or y > 480 else SNOW if y > 60 or i % 3 else FRIEND, PR, 446, 1130); fill(w, q - UP * 58 + e_ * 16, W.unit(e_ - UP * 0.3), UP, (math.radians(610) * R / N * 0.86, 16, 72), SNOW if i % 4 else W.BLUE, PR, 446, 1130)
    PM = "those are the soldiers and there are eighty of them"
    for i in range(81):
        s = 0.03 + 0.93 * i / 80; a, y, R = at(s); e_ = P(math.cos(a), 0, math.sin(a)); t_ = P(math.sin(a), 0, -math.cos(a)); q = e_ * (R + (24 if i % 2 else -24)) + UP * (y + 14); me = i == 74; C = FRIEND if me else SOLDIER; k = 1.35 if me else 1.0; nm = "that is the friend and nobody knows his name" if me else PM
        [fill(w, q + UP * 24 * k + t_ * e * 13 * k, e_, W.unit(UP + t_ * e * 0.5), (16 * k, 16 * k, 44 * k), C, nm, 446, 1130) for e in (-1, 1)]; fill(w, q + UP * 76 * k, t_, UP, (42 * k, 26 * k, 50 * k), C, nm, 446, 1130); fill(w, q + UP * 122 * k, t_, UP, (27 * k, 27 * k, 30 * k), W.BLUE, nm, 446, 1130); fill(w, q + UP * 148 * k, UP, t_, (40 * k, 15 * k, 40 * k), C if i % 5 else FRIEND, nm, 446, 1130)
        if me: fill(w, q + UP * 90 * k + e_ * 50, UP, t_, (48, 22, 48), W.BLUE, nm, 446, 1130)
    # those are the mummies, that is the prince, he is counting, he has counted twice, and that is the band
    PP = "that is the prince and he has counted them twice"; c = P(-130, FY + 14, -700); c = P(-90, FY + 14, -560); f = W.unit(P(0.3, 0, -1)); man(w, c, UP, f, FRIEND, 1.5, ((0.8, 2.3), (0.6, 0.8)), 0.0, part=PP); hd(c + UP * 294, 42, W.unit(f + UP * 0.4), W.BLUE, SOLDIER, PP, False); [fill(w, c + UP * 342 + P(math.cos(b) * 34, 8 * (n % 2), math.sin(b) * 34), P(math.cos(b), 0, math.sin(b)), UP, (32, 12, 44), FRIEND, PP, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    PB = "and that is the band and he has got the drum"; c = P(230, FY + 14, -520); f = W.unit(P(-0.3, 0, -1)); man(w, c, UP, f, SNOW, 1.4, ((0.9, 1.3), (0.9, 1.6)), 0.2, part=PB); hd(c + UP * 274, 39, f, W.BLUE, FRIEND, PB, False); [fill(w, c + f * 120 + UP * 130 + (UP * math.cos(b) + np.cross(UP, f) * math.sin(b)) * 78, UP * math.cos(b) + np.cross(UP, f) * math.sin(b), f, (62, 13, 84), W.BLUE if n % 3 == 0 else FRIEND, PB, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    for i in range(20): a = i * W.GOLDEN; r = 540 * math.sqrt((i * 0.7549) % 1); q = P(math.cos(a) * r, 700 + 290 * ((i * 0.5698) % 1), math.sin(a) * r); fill(w, q, W.unit(P(math.sin(i), 1, 0)), X, (30, 12, 30), W.BLUE, "and that is the snow and it was very cold up there", 446, 1130) if np.linalg.norm(q) < 1080 else None

    floors.lay(w, "plots", FY - 6, "that is the country and you can walk across it before lunch", SOLDIER, FRIEND)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the friend and nobody knows his name", "that is the prince and he has counted them twice", "those are the soldiers and there are eighty of them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mountain": eye([-60, 200, -1950], [0, 60, 0], 92),
    "friend": eye([200, -200, -1950], [100, -560, -640], 48),
    "top": eye([-900, 1000, -1450], [0, 420, 0], 56),
}
PARTS = {"nucleus": "Campfires", "membrane": "Tracery", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Tiger", "Mass", 2), ("Stag", "Time", 2), ("Kudu", "Charge", 2), ("Stegosaur", "Charge", 2))]
HIVES = []
