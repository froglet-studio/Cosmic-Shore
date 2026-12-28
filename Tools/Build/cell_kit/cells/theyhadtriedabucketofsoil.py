"""It is a hole and he is going in on his horse.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtriedabucketofsoil"
SEED = 3483
NAME = "They Said Put In the Best Thing That You Have Got"
DESCRIPTION = "There was a hole. And it had come in the night, and it was right in the middle of the town, where everybody did their shopping. And nobody could see the bottom. So everybody went and got a bucket of dirt, and they tipped it in, and it did not make any difference. And they did that for days. And they asked the men who know about that sort of thing. And they said, it wants the best thing that you have got. And if you put that in, then it will shut, and you will be here for ever. So they put some money in. And they put in some cakes, and somebody put a ring in. And they all stood there and they thought about it. And there was a young man, and he was a soldier. And he said, what have we got that is better than a soldier. And nobody said anything. And he went home. And he put on all of his best things, and he brushed his horse, and he put its best things on. And he looked up, and then he looked down. And then he went at it as fast as he could. And everybody threw flowers. And it shut. And you can go and see it, it is still there. It is only about as big as a paddling pool, and there is a little fence round it."
SUBJECT = "Marcus Curtius, who leapt armed and on horseback into the chasm that opened in the Roman Forum in 362 BC, from Livy: the Lacus Curtius, the soothsayers, Rome's greatest strength is arms and valour."
ORIGIN = {
    "maker": "the whole town, it was where they did their shopping",
    "today": "he is on his way down and it has started to shut",
    "needs": "one more cake, to be on the safe side",
}
HOLE, TOWN, SOLDIER = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    for r in range(9):                                                        # there was a hole, and nobody could see the bottom
        y = 60 - 118 * r; R = 660 - 24 * r; k = round(math.tau * R / 84)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; rr = R + 46 * math.sin(7 * a + 1.3 * r) + 24 * math.sin(13 * a); p = P(math.cos(a) * rr, y, math.sin(a) * rr)
            if (p[2] < 0 and abs(p[0]) < 470 and y > -640) or not 460 < np.linalg.norm(p) < 1090: continue
            fill(w, p, P(math.cos(a), 0.15, math.sin(a)), UP, (78, 16, 112), W.BLUE if (i * 5 + r * 3) % 17 == 0 else SOLDIER if r > 6 and i % 2 else TOWN if r == 0 and i % 3 else HOLE, "nobody could see the bottom", 446, 1130)
    for i in range(38): a = math.radians(-20 + 220 * i / 37); [fill(w, P(math.cos(a) * (R_ + 30 * math.sin(7 * a)), 130 - 8 * u, math.sin(a) * (R_ + 30 * math.sin(7 * a))), UP, P(math.cos(a), 0, math.sin(a)), (76, 22, 84), W.BLUE if (i + u) % 3 == 0 else TOWN, "it was right in the middle of the town", 446, 1130) for u, R_ in enumerate((720, 810, 900))]
    for i in range(40): a = math.radians(-215 + 250 * i / 39) - math.pi / 2 * 0; b_ = math.radians(180 + 180 * i / 39); r = 474 + 34 * math.sin(i * 2.3); fill(w, P(math.cos(b_) * r, math.sin(b_) * r, -500 + 40 * abs(math.cos(b_))), W.unit(P(0.4 * math.cos(b_), 0.4 * math.sin(b_), -1)), P(math.cos(b_ + 0.4), math.sin(b_ + 0.4), 0), (44, 32, 92), W.BLUE if i % 3 == 0 else HOLE, "it has started to shut", 446, 1130)
    H = lambda x, y, z=0: P(-60 + x, 620 + y, -120 + z)                       # and he brushed his horse, and he put its best things on
    tube(w, [H(-330, 60), H(-150, 120), H(60, 90), H(240, -20)], [120, 150, 146, 120], SOLDIER, "he brushed his horse", 17, 58, lambda t, k: W.BLUE if (k * 3 + int(t * 12) * 5) % 19 == 0 else TOWN if 0.42 < t < 0.62 else SOLDIER)
    tube(w, [H(250, 0), H(400, -20, -40), H(520, -110, -80)], [104, 80, 64], SOLDIER, "he brushed his horse", 13, 50, lambda t, k: W.BLUE if (k + int(t * 9)) % 9 == 0 else SOLDIER); tube(w, [H(520, -70, -80), H(610, -190, -110), H(660, -300, -130)], [74, 54, 42], SOLDIER, "he brushed his horse", 11, 42, lambda t, k: W.BLUE if t > 0.85 else SOLDIER); [fill(w, H(500 - 20 * m, -10 + 40 * m, -80 + 34 * g), P(0.5, 0.6, 0), P(-0.4, 1, 0), (30 - 8 * m, 13, 44), SOLDIER, "he brushed his horse", 446, 1130) for g in (-1, 1) for m in (0, 1)]; [ball(H(570, -110, -100 + 62 * g), 15, W.BLUE, "he brushed his horse", 11, 11) for g in (-1, 1)]
    [fill(w, H(300 + 34 * m, 100 - 14 * m + 0 * v, -20 - 10 * m + 20 * v), Z, P(-0.5, 0.8, 0), (30, 15, 84), W.BLUE if m % 2 else HOLE, "he brushed his horse", 446, 1130) for m in range(6) for v in (0, 1)]
    for z in (-70, 70): tube(w, [H(200, -80, z), H(350, -250, z - 40), H(300, -370, z - 60)], [60, 40, 34], SOLDIER, "he went at it as fast as he could", 9, 46, lambda t, k: W.BLUE if t > 0.84 else SOLDIER) if np.linalg.norm(H(300, -370, z - 60)) > 470 else tube(w, [H(200, -80, z), H(390, -200, z - 80), H(480, -330, z - 100)], [60, 40, 34], SOLDIER, "he went at it as fast as he could", 9, 46, lambda t, k: W.BLUE if t > 0.84 else SOLDIER); tube(w, [H(-310, 20, z), H(-470, -30, z + 20), H(-590, 70, z + 30)], [66, 44, 34], SOLDIER, "he went at it as fast as he could", 9, 46, lambda t, k: W.BLUE if t > 0.84 else SOLDIER)
    tube(w, [H(-430, 110), H(-540, 220), H(-680, 230)], [30, 38, 12], W.BLUE, "he went at it as fast as he could", 6, 48)
    rd = H(-10, 190); man(w, rd, UP + P(0.3, 0, 0), W.unit(P(1, 0, -0.3)), TOWN, 1.45, ((0.8, 1.5), (1.4, 1.9)), 0.1, part="he put on all of his best things"); rh = rd + W.unit(UP + P(0.3, 0, 0)) * 268; [fill(w, rh + P(-50 + 24 * m, 52 + 14 * math.sin(m * 0.8), 0), Z, P(0.4 * (m - 2), 1, 0), (20, 13, 50), HOLE if m % 2 else W.BLUE, "he put on all of his best things", 446, 1130) for m in range(5) if np.linalg.norm(rh) < 1060]
    for n in range(11):                                                       # and everybody threw flowers
        a = math.radians(-14 + 208 * n / 10); p = P(math.cos(a) * 810, 160, math.sin(a) * 810); man(w, p, UP, W.unit(P(-math.cos(a), 0, -math.sin(a))), TOWN if n % 2 else HOLE, 1.3 + 0.3 * (n % 2), ((0.9, 2.2), (0.9, 2.1 - n % 3 * 0.4)), 0.2, hat=W.BLUE if n % 3 == 0 else None, part="everybody threw flowers") if np.linalg.norm(p) < 1040 else None
    for n in range(30): a = n * W.GOLDEN; r = 500 + 230 * ((n * 0.7549) % 1); c = P(math.cos(a) * r, 380 * ((n * 0.5698) % 1) + 150, abs(math.sin(a)) * r * 0.9 - 60); [fill(w, c + P(math.cos(q) * 24, 0, math.sin(q) * 24), UP + P(0.4 * math.cos(q), 0, 0.4 * math.sin(q)), P(math.cos(q), 0, math.sin(q)), (20, 9, 30), W.BLUE if n % 2 else SOLDIER, "everybody threw flowers", 446, 1130) for q in [math.tau * z / 5 for z in range(5)]] if 490 < np.linalg.norm(c) < 1050 else None
    [disc(P(*c), UP, 60, d, "somebody put in some cakes", 32, 26) for c, d in (((-560, -500, -470), W.BLUE), ((560, -620, -440), TOWN), ((-330, -760, -500), TOWN), ((250, -800, -470), W.BLUE))]; [ball(P(*c), 21, SOLDIER, "somebody put in some cakes", 14, 11) for c in ((-560, -462, -470), (560, -582, -440), (-330, -722, -500), (250, -762, -470))]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he brushed his horse", "he put on all of his best things", "everybody threw flowers", "nobody could see the bottom", "somebody put in some cakes")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hole": eye([0, 220, -1900], [0, 60, 0], 72),
    "horse": eye([420, 900, -1300], [40, 360, 0], 74),
    "under": eye([-380, -900, -1240], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Windcups", "membrane": "Labyrinths", "cytoplasm": ("Coin", "even"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Cockroach", "Time", 4), ("Hedgehog", "Charge", 3), ("Meleagris", "Space", 4), ("Gallus", "Mass", 4))]
HIVES = []
