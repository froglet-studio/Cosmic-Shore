"""It is a singer and she can not sing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shedidnotknowthatshehad"
SEED = 3521
NAME = "She Could Not Sing and They Threw Their Diamonds at Her"
DESCRIPTION = "She had very nice feet, and somebody had drawn one of them on the wall. And she sold milk, and people used to paint her. And she could not sing. She could do it loud, but it was not a tune, and it used to make people go outside. And there was a man, and he had a long black beard and long fingers, and he played the piano, and he had looked in her mouth. And he said that it was like a church in there. And she used to get headaches. And he said, look at my eyes. And her headache went. And then a long time after that there was a lady, and she was the best singer in the world, and people threw their diamonds at her, and she stood there and she did not move. And it was her. And she did not know. And he used to be up in a box, and he would look at her, and he had a stick. And one night he was not very well. And he was sitting there, and he was looking at her, and he was dead. And the band started. And she said, what do you want me to sing. And they said, go on. And so she did. And it was dreadful. And they all went boo. And she said, I do not know who all of you are."
SUBJECT = "Trilby by George du Maurier, 1894: Trilby O'Ferrall the tone deaf artist's model, turned into La Svengali by the hypnotist Svengali, losing her voice when he dies in his theatre box."
ORIGIN = {
    "maker": "a man with long fingers and a piano",
    "today": "he is up in the box and he has not moved",
    "needs": "a tune",
}
HIM, HOUSE, HER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for arm in range(2):                                                      # look at my eyes
        for i in range(74):
            t = i / 73; a = math.tau * (arm / 2 + 1.3 * t); R = 450 + 480 * t; p = P(math.cos(a) * R, math.sin(a) * R, -150 + 60 * t)
            wd = 60 + 46 * t; fill(w, p, P(-0.25 * math.cos(a), -0.25 * math.sin(a), -1), P(-math.sin(a) + 0.3 * math.cos(a), math.cos(a) + 0.3 * math.sin(a), 0), (wd, 20, 58 + 32 * t), W.BLUE if i % 6 == 0 else HIM if arm else HER, "look at my eyes", 446, 1130) if np.linalg.norm(p) < 1130 else None
    for e in (-1, 1):                                                         # he had long fingers
        c = P(e * 760, -150, -480); disc(c, P(-e * 0.5, 0, -1), 118, HIM, "he had long fingers", 46, 34, lambda t: HIM)
        for q in range(4): r0 = c + P(e * (74 - 52 * q), 104 - 6 * abs(q - 1.5), 0); tube(w, [r0, r0 + P(-e * (20 + 24 * q), 130, -50), r0 + P(-e * (70 + 34 * q), 250 - 14 * abs(q - 1.5), -20)], [32, 28, 17], HIM, "he had long fingers", 8, 38, lambda t, k: W.BLUE if t > 0.88 else HIM)
        tube(w, [c + P(-e * 100, -30, 0), c + P(-e * 190, 10, -40), c + P(-e * 220, 90, -50)], [34, 30, 18], HIM, "he had long fingers", 8, 36, lambda t, k: W.BLUE if t > 0.86 else HIM); tube(w, [c + P(0, -110, 10), c + P(e * 70, -300, 60), c + P(e * 160, -520, 140)], [74, 96, 110], HIM, "he had long fingers", 13, 50, lambda t, k: W.BLUE if t < 0.18 else HOUSE if 0.18 < t < 0.3 else HIM)
    for e in (-1, 1):                                                         # and he used to be up in a box
        for i in range(8):
            for v in range(11):
                x = e * (760 + 48 * i); p = P(x, 640 - 118 * v, -40 + 60 * math.sin(i * 1.7) + 24 * i)
                if 560 < np.linalg.norm(p) < 1130 and i < 7: fill(w, p, P(-0.7 * math.cos(i * 1.7) * e, 0, -1), UP, (56, 18, 110), W.BLUE if (i * 3 + v) % 13 == 0 else HOUSE, "he used to be up in a box", 446, 1130)
    for i in range(21): x = -900 + 90 * i; y = 760 - 130 * abs(math.sin(i * math.pi / 5)) + 0; [fill(w, P(x, y + 80 * v - 0.00016 * x * x, -260 + 40 * v), P(0, 0.2, -1), X, (74, 20, 84), W.BLUE if v == 0 else HOUSE if (i + v) % 4 else HIM, "he used to be up in a box", 446, 1130) for v in range(3) if np.linalg.norm(P(x, y + 80 * v, -260)) < 1130]
    s0 = P(0, -830, -560)                                                     # and she stood there and she did not move
    man(w, s0, UP, P(0, 0.15, -1), HER, 2.3, ((0.5, 0.3), (0.5, 0.3)), 0.0, part="she did not move"); hd(s0 + UP * 440, 64, P(0, 0.1, -1), HER, HOUSE, "she did not move", 1.7)
    [fill(w, s0 + UP * (250 - 50 * m) + P(math.cos(q) * (58 + 34 * m), 0, math.sin(q) * (58 + 34 * m)), P(math.cos(q), 0.5, math.sin(q)), UP, ((58 + 34 * m) * 0.5, 13, 56), W.BLUE if m == 4 or (z + m) % 5 == 0 else HER, "she did not move", 446, 1130) for m in range(5) for z in range(12) for q in [math.tau * z / 12]]
    for n in range(22): a = math.radians(196 + 148 * ((n * 0.618) % 1)); r = 600 + 330 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, math.sin(a) * r * 0.9 - 30, -520 + 60 * math.sin(n * 2)); (fill(w, p, P(math.sin(n), 0.3, -1), P(math.cos(n * 2), 1, 0), (42, 34, 58), W.BLUE if n % 3 else HER, "people threw their diamonds at her", 446, 1130) if np.linalg.norm(p) < 1120 and abs(p[0]) > 170 else None)
    for r in range(5):                                                        # and they all went boo
        for i in range(17):
            x = (-760 + 95 * i); p = P(x + 40 * (r % 2), -900 - 0 * r, -470 + 96 * r)
            fill(w, p, UP, X, (88, 16, 88), W.BLUE if (i + r) % 6 == 0 else HOUSE if r % 2 else HER, "the band started", 446, 1130) if np.linalg.norm(p) < 1120 else None
    for n in range(8): x = (-640 + 180 * n) if n < 4 else (-640 + 180 * n + 0); (man(w, P(x, -880, -500 - 40 * (n % 2)), UP, W.unit(P(-x * 0.001, 0.4, 0.8)), HOUSE if n % 2 else HER, 1.45, ((1.0, 2.4), (0.8, 1.8)), 0.1, part="they all went boo") if abs(x) > 240 and np.linalg.norm(P(x, -880, -500)) < 1160 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she did not move", "he had long fingers", "they all went boo", "people threw their diamonds at her")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "eyes": eye([0, 60, -2000], [0, -20, 0], 76),
    "hands": eye([-900, 260, -1500], [-160, -40, -120], 70),
    "singer": eye([260, -420, -1650], [0, -200, 0], 74),
}
PARTS = {"nucleus": "Lastoneleft", "membrane": "Score", "cytoplasm": ("Note", "streams"), "sky": "Curtainup"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carnotaurus", "Mass", 2), ("Opisthocomus", "Charge", 4), ("Lyrebird", "Time", 4), ("Cacatua", "Space", 4), ("Toucan", "Charge", 4))]
HIVES = []
