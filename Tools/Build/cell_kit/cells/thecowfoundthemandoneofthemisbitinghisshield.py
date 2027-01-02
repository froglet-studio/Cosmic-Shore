"""Moo. Do not blame me. I was only having a scratch.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thecowfoundthemandoneofthemisbitinghisshield"
SEED = 3995
NAME = "They Were in a Sand Dune and They Looked Ever So Worried"
DESCRIPTION = "It is a sand dune and there are lots of little people looking out of it, and they are all worried. And there was a cow, and she was having a scratch on the sand, and it all fell down. And there was a stone box. And a man looked in, and there were ninety three tiny people looking at him, and he thought that they were elves. And he ran home. And his wife said, you go back there and get them. And they were chess men. And they were made of teeth, they were off a walrus. And the queens have all got a hand on their cheek, like that, like they have left something in the oven. And there are some soldiers, and they are so excited that they are biting their shields. And he sold them for thirty pounds. And there were some missing. And one turned up in a drawer, he had cost five pounds, and he was worth a million."
SUBJECT = "Lewis chessmen, Uig Bay sand dune 1831, walrus ivory, berserker biting shield, queen with hand on cheek"
ORIGIN = {
    "maker": "a cow, she is having a scratch",
    "today": "do not look at me, it just fell down",
    "needs": "somebody to find the other ones, look in the drawers",
}
SAND, QUEEN, SHIELD = W.TEAMS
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
    # that is the queen, the core is her head, and look, she has got her hand on her cheek like that
    PQ = "the queen had got her hand on her cheek like she had left something in the oven"; FY = -800
    for r in range(8):
        y = -440 - 0 * r + (-52 * r); R = (430, 500, 540, 560, 570, 575, 580, 585)[r]; k = round(math.tau * R / 90)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R * 0.8); fill(w, q, W.unit(P(math.cos(a), 0.3 if r == 0 else 0.1, math.sin(a))), UP, (math.tau * R / k * 0.9, 13, 48), W.BLUE if (n + 2 * r) % 8 == 0 else SHIELD if r in (0, 7) else QUEEN, PQ, 446, 1130) if np.linalg.norm(q) > 490 else None
    for r in range(8):
        y = -300 + 92 * r; R = math.sqrt(max(0, 520 ** 2 - (y * 0.96) ** 2)) + 26; k = max(8, round(math.tau * R / 84))
        for n in range(k): a = math.tau * n / k; q = P(math.cos(a) * R, y, math.sin(a) * R); fill(w, q, W.unit(q), W.unit(np.cross(P(-math.sin(a), 0, math.cos(a)), W.unit(q))), (math.tau * R / k * 0.9, 13, 86), W.BLUE if (n + r) % 9 == 0 else QUEEN, PQ, 446, 1130) if math.sin(a) > -0.42 and np.linalg.norm(q) > 482 else None
    for n in range(30): a = math.tau * n / 30; [fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / 30 * 0.92, 22, h), W.BLUE if n % 5 == 0 and m == 0 else SHIELD if m != 1 else QUEEN, PQ, 446, 1130) for (m, (R, y, h)) in enumerate(((440, 400, 74), (452, 486, 80), (464, 584, 100 if n % 3 else 30))) for q in [P(math.cos(a) * R, y, math.sin(a) * R)] if np.linalg.norm(q) > 520 or m]
    for e in (-1, 1): ball(P(e * 150, 70, -500), P(78, 60, 26), W.BLUE, PQ, 28, 13); ball(P(e * 140, 60, -532), P(38, 40, 16), SHIELD, PQ, 20, 12); [fill(w, P(e * (76 + 58 * g), 172 - 14 * g, -494), W.unit(P(0, 0.3, -1)), W.unit(P(e, -0.3, 0)), (24, 22, 56), QUEEN, PQ, 446, 1130) for g in range(3)]
    [fill(w, P(0, 40 - 58 * g, -520), -Z, UP, (34 + 14 * g, 30, 54), QUEEN, PQ, 446, 1130) for g in range(3)]; [fill(w, P((g - 1) * 60, -200 - 16 * abs(g - 1), -500), W.unit(P(0, -0.2, -1)), X, (24, 24, 56), SHIELD, PQ, 446, 1130) for g in range(3)]
    tube(w, [P(560, -720, -200), P(590, -470, -330), P(430, -270, -430)], [92, 80, 56], SHIELD, PQ, 10, 60, lambda t, k: W.BLUE if k % 5 == 0 else SHIELD, th=13); [tube(w, [P(400, -260 + 34 * g, -450), P(330, -190 + 58 * g, -480), P(270, -130 + 66 * g, -500)], [24, 22, 18], QUEEN, PQ, 6, 44, th=12) for g in range(4)]
    # and those are all of the others, they are looking out of the sand, and they are all worried
    PO = "they were all in the sand and they all looked worried"; PB = "he was so excited that he was biting his shield"
    for i in range(24):
        a = math.radians(-200 + 15.4 * i + 4 * math.sin(i * 3)); R = 790 + 90 * math.sin(i * 2.4) if i % 2 else 700 + 40 * math.sin(i); o = P(math.cos(a) * R, FY + 60 - 30 * (i % 3), math.sin(a) * R)
        if np.linalg.norm(o) > 1040 or (abs(o[0]) < 90 and o[2] < 0): continue
        f = W.unit(P(-0.2 * o[0], 0, -500)) if o[2] < 200 else W.unit(P(o[0], 0, o[2])); u = W.unit(UP + P(0.22 * math.sin(i * 5), 0, 0.22 * math.cos(i * 3))); kind = i % 3; C = (QUEEN, SHIELD, QUEEN)[kind]; pt = PB if kind == 1 else PO
        for m in range(3): Rm = 74 - 5 * m; [fill(w, o + u * (30 + 60 * m) + P(math.cos(b), 0, math.sin(b)) * Rm, P(math.cos(b), 0, math.sin(b)), u, (math.tau * Rm / 8 * 0.9, 13, 56), W.BLUE if (n + m) % 7 == 0 else C, pt, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
        h = o + u * 252; ball(h, P(58, 66, 58), W.BLUE, pt, 30, 13); s = np.cross(UP, f); [ball(h + f * 56 + s * e * 24 + UP * 10, P(15, 17, 10), SHIELD, pt, 10, 11) for e in (-1, 1)]
        if kind == 1: disc(o + u * 150 + f * 118, f, 88, SHIELD, pt, 44, 14, lambda t: W.BLUE if t < 0.3 else QUEEN if t > 0.75 else SHIELD); [fill(w, h + UP * (62 + 34 * g), f, UP, (92 - 34 * g, 80 - 30 * g, 32), QUEEN, pt, 446, 1130) for g in range(3)]
        else: [fill(w, h + UP * 78 + P(math.cos(b), 0, math.sin(b)) * 48, P(math.cos(b), 0, math.sin(b)), UP, (32, 13, 54 if n % 2 else 34), SHIELD, pt, 446, 1130) for n in range(8) for b in [math.tau * n / 8]]
    # and that is the cow, it was not her fault, and that is the man, he thinks that they are elves
    PC = "that is the cow and she was only having a scratch"; beast(w, P(-590, FY + 230, -470), W.unit(P(0.12, 1, 0)), W.unit(P(0.9, 0, -0.45)), SAND, 1.75, legs=66, neck=(56, 30), ears=26, nose=46, tail=((-24, 20), (-20, -60)), horns=SHIELD, part=PC)
    c = P(330, FY + 60, -770); f = W.unit(P(-0.7, 0, -0.6)); u = W.unit(UP - f * 0.3); PM = "he thought that they were elves and he ran home"; man(w, c, u, f, SAND, 1.6, ((0.8, 1.9), (0.6, 2.0)), 0.7, part=PM); hd(c + u * 314, 46, f, W.BLUE, SHIELD, PM, False)
    for i in range(27):
        for j_ in range(27):
            x, z = (i - 13) * 82, (j_ - 13) * 82; hgt = 90 * max(0, math.sin(x / 260 - 0.6 * math.sin(z / 300))) + 0.05 * abs(x); y = FY - 30 + hgt; q = P(x, y, z)
            if np.linalg.norm(q) > 1104: continue
            fill(w, q, W.unit(P(-0.3 * math.cos(x / 260 - 0.6 * math.sin(z / 300)), 1, 0.1)), Z, (78, 12, 78), W.BLUE if (2 * i + 5 * j_) % 21 == 0 else SHIELD if (i + 3 * j_) % 17 == 0 else SAND, "it was a sand dune and it had just fallen down", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was so excited that he was biting his shield", "that is the cow and she was only having a scratch", "they were all in the sand and they all looked worried", "he thought that they were elves and he ran home")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([-100, 50, -1950], [0, -20, 0], 80),
    "cow": eye([-900, -200, -1700], [-470, -500, -440], 48),
    "men": eye([800, 100, -1700], [300, -580, -500], 52),
}
PARTS = {"nucleus": "Dice", "membrane": "Compasses", "cytoplasm": ("Grain", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Mass", 4), ("Lybia", "Time", 4), ("Flounder", "Charge", 4), ("Zanclus", "Space", 4), ("SlipperLobster", "Space", 4))]
HIVES = []
