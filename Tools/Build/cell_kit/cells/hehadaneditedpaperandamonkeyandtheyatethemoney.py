"""It is a kitchen in a castle and he has got a hundred for dinner.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadaneditedpaperandamonkeyandtheyatethemoney"
SEED = 3670
NAME = "He Built It to Be by Himself and They All Came to Lunch"
DESCRIPTION = "He had written the one about the three of them, and there were really four. And he had written the one about the man who gets out of prison in a sack. And he had such a lot of money. And so he said, I will build a castle, in a wood, and it will be so quiet. And he had faces carved all round it, and they were all the people who wrote the best things, and he put his own over the front door. And there was a little one as well, with water all round it, and that was just for writing in. And there was one word on every stone of it, and it was the names of all his books. And he had a party, and he asked six hundred. And they liked it. And they stayed. And there was somebody in the bath and he did not know who it was. And he had dogs, and he had three monkeys, and he had a vulture, and it was called Jugurtha. And he did the cooking himself, and he could do it for everybody, and he did it in his shirt. And he wrote in the morning, and blue was for stories and yellow was for poems and pink was for the paper. And it was two years. And then it had all gone, and a man came for the chairs. And he said, take that one as well, it squeaks."
SUBJECT = "Alexandre Dumas and the Chateau de Monte-Cristo at Port-Marly, 1847, with its writing pavilion the Chateau d'If, its open house of guests, his menagerie and his cooking."
ORIGIN = {
    "maker": "a writer who only wanted some peace",
    "today": "another carriage has just come",
    "needs": "somebody to go home",
}
CASTLE, GUEST, FOOD = W.TEAMS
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
    # he built a castle in a wood, and it would be so quiet: it goes round the back of the core, with a tower at each end and faces carved on it
    for c_ in range(25):
        a = math.radians(4 + 172 * c_ / 24); o = P(math.cos(a), 0, math.sin(a))
        for r in range(9):
            y = -470 + 96 * r; p = o * 790 + UP * y; win = r in (2, 3, 5, 6) and c_ % 3 == 1; (fill(w, p + o * (34 if win else 0), -o, UP, (math.radians(172) / 24 * 790 * 0.94, 16, 92), FOOD if win else W.BLUE if r in (0, 4, 8) and c_ % 2 else CASTLE, "he said i will build a castle and it will be so quiet", 446, 1130) if 500 < np.linalg.norm(p) < 1092 else None)
        for u in range(3): p = o * (740 + 70 * u) + UP * (408 + 62 * u); (fill(w, p, W.unit(UP - o * 0.9), P(-o[2], 0, o[0]), (84, 13, 92), GUEST if (c_ + u) % 4 else W.BLUE, "he said i will build a castle and it will be so quiet", 446, 1130) if np.linalg.norm(p) < 1096 else None)
        if c_ % 4 == 2: h = o * 720 + UP * 330; hd(h, 50, -o, W.BLUE, CASTLE, "there were faces carved all round it") if np.linalg.norm(h) > 560 else None
    for e, H in ((-1, 12), (1, 10)):
        c = P(800 * e, -560, -130)
        for r in range(H): [(fill(w, c + P(math.cos(q), 0, math.sin(q)) * 150 + UP * 88 * r, P(math.cos(q), 0, math.sin(q)), UP, (math.tau * 150 / 12 * 0.93, 16, 84), FOOD if r in (3, 6, 8) and z_ % 3 == 0 else W.BLUE if r == H - 1 else CASTLE, "he said i will build a castle and it will be so quiet", 446, 1130) if np.linalg.norm(c + UP * 88 * r) < 1060 else None) for z_ in range(12) for q in [math.tau * (z_ + 0.5 * (r % 2)) / 12]]
        for m in range(5): R = 168 - 36 * m; k = max(5, round(math.tau * R / 74)); [(fill(w, c + P(math.cos(q), 0, math.sin(q)) * R + UP * (88 * H + 10 + 60 * m), W.unit(P(math.cos(q), 0.55, math.sin(q))), UP, (math.tau * R / k * 0.93, 14, 72), W.BLUE if m == 4 else GUEST, "he said i will build a castle and it will be so quiet", 446, 1130) if np.linalg.norm(c + UP * (88 * H + 60 * m)) < 1040 else None) for z_ in range(k) for q in [math.tau * z_ / k]]
    # they all came to lunch, and they stayed: one long table that bends round the front, and he is at the stove
    for i in range(27):
        a = math.radians(190 + 160 * i / 26); o = P(math.cos(a), 0, math.sin(a))
        for v in range(2): fill(w, o * (640 + 92 * v) - UP * 540, UP, o, (math.radians(160) / 26 * (640 + 92 * v) * 0.95, 16, 88), W.BLUE if i % 2 else CASTLE, "they all came to lunch and they stayed", 446, 1130)
        fill(w, o * 742 - UP * 600, o, UP, (math.radians(160) / 26 * 742 * 0.95, 12, 88), FOOD if i % 3 else W.BLUE, "they all came to lunch and they stayed", 446, 1130)
        if i % 3 == 1: c = o * 680 - UP * 516; disc(c, UP, 52, W.BLUE, "he could do it for everybody and he did it in his shirt", 26, 12); (ball(c + UP * 44, 34, FOOD, "he could do it for everybody and he did it in his shirt", 18, 12) if i % 2 else [fill(w, c + UP * (24 + 26 * m), UP, X, (70 - 20 * m, 20, 70 - 20 * m), FOOD, "he could do it for everybody and he did it in his shirt", 446, 1130) for m in range(3)])
    for n in range(9):
        a = math.radians(196 + 18.5 * n); o = P(math.cos(a), 0, math.sin(a)); b = o * 890 - UP * 700
        if np.linalg.norm(b) > 1140 or n == 4: continue
        D_ = (GUEST, FOOD, GUEST, CASTLE)[n % 4]; sit(w, b, W.unit(-o + UP * 0.1), D_, 1.3, ((1.4, 1.9), (0.9, 0.9)) if n % 3 == 0 else ((1.2, 1.1), (1.1, 0.9)), "they all came to lunch and they stayed"); h = b + UP * 188; hd(h, 48, -o, W.BLUE, (FOOD, GUEST)[n % 2], "they all came to lunch and they stayed")
    him = P(0, -760, -470); 
    man(w, P(-20, -700, -520), UP, W.unit(P(0.2, 0.1, -1)), FOOD, 1.5, ((1.5, 2.2), (1.2, 1.4)), 0.2, part="he could do it for everybody and he did it in his shirt"); h = P(-20, -700 + 292, -520); hd(h, 62, P(0.1, 0, -1), W.BLUE, GUEST, "he could do it for everybody and he did it in his shirt"); [fill(w, h + UP * (66 + 40 * m) + P(math.cos(q), 0, math.sin(q)) * (40 + 10 * m), P(math.cos(q), 0, math.sin(q)), UP, (44, 12, 38), W.BLUE, "he could do it for everybody and he did it in his shirt", 446, 1130) for m in range(2) for q in [math.tau * z_ / 7 for z_ in range(7)]]
    vt = P(330, 720, -430); ball(vt, 74, GUEST, "he had a vulture and it was called jugurtha", 32, 13); tube(w, [vt + P(-40, 60, -20), vt + P(-90, 110, -40), vt + P(-120, 90, -60)], [26, 20, 24], W.BLUE, "he had a vulture and it was called jugurtha", 7, 36); [fill(w, vt + P((80 + 66 * m) * e, 30 + 26 * m - 9 * m * m, 0) - UP * 30 * v, W.unit(P(-0.2 * e, 1 - 0.3 * v, -0.7)), X, (56, 12, 62), W.BLUE if m == 3 else GUEST, "he had a vulture and it was called jugurtha", 446, 1130) for e in (-1, 1) for m in range(4) for v in range(2)]
    for n, (x, y, z) in enumerate(((-420, 640, -430), (-520, 480, -420))): mk_ = P(x, y, z); ball(mk_, 46, FOOD, "he had three monkeys", 24, 12); ball(mk_ + P(20, 66, -20), 34, W.BLUE, "he had three monkeys", 18, 12); tube(w, [mk_ - UP * 40, mk_ + P(-60, -110, 0), mk_ + P(-20, -160, 0)], [12, 11, 9], FOOD, "he had three monkeys", 5, 40); [rod(mk_ + P(30 * e, 20, -20), mk_ + P(80 * e, 100, -30), 15, FOOD, "he had three monkeys", 34, 3) for e in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could do it for everybody and he did it in his shirt", "he had three monkeys", "he had a vulture and it was called jugurtha", "there were faces carved all round it", "they all came to lunch and they stayed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "castle": eye([0, 120, -2050], [0, 0, 0], 86),
    "lunch": eye([-160, 60, -1750], [0, -420, -300], 62),
    "over": eye([950, 980, -1150], [0, -60, 0], 78),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Chandeliers", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Egret", "Space", 4), ("Koala", "Space", 2), ("WaterBug", "Mass", 4), ("Mudskipper", "Charge", 4))]
HIVES = []
