"""It is a kiln and a chair is going in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadnothingtositonandhesaiditisnearlywhite"
SEED = 3612
NAME = "He Had Done the Fence and Now He Was Doing the Floor"
DESCRIPTION = "Somebody had showed him a cup. And it was white, and it was shiny, and it was so nice that he could not think about anything else. And he did not know how you did it. And so he had a go, and it did not work, and he had another go. And that was sixteen years. And he had got a wife and he had got a lot of children, and they were thin. And he built an oven, and he did it with his own hands and he carried the bricks on his back. And he had it lit for six days and six nights, and it would not melt. And then there was not any wood left. And he could see it, and it was just going to go. And so he pulled up the fence. And it was nearly. And so he went in the house, and he got the table. And his wife was sat at it. And he got the chairs. And he got the floor. And she ran out in the street, and she said that he had gone mad and he was burning the house. And it melted. And it was white. And then he did plates, and there were snakes on them, and there were frogs and crabs and a fish, and they were all as big as life, and you could not have your dinner on it."
SUBJECT = "Bernard Palissy, the Huguenot potter of Saintes, burning his fence, furniture and floorboards to melt white enamel in the kiln around 1550, and his rustic ware plates with snakes, frogs and fish."
ORIGIN = {
    "maker": "a man who had been shown a cup",
    "today": "it is nearly",
    "needs": "one more chair",
}
FIRE, HIM, KILN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for r in range(13):                                                       # and he built an oven, and he did it with his own hands: the core is the fire
        ph = math.radians(20 + 8.6 * r); R0 = 800; k = max(8, round(math.tau * R0 * math.sin(ph) / 108))
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; q = P(math.sin(ph) * math.cos(a), math.cos(ph), math.sin(ph) * math.sin(a)); p = q * R0; arch = q[2] < 0 and math.hypot(p[0], max(0, p[1] - 60)) < 560
            if arch: continue
            fill(w, p, q, P(-math.sin(a), 0, math.cos(a)), (92, 23, math.tau * R0 * math.sin(ph) / k * 0.93), W.BLUE if (j * 3 + r) % 11 == 0 else KILN, "he built an oven and he carried the bricks on his back", 446, 1130); (fill(w, p * 0.86, -q, P(-math.sin(a), 0, math.cos(a)), (84, 12, math.tau * R0 * 0.86 * math.sin(ph) / k * 0.9), FIRE if (j + r) % 3 else W.BLUE, "he had it lit for six days and six nights", 446, 1130) if (j + r) % 2 == 0 else None)
    for j in range(15): a = math.pi * j / 14; c = P(math.cos(a) * 590, 60 + math.sin(a) * 560, -500 + 80 * math.sin(a)); fill(w, c, P(math.cos(a), math.sin(a), -0.4), P(-math.sin(a), math.cos(a), 0), (84, 44, 112), W.BLUE if j == 7 else KILN, "he built an oven and he carried the bricks on his back", 446, 1130)
    for m in range(5): [fill(w, P(math.cos(q) * (150 - 6 * m), 830 + 62 * m, 60 + math.sin(q) * (150 - 6 * m)), P(math.cos(q), 0, math.sin(q)), UP, (92, 28, 56), W.BLUE if m == 4 else KILN, "he built an oven and he carried the bricks on his back", 446, 1130) for z_ in range(9) for q in [math.tau * z_ / 9] if np.linalg.norm(P(150, 860 + 62 * m, 200)) < 1130]
    for n in range(15):                                                       # the flames, and they are coming out of the front
        x = -480 + 68 * n; b = P(x, -470 - 0.0002 * x * x, -480 - 60 * (n % 3)); L = 4 + (n * 3) % 4; [fill(w, b + P(34 * math.sin(m * 1.1 + n * 1.7), 62 * m, -26 * m), P(0.3 * math.sin(n), 0, -1), P(0.45 * math.cos(m * 1.1 + n * 1.7), 1, -0.3), (76 - 10 * m, 24, 66), W.BLUE if m == L - 1 else FIRE, "he had it lit for six days and six nights", 446, 1130) for m in range(L) if math.hypot(b[0], b[1] + 62 * m) > 330]
    def chair(c, u, f, s_, dm):                                               # and he got the chairs
        u = W.unit(u); f = W.unit(f - u * (f @ u)); sd = np.cross(u, f); part = "he got the table and his wife was sat at it"
        [fill(w, c + sd * 62 * i * s_ + f * 62 * j * s_, u, f, (58 * s_, 24, 58 * s_), W.BLUE if i == j else dm, part, 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [rod(c + sd * 84 * a * s_ + f * 84 * b * s_ - u * 14, c + sd * 84 * a * s_ + f * 84 * b * s_ - u * 170 * s_, 24 * s_, dm, part, 46) for a in (-1, 1) for b in (-1, 1)]; [rod(c + sd * 84 * a * s_ - f * 84 * s_ + u * 14, c + sd * 84 * a * s_ - f * 84 * s_ + u * 220 * s_, 24 * s_, dm, part, 46) for a in (-1, 1)]; [fill(w, c - f * 84 * s_ + u * y_ * s_, f, sd, (36 * s_, 18, 140 * s_), dm if y_ < 200 else W.BLUE, part, 446, 1130) for y_ in (90, 150, 210)]
    chair(P(-480, 500, -760), P(0.7, 0.6, -0.3), P(0.4, -0.5, 0.7), 0.95, HIM); chair(P(520, 330, -800), P(-0.5, 0.8, 0.2), P(-0.6, -0.4, 0.6), 0.9, HIM); chair(P(790, -330, -520), P(0.2, 1, 0), P(-0.7, 0, -0.6), 0.9, HIM)
    hm = P(-400, -880, -470); man(w, hm, UP, W.unit(P(0.3, 0.2, 0.6)), HIM, 2.3, ((1.0, 2.6), (1.0, 2.6)), 0.4, part="he had done the fence and now he was doing the floor"); hd(hm + UP * 442, 76, P(0.7, 0.2, -0.5), W.BLUE, HIM, "he had done the fence and now he was doing the floor")
    wf = P(560, -900, -330); man(w, wf, UP, W.unit(P(0.8, 0.1, -0.5)), FIRE, 2.0, ((1.0, 2.6), (1.0, 2.6)), 0.7, part="she said that he had gone mad") if np.linalg.norm(wf) < 1112 else None; hd(wf + UP * 386, 66, P(0.7, 0.2, -0.6), W.BLUE, HIM, "she said that he had gone mad", 1.4)
    for i in range(-7, 8):                                                    # the floor, and there is some of it gone
        for j in range(-6, 5):
            if (i * 7 + j * 3) % 5 == 0 and j < 0: continue
            p = P(112 * i, -910 + 8 * ((i + j) % 2), 130 * j - 60); (fill(w, p, UP, Z, (100, 15, 122), W.BLUE if (i + j * 2) % 6 == 0 else HIM, "he had done the fence and now he was doing the floor", 446, 1130) if np.linalg.norm(p) < 1100 else None)
    for n, x in enumerate((-90, 140)):                                        # and there was a snake on it, and you could not have your dinner on it
        c = P(x, -720 - 30 * n, -700); disc(c, P(0, 0.75, -0.7), 104, W.BLUE, "there were snakes on them and there was a fish", 34, 14, lambda t: KILN if t > 0.75 else W.BLUE); pl = W.unit(P(0, 0.75, -0.7)); t1 = X; t2 = np.cross(pl, X); pts = [c + pl * 34 + t1 * (-70 + 28 * m) + t2 * 30 * math.sin(m * 1.5) for m in range(6)]; [rod(pts[m], pts[m + 1], 20, FIRE if n else HIM, "there were snakes on them and there was a fish", 26) for m in range(5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he got the table and his wife was sat at it", "she said that he had gone mad", "there were snakes on them and there was a fish", "he had done the fence and now he was doing the floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "oven": eye([0, 60, -2050], [0, 0, 0], 82),
    "chair": eye([-900, 560, -1500], [-220, 180, -160], 68),
    "wife": eye([640, -420, -1600], [200, -260, -60], 70),
}
PARTS = {"nucleus": "Campfires", "membrane": "Contraption", "cytoplasm": ("Spark", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Time", 4), ("SeaDragon", "Charge", 4), ("Porpita", "Mass", 4), ("BoxJelly", "Space", 4), ("Megaptera", "Space", 2))]
HIVES = []
