"""It is a boot and there are twelve more like it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtakenupcobblingandhisdaughterworethem"
SEED = 3621
NAME = "He Wrote a Very Long Book and Then He Did Some Boots"
DESCRIPTION = "He was a count and he had a very big house, and he had written a book about a war, and it had got five hundred and eighty people in it. And his wife had copied it out for him, and she had done it seven times. And then he thought, this is not right, I have got too much. And so he put a shirt on, and it was a peasant's one, and he put a belt round it. And he got up early and he did the ploughing. And he had a man come in to show him how you do boots. And he sat on a low stool, and he had some nails in his mouth, and he had wax on the thread. And people had come a very long way to ask him about God, and he said, hold on, I am just doing the heel. And they were not very good. And he gave a pair to his friend. And his friend had got a shelf, and he had all of the war book on it, and there were twelve of them in a row. And he put the boots on the end. And he put a label on, and it said, volume thirteen. And somebody asked the real boot man what he thought of them. And he said that he had seen worse. And he had not."
SUBJECT = "Leo Tolstoy at Yasnaya Polyana learning to make boots in the 1880s, and the pair he gave Afanasy Fet or Mikhail Sukhotin, who shelved them beside the twelve volumes of his works as volume thirteen."
ORIGIN = {
    "maker": "a count who had too much",
    "today": "he has just banged the last nail in",
    "needs": "a shelf",
}
BOOK, BOOT, HIM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for n in range(12):                                                       # and there were twelve of them in a row: they stand all round the core, and there is a gap for volume thirteen
        a = math.radians(-52 + 284 * n / 11); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); dm = BOOK if n % 3 else HIM; ht = (13, 12, 13, 11)[n % 4]
        for r in range(ht):
            y = -620 + 96 * r
            for v in range(-2, 3):
                x_ = 74 * v; bulge = 34 * (1 - (v / 2.4) ** 2); p = o * (760 - bulge) + t * x_ + UP * y; (fill(w, p, -o + t * -0.35 * v, UP, (72, 22, 90), W.BLUE if r in (2, ht - 3) or (r == ht // 2 and abs(v) < 2) else dm, "it was a book about a war and there were twelve of them", 446, 1130) if 488 < np.linalg.norm(p) < 1106 else None)
            for e in (-1, 1): p = o * 860 + t * e * 186 + UP * y; (fill(w, p, t * e, UP, (150, 18, 90), dm if r % 4 else W.BLUE, "it was a book about a war and there were twelve of them", 446, 1130) if np.linalg.norm(p) < 1106 and r % 1 == 0 and abs(p[1]) < 700 else None)
    for j in range(-6, 7):
        for r in range(9): R = 90 + 108 * r; k = max(5, round(math.tau * R / 116)); break
    for r in range(9):                                                        # his friend had got a shelf
        R = 90 + 108 * r; k = max(5, round(math.tau * R / 118)); [fill(w, P(math.cos(q) * R, -690, math.sin(q) * R), UP, P(-math.sin(q), 0, math.cos(q)), (100, 22, math.tau * R / k * 0.93), W.BLUE if (j + r) % 5 == 0 else BOOT if r % 2 else BOOK, "his friend had got a shelf", 446, 1130) for j in range(k) for q in [math.tau * j / k] if np.linalg.norm(P(R, 690, 0)) < 1104]
    for e, tw in ((-1, 0.25), (1, -0.12)):                                    # and he put the boots on the end, and they were not very good
        b = P(190 * e, -640, -640); f = W.unit(P(0.35 * e + tw, 0, -1)); sd = W.unit(np.cross(UP, f))
        for r in range(7): rr = (96, 90, 88, 90, 98, 106, 112)[r]; [fill(w, b - f * 20 + UP * (80 + 74 * r) + (sd * math.cos(q) + f * math.sin(q)) * rr + sd * 12 * math.sin(r * 0.9), sd * math.cos(q) + f * math.sin(q), UP, (math.tau * rr / 10 * 0.93, 24, 70), W.BLUE if r == 6 or (z_ == 2 and r % 2) else BOOT, "he did a pair of boots and they were not very good", 446, 1130) for z_ in range(10) for q in [math.tau * z_ / 10] if 488 < np.linalg.norm(b + UP * (80 + 74 * r) + (sd * math.cos(q) + f * math.sin(q)) * rr) < 1106]
        for m in range(5): rr = (92, 92, 88, 78, 54)[m]; hh = (86, 74, 60, 50, 40)[m]; [fill(w, b + f * (50 + 58 * m) + sd * rr * math.cos(q) + UP * (20 + hh * math.sin(q)), sd * math.cos(q) + UP * math.sin(q) * 1.2, f, (56, 24, 55), W.BLUE if m == 4 else BOOT, "he did a pair of boots and they were not very good", 446, 1130) for z_ in range(7) for q in [math.pi * (z_ + 0.5) / 7] if np.linalg.norm(b + f * (50 + 58 * m) + sd * rr * math.cos(q)) < 1104]
        [fill(w, b + f * (-90 + 72 * m) - UP * 14, UP, f, (150 - 12 * max(0, m - 3), 26, 68), HIM, "he had some nails in his mouth", 446, 1130) for m in range(6) if np.linalg.norm(b + f * (-90 + 72 * m)) < 1106]
    lb = P(0, -520, -930); [fill(w, P(-0 + 66 * i, -540, -900), P(0, 0.2, -1), X, (70, 14, 62), W.BLUE, "it said volume thirteen", 446, 1130) for i in (-1, 0, 1)]
    h0 = P(-600, -660, -480); f = W.unit(P(0.7, 0.1, -0.6)); sit(w, h0, f, HIM, 2.2, ((1.4, 2.4), (1.4, 1.3)), "he sat on a low stool"); hh = h0 + UP * 310; hd(hh, 76, f, W.BLUE, HIM, "he sat on a low stool"); [fill(w, hh + f * (74 - 6 * m) + np.cross(UP, f) * 30 * v - UP * (62 + 46 * m), f, UP, (28, 22, 46), W.BLUE, "he sat on a low stool", 446, 1130) for m in range(4) for v in range(-2 + m // 2, 3 - m // 2)]; hm = h0 + f * 190 + UP * 400; rod(hm - f * 0, hm + UP * 150, 22, BOOT, "he sat on a low stool", 40); ball(hm + UP * 170, (30, 34, 78), W.BLUE, "he sat on a low stool", 14, 14)
    wf = P(600, -670, -470); man(w, wf, UP, W.unit(P(-0.4, 0, -0.8)), HIM, 1.9, ((1.5, 1.7), (1.4, 1.9)), 0.05, part="his wife had copied it out for him seven times"); hd(wf + UP * 366, 64, P(-0.4, 0, -0.9), W.BLUE, BOOT, "his wife had copied it out for him seven times", 1.4); [fill(w, wf + P(-90 + 6 * v, 300 + 26 * v, -170), UP, X, (110, 13, 80), W.BLUE if v % 2 else BOOK, "his wife had copied it out for him seven times", 446, 1130) for v in range(7)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it said volume thirteen", "he had some nails in his mouth", "he did a pair of boots and they were not very good", "he sat on a low stool", "his wife had copied it out for him seven times")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shelf": eye([0, 180, -2050], [0, -20, 0], 82),
    "boots": eye([260, -280, -1700], [0, -300, -200], 62),
    "him": eye([-820, -160, -1500], [-240, -220, -120], 70),
}
PARTS = {"nucleus": "Books", "membrane": "Script", "cytoplasm": ("Nail", "even"), "sky": "Library"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Charge", 4), ("Corgi", "Mass", 4), ("Earwig", "Time", 4), ("Dryocopus", "Space", 4), ("Dachshund", "Charge", 4))]
HIVES = []
