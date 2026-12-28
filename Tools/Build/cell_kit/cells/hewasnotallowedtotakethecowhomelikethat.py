"""Evening, all. Is this your cow, sir? Is it? Are you sure?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hewasnotallowedtotakethecowhomelikethat"
SEED = 4172
NAME = "The Cow Knew the Way and So the Cow Took Him"
DESCRIPTION = "It is a lane and it is late, and there is a man, and there is a cow, and one of them is walking straight. And there is a law from Queen Victoria, and it says that you must not be drunk when you are in charge of a cow. And it is a horse as well, and it is a steam engine, and it is a gun if it is loaded. And you can go to prison for a month. And he had only gone in for one. And he had tied her to the railing, and she had eaten the flowers in the window box, and somebody had put a hat on her. And he came out and he undid the wrong knot, and he undid it again. And he said, come on, Daisy. And her name is Margaret. And they went down the lane, and he went from one side to the other side, and she went down the middle. And there was a policeman with a bicycle. And he said, who is in charge of this cow? And they all thought about it. And the cow looked at him. And he wrote in his book, the cow is in charge. And you are allowed to be a sober cow in charge of a man. And so he went home on his bicycle. And she opened the gate with her nose. And she put him in the hay. And she shut it. And in the morning he had got such a headache, and she wanted to be milked."
SUBJECT = "Licensing Act 1872, drunk in charge of a cow, horse, carriage or steam engine"
ORIGIN = {
    "maker": "the moon behind the cow, no, it is in the cow",
    "today": "moo, hic, evening all, moo, scribble, clop",
    "needs": "a hat that fits a cow",
}
LANE, COW, MAN_ = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the cow, she is as big as a barn, she is walking straight, the core is in the middle of her, and that is her bell
    FY = -800; PC = "that is the cow and her name is Margaret"
    for g in range(13):
        x = (g - 6) * 92; Ry = 560 + 34 * math.sin(math.pi * g / 12) if 1 < g < 11 else (330, 480, 0, 0, 0, 0, 0, 0, 0, 0, 0, 480, 340)[g]; n = 34 if Ry > 500 else 26
        for i in range(n):
            a = math.tau * i / n; q = P(x * 1.12, math.sin(a) * Ry * 0.94 + 60, math.cos(a) * Ry * 0.92)
            if (math.cos(a) < -0.42 and abs(x) < 430) or not 508 < np.linalg.norm(q) < 1085: continue
            patch = math.sin(0.011 * x * 1.1 + 2.1 * a) + math.sin(0.007 * x - 3 * a + 1) > 0.75; fill(w, q, W.unit(P(0.0 if 1 < g < 11 else (x / 700), math.sin(a), math.cos(a))), X, (math.tau * Ry / n * 0.88, 14, 95), W.BLUE if patch else COW, PC, 446, 1130)
    PF = "that is her face and she is looking at him"; [fill(w, P(e * 660, math.sin(a) * R_ * 0.94 + 60, math.cos(a) * R_ * 0.92), X, P(0, math.sin(a), math.cos(a)), (math.tau * R_ / n * 0.88, 14, 88), W.BLUE if (i + n) % 7 == 0 else COW, PC, 446, 1130) for e in (-1, 1) for (R_, n) in ((60, 4), (150, 10), (240, 16)) for i in range(n) for a in [math.tau * i / n]]
    h = P(-850, 360, -170)
    ball(h, P(190, 170, 160), COW, PF, 42, 14); [fill(w, h + P(-20, -215 - 62 * g, -70), W.unit(P(-0.6, 0.2, -0.8)), UP, (190 - 12 * g, 120, 58), W.BLUE if g else COW, PF, 446, 1130) for g in range(2)]; [fill(w, h + P(e * 78, 46, -168), W.unit(P(-0.3 * e, 0.1, -1)), UP, (58, 16, 60), W.BLUE, PF, 446, 1130) for e in (-1, 1)]; [fill(w, h + P(e * (130 + 26 * g), 160 + 46 * g, 0), Z, W.unit(P(0.5 * e, 1, 0)), (44 - 9 * g, 44 - 9 * g, 48), LANE, PF, 446, 1130) for e in (-1, 1) for g in range(3)]; [fill(w, h + P(e * 250, 70, 0), W.unit(P(-0.4 * e, 1, 0)), X, (84, 16, 120), COW, PF, 446, 1130) for e in (-1, 1)]
    [fill(w, h + UP * (196 + 26 * g) + X * 0, UP, X, (190 - 74 * min(g, 1), 24, 190 - 74 * min(g, 1)), MAN_, "and somebody put a hat on her", 446, 1130) for g in range(3)]
    for (x, z, s_) in ((-520, -260, -40), (520, -260, 60), (-520, 260, 60), (520, 260, -40)): tube(w, [P(x, -390, z), P(x + s_, -560, z), P(x + 0.4 * s_, -770, z)], [96, 76, 70], COW, "and those are her legs", 9, 84, lambda t, k: LANE if t > 0.8 else W.BLUE if t < 0.3 and k % 3 == 0 else COW, th=14)
    [fill(w, P(820 + 20 * math.sin(g), 380 - 76 * g, 30 * math.sin(1.3 * g)), Z, W.unit(P(0.2 * math.cos(g), -1, 0)), (30, 30, 72), W.BLUE if g % 3 == 2 else COW, "and that is her tail", 446, 1130) for g in range(9)]; ball(P(820, -330, 0), P(46, 66, 46), MAN_, "and that is her tail", 22, 12)
    # that is the man, he is holding on to the rope, that is the policeman with the bicycle, and that is the pub
    PM = "that is the man and he is going from side to side"; c = P(-260, FY + 14, -720); f = W.unit(P(-0.9, 0, -0.3)); up = W.unit(P(0.32, 1, 0.1)); man(w, c, up, f, MAN_, 1.9, ((0.9, 2.2), (0.7, 1.0)), 0.6, part=PM); hd(c + up * 372, 52, f, W.BLUE, LANE, PM, False)
    r0, r1 = c + up * 300 + f * 160, h + P(-60, -190, -60); [fill(w, r0 + (r1 - r0) * (g + 0.5) / 12 - UP * 60 * math.sin(math.pi * (g + 0.5) / 12), Z, W.unit(r1 - r0), (14, 14, np.linalg.norm(r1 - r0) / 12 * 0.86), W.BLUE, "that is the string and it is undone", 446, 1130) for g in range(12)]
    PP = "that is the policeman and he is writing that the cow is in charge"; c = P(250, FY + 14, -740); f = W.unit(P(-0.9, 0, -0.4)); man(w, c, UP, f, LANE, 1.8, ((0.9, 1.3), (0.7, 1.2)), 0.0, part=PP); hd(c + UP * 352, 50, f, W.BLUE, LANE, PP, False); [fill(w, c + UP * (400 + 34 * g), UP, f, (108 - 26 * g, 32, 108 - 26 * g), LANE if g != 1 else W.BLUE, PP, 446, 1130) for g in range(3)]
    PY = "and that is his bicycle"
    for x in (430, 620): [fill(w, P(x + math.cos(b) * 84, FY + 104 + math.sin(b) * 84, -620), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (18, 16, 46), W.BLUE if n % 4 == 0 else LANE, PY, 446, 1130) for n in range(11) for b in [math.tau * n / 11]]
    for (p, q) in (((430, 104), (500, 220)), ((500, 220), (600, 220)), ((500, 220), (540, 104)), ((540, 104), (620, 104))): p, q = P(p[0], FY + p[1], -620), P(q[0], FY + q[1], -620); fill(w, (p + q) / 2, Z, W.unit(q - p), (17, 17, np.linalg.norm(q - p) * 0.8), MAN_, PY, 446, 1130)

    floors.lay(w, "herringbone", FY - 6, "planks", MAN_, LANE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the string and it is undone", "that is the policeman and he is writing that the cow is in charge", "and that is his bicycle", "that is the man and he is going from side to side", "and somebody put a hat on her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cow": eye([-60, 160, -1950], [0, 0, 0], 92),
    "evening": eye([-60, -200, -1950], [0, -600, -700], 52),
    "face": eye([-1000, 500, -1700], [-820, 330, -60], 40),
}
PARTS = {"nucleus": "Lightship", "membrane": "Kites", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lacewing", "Space", 5), ("Mantid", "Mass", 4), ("Shieldbug", "Charge", 4), ("Panorpa", "Time", 4), ("MoleCricket", "Charge", 4))]
HIVES = []
