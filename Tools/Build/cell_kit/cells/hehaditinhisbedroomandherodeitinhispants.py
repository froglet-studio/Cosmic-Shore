"""Whoa. Good boy. Can somebody turn him off, please?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hehaditinhisbedroomandherodeitinhispants"
SEED = 4006
NAME = "He Had an Electric Horse and He Wore His Big Hat on It"
DESCRIPTION = "It is a bedroom and it is the president's, and there is a horse in it, and it has got a plug. And he was a very quiet man, he hardly said anything, and somebody at a dinner said, I have had a bet that I can get you to say three words, and he said, you lose. And he used to have a real horse. And they said that it was too dangerous. And so a man gave him an electric one. And it had buttons. And it could trot and it could gallop, and he did it three times a day. And he had his cowboy hat on and not very much else. And he whooped. And the men who looked after him had to stand there and not laugh. And one of them had a go when he was out. And it got into the newspapers. And it is in his library now. And it does not look very much like a horse."
SUBJECT = "Calvin Coolidge's mechanical horse, electric exercise hobby horse in the White House, cowboy hat, silent Cal"
ORIGIN = {
    "maker": "a president, he is ever so quiet, and he is on a horse",
    "today": "yippee, he said, but not very loud",
    "needs": "an apple, for a horse with a plug on",
}
HAT, HORSE, ROOM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is his hat, it is a cowboy one, and the core is his head, and he is not smiling, he never does
    PH = "he had his cowboy hat on and not very much else"; FY = -800
    for r in range(6):
        R = 455 + 78 * r; k = round(math.tau * R / 88)
        for n in range(k): a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R * 1.08, 330 + 0.00042 * (R * math.cos(a)) ** 2 - 30 * abs(math.sin(a)) * (r / 5), math.sin(a) * R * 0.86); fill(w, q, W.unit(P(-0.75 * math.cos(a) * abs(math.cos(a)), 1, 0)), W.unit(P(-math.sin(a), -0.6 * math.sin(a) * math.cos(a), math.cos(a))), (75, 15, math.tau * R / k * 0.92), W.BLUE if (3 * n + r) % 17 == 0 else HORSE if r == 5 else HAT, PH, 446, 1130) if 490 < np.linalg.norm(q) < 1085 else None
    for r in range(6):
        y = 400 + 84 * r; R = (450, 440, 425, 405, 370, 300)[r]; k = round(math.tau * R / 88); [fill(w, q, W.unit(P(math.cos(a), 0.14, math.sin(a))), UP, (math.tau * R / k * 0.92, 13, 80), W.BLUE if (n + 2 * r) % 13 == 0 else ROOM if r == 0 else HAT, PH, 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, y - 50 * (r > 3) * math.cos(a) ** 2 * 0 + 0, math.sin(a) * R * 0.82)] if np.linalg.norm(q) > 500]
    [fill(w, P((i - 3) * 86, 880 - 60 * (1 - abs(i - 3) / 3), (j_ - 2) * 84), W.unit(P(0.4 * np.sign(i - 3), 1, 0)), Z, (84, 13, 80), W.BLUE if (i + j_) % 6 == 0 else HAT, PH, 446, 1130) for i in range(7) for j_ in range(5) if math.hypot((i - 3) / 3.4, (j_ - 2) / 2.7) < 1]
    PF = "that is his face and he said three words, he said you lose"
    for e in (-1, 1): ball(P(e * 145, 110, -492), P(50, 26, 22), W.BLUE, PF, 20, 13); ball(P(e * 140, 104, -514), P(20, 20, 13), ROOM, PF, 13, 11); [fill(w, P(e * (90 + 54 * g), 176, -492 + 8 * g), W.unit(P(0, 0.2, -1)), X, (20, 22, 50), HORSE, PF, 446, 1130) for g in range(3)]
    [fill(w, P(0, 40 - 50 * g, -508 - 8 * g), -Z, UP, (32 + 10 * g, 26, 46), HAT, PF, 446, 1130) for g in range(3)]; [fill(w, P((g - 2) * 50, -190 - 5 * abs(g - 2), -492 + 6 * abs(g - 2)), -Z, X, (18, 24, 46), ROOM, PF, 446, 1130) for g in range(5)]
    for r in range(3): R = 470 + 60 * r; [fill(w, P(math.cos(a) * R, -330 - 62 * r, math.sin(a) * R * 0.7), W.unit(P(math.cos(a), 0.7, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (62, 14, math.tau * R / 36 * 0.86), W.BLUE if (n + r) % 4 == 0 else ROOM, "and he had got his braces on", 446, 1130) for n in range(36) for a in [math.tau * n / 36] if np.linalg.norm(P(math.cos(a) * R, -330 - 62 * r, math.sin(a) * R * 0.7)) > 495]
    # that is the horse, it is a barrel and it has got a handle, and it has got a head on because he asked
    PO = "it was an electric horse and it could gallop"; tube(w, [P(470, -610, -430), P(250, -590, -470), P(-150, -590, -470), P(-360, -600, -440)], [110, 160, 160, 110], HORSE, PO, 15, 82, lambda t, k: W.BLUE if k % 5 == 0 else HAT if k % 5 == 3 else HORSE, th=13)
    tube(w, [P(-370, -560, -450), P(-500, -430, -460), P(-590, -290, -470)], [92, 76, 62], HORSE, PO, 11, 62, lambda t, k: W.BLUE if k == 1 else HORSE, th=13); hh = P(-610, -220, -480); fd = W.unit(P(-0.8, -0.6, -0.12)); tube(w, [hh, hh + fd * 90, hh + fd * 180], [66, 54, 40], HORSE, PO, 9, 54, th=13); sd = W.unit(np.cross(UP, fd)); [fill(w, hh + UP * 76 + sd * e * 38, fd, UP, (26, 14, 64), HAT, PO, 446, 1130) for e in (-1, 1)]; [ball(hh + fd * 40 + sd * e * 60 + UP * 24, P(17, 17, 17), W.BLUE, PO, 10, 11) for e in (-1, 1)]; [fill(w, P(-290 - 42 * g, -440 + 52 * g, -460), W.unit(P(1, 0.8, 0)), W.unit(P(-0.63, 0.77, 0)), (30, 14, 70), HAT if g % 2 else ROOM, PO, 446, 1130) for g in range(6)]
    [fill(w, P(x, FY + 30 + 60 * m, z), X, UP, (54, 54, 56), ROOM if m % 2 else W.BLUE, "that is the bit that goes up and down and there is the plug", 446, 1130) for x in (-150, 250) for z in (-470,) for m in range(2)]; tube(w, [P(290, FY + 60, -440), P(420, FY + 30, -200), P(560, FY + 34, 0), P(700, FY + 30, 100)], [16] * 4, ROOM, "that is the bit that goes up and down and there is the plug", 5, 50, lambda t, k: W.BLUE if k % 4 == 0 else ROOM, th=11); [fill(w, P(740 + 40 * g, FY + 40, 120), X, UP, (70, 60 - 40 * g, 60), HAT, "that is the bit that goes up and down and there is the plug", 446, 1130) for g in range(2) if np.linalg.norm(P(740 + 40 * g, FY + 40, 120)) < 1080]
    # those are the men, they look after him, and they are not allowed to laugh
    PM = "the men had to stand there and they were not allowed to laugh"
    for (i, (x, z)) in enumerate(((520, -620), (690, -200), (-720, -120), (-650, 330), (640, 360))): c = P(x, FY + 14, z); f = W.unit(P(-0.8 * x, 0, -300)); C = (ROOM, HAT, ROOM)[i % 3]; man(w, c, UP, f, C, 1.75, ((0.7, 2.0), (0.1, 0.1)) if i == 1 else ((0.1, 0.1), (0.1, 0.1)), 0.0, part=PM); hd(c + UP * 343, 48, f, W.BLUE, HORSE, PM, False); [fill(w, c + UP * (396 + 34 * m), UP if m == 0 else f, X, (120, 12, 120) if m == 0 else (76, 70, 32), HORSE if m == 0 else C, PM, 446, 1130) for m in range(2)]
    floors.lay(w, "rug", FY - 6, "it was his bedroom and it was a very good carpet", HORSE, ROOM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was an electric horse and it could gallop", "the men had to stand there and they were not allowed to laugh", "that is his face and he said three words, he said you lose")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "president": eye([0, 80, -1950], [0, 20, 0], 84),
    "horse": eye([-350, -250, -1950], [-60, -480, -450], 50),
    "men": eye([850, 0, -1650], [420, -560, -300], 50),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Gaslights", "cytoplasm": ("Button", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Olm", "Mass", 4), ("PeacockSpider", "Space", 4), ("Pteridophora", "Charge", 4), ("Ailurus", "Time", 4), ("Quetzal", "Space", 4))]
HIVES = []
